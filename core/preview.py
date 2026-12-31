import ctypes
import os
import threading
import time
from collections.abc import Callable
from pathlib import Path

from core.waveform import Waveform, measure

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


class PreviewError(Exception):
    pass


def _load_pygame():
    import pygame  # not at the top, it would delay the window on every program start

    return pygame


def _load_sdl_mixer() -> ctypes.CDLL | None:
    """pygame cannot tell the length of a song, the library it plays with can."""
    try:
        library = ctypes.CDLL("SDL2_mixer.dll")  # already loaded by pygame, so the name is enough
    except OSError:
        return None
    for function in (library.Mix_MusicDuration, library.Mix_GetMusicPosition):
        function.argtypes = [ctypes.c_void_p]
        function.restype = ctypes.c_double
    return library


class LoadedBeat:
    """A beat in memory. Only from there a part of it can be repeated exactly and without a gap."""

    def __init__(self, mixer, path: Path) -> None:
        self._mixer = mixer
        self._samples = mixer.Sound(path).get_raw()
        rate, sample_format, channels = mixer.get_init()
        self._frame = abs(sample_format) // 8 * channels
        self._bytes_per_second = rate * self._frame
        self.section: tuple[float, float] | None = None
        self._from = 0.0
        self._started = 0.0

    @property
    def duration(self) -> float:
        return len(self._samples) / self._bytes_per_second

    @property
    def position(self) -> float:
        """The channel does not know its position, but the time that has passed does."""
        position = self._from + time.monotonic() - self._started
        if self.section:
            start, end = self.section
            return start + (position - start) % (end - start)
        return min(position, self.duration)

    def play(self, seconds: float, section: tuple[float, float] | None, volume: float) -> None:
        at = self._offset(seconds)
        if section:
            start, end = map(self._offset, section)
            samples = self._samples[at:end] + self._samples[start:at]
        else:
            samples = self._samples[at:]
        sound = self._mixer.Sound(buffer=samples or bytes(self._frame))  # pygame crashes without any samples
        self.channel.play(sound, loops=-1 if section else 0)
        self.channel.set_volume(volume)  # playing resets it
        self.section, self._from, self._started = section, seconds, time.monotonic()

    @property
    def channel(self):
        return self._mixer.Channel(0)

    def _offset(self, seconds: float) -> int:
        return min(round(seconds * self._bytes_per_second / self._frame) * self._frame, len(self._samples))


class PreparedBeat:
    """A beat that a thread loads into memory, because it will probably be repeated soon."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.beat: LoadedBeat | None = None  # stays None if it cannot be read
        self.done = threading.Event()
        self._claim = threading.Lock()

    def claim(self) -> bool:
        """Only the first one gets it: the thread to load it, or whoever cannot wait or does not need it any more."""
        return self._claim.acquire(blocking=False)


class Preview:
    def __init__(self) -> None:
        self._volume = 1.0
        self._mixer = None
        self._sdl_mixer = None
        self._opening = threading.Lock()
        self._measuring = threading.Lock()  # the mixer must not be closed meanwhile
        self._closed = False
        self._path: Path | None = None
        self._loaded: LoadedBeat | None = None  # plays instead of the file once a section was repeated
        self._prepared: PreparedBeat | None = None

    def preload(self) -> None:
        threading.Thread(target=_load_pygame, daemon=True).start()

    def _open(self):
        with self._opening:
            pygame = _load_pygame()
            if not pygame.mixer.get_init():
                try:
                    pygame.mixer.init()
                except pygame.error as error:
                    raise PreviewError("No audio device found.") from error
                self._sdl_mixer = _load_sdl_mixer()
            self._mixer = pygame.mixer
            return pygame

    def waveform(self, path: Path, wanted: Callable[[], bool] = lambda: True) -> Waveform | None:
        """None if the beat cannot be read, or is not wanted any more once it is its turn.

        Takes a moment, so it is meant for a thread."""
        with self._measuring:
            if self._closed or not wanted():
                return None
            try:
                pygame = self._open()
            except PreviewError:
                return None  # playing explains it
            try:
                sound = pygame.mixer.Sound(path)
                return Waveform(measure(memoryview(sound).cast("B").cast("h")), sound.get_length())
            except (pygame.error, OSError, MemoryError):
                return None

    def play(self, path: Path, start: float = 0) -> None:
        pygame = self._open()
        if start:  # from memory, the player would let the first moment of the beat be heard
            self._load(path).play(start, None, self._volume)
            return
        self.stop()
        try:
            self._mixer.music.load(path)
            self._mixer.music.set_volume(self._volume)
            self._mixer.music.play()
        except (pygame.error, OSError) as error:
            self.stop()
            raise PreviewError(f"This file cannot be played:\n{path.name}") from error
        self._path = path

    def loop(self, path: Path, start: float, end: float) -> None:
        """Repeats this part of a beat, until another one is played or the section is left."""
        self._load(path).play(start, (start, end), self._volume)

    def prepare(self, path: Path) -> None:
        """Starts to load a beat for loop, so that it does not have to wait. Never raises, and changes nothing you hear."""
        if (self._loaded and path == self._path) or (self._prepared and path == self._prepared.path):
            return
        self._forget_prepared()
        self._prepared = PreparedBeat(path)
        threading.Thread(target=self._fill, args=(self._prepared,), daemon=True).start()

    def _fill(self, prepared: PreparedBeat) -> None:
        with self._measuring:
            if not prepared.claim():
                return
            pygame = _load_pygame()
            try:
                self._open()
                prepared.beat = LoadedBeat(self._mixer, prepared.path)
            except (PreviewError, pygame.error, OSError, MemoryError):
                pass  # loop tries again and explains it
            finally:
                prepared.done.set()

    def _forget_prepared(self) -> PreparedBeat | None:
        """Returns it if the thread has begun to load it. Otherwise it is not loaded any more."""
        prepared, self._prepared = self._prepared, None
        return None if not prepared or prepared.claim() else prepared

    def _take_prepared(self, path: Path) -> LoadedBeat | None:
        prepared = self._forget_prepared()
        if not prepared or prepared.path != path:
            return None
        prepared.done.wait()
        return prepared.beat

    def _load(self, path: Path) -> LoadedBeat:
        """Whatever is playing goes on if this fails."""
        pygame = self._open()
        if not self._loaded or path != self._path:
            try:
                loaded = self._take_prepared(path) or LoadedBeat(self._mixer, path)
            except (pygame.error, OSError, MemoryError) as error:
                raise PreviewError(f"This file cannot be played:\n{path.name}") from error
            self.stop()
            self._loaded, self._path = loaded, path
        return self._loaded

    def unloop(self) -> None:
        """Plays on to the end of the beat."""
        if self.section:
            self._loaded.play(self._loaded.position, None, self._volume)

    @property
    def section(self) -> tuple[float, float] | None:
        return self._loaded.section if self._loaded else None

    def stop(self) -> None:
        self._forget_prepared()
        if self._is_ready():
            if self._loaded:
                self._loaded.channel.stop()
                self._loaded = None
            self._mixer.music.stop()
            self._mixer.music.unload()

    @property
    def is_playing(self) -> bool:
        if not self._is_ready():
            return False
        return self._loaded.channel.get_busy() if self._loaded else self._mixer.music.get_busy()

    @property
    def duration(self) -> float:
        """Seconds, 0 if nothing is playing or the length is unknown."""
        if self._loaded:
            return self._loaded.duration if self.is_playing else 0.0
        return max(0.0, self._sdl_mixer.Mix_MusicDuration(None)) if self._sdl_mixer and self.is_playing else 0.0

    @property
    def position(self) -> float:
        if self._loaded:
            return self._loaded.position if self.is_playing else 0.0
        return max(0.0, self._sdl_mixer.Mix_GetMusicPosition(None)) if self._sdl_mixer and self.is_playing else 0.0

    def seek(self, seconds: float) -> None:
        """Leaves a repeated section if the target is outside of it."""
        if not self.is_playing:
            return
        seconds = min(max(seconds, 0.0), self.duration)
        if self._path.suffix.lower() == ".wav":  # there the player only jumps to full seconds
            try:
                self._load(self._path)
            except PreviewError:
                pass  # a rounded jump is better than none
        if self._loaded:
            section = self.section
            inside = section and section[0] <= seconds < section[1]
            self._loaded.play(seconds, section if inside else None, self._volume)
        else:
            self._mixer.music.set_pos(seconds)

    def set_volume(self, value: float) -> None:
        self._volume = value
        if self._is_ready():
            self._mixer.music.set_volume(value)
            if self._loaded:
                self._loaded.channel.set_volume(value)

    def close(self) -> None:
        self._closed = True  # first, so that only the beat that is being read has to be waited for
        self.stop()
        with self._measuring:
            if self._mixer:
                self._mixer.quit()

    def _is_ready(self) -> bool:
        return self._mixer is not None and bool(self._mixer.get_init())
