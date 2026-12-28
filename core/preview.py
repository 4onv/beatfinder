import ctypes
import os
import threading
from pathlib import Path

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


class Preview:
    def __init__(self) -> None:
        self._volume = 1.0
        self._mixer = None
        self._sdl_mixer = None

    def preload(self) -> None:
        threading.Thread(target=_load_pygame, daemon=True).start()

    def play(self, path: Path) -> None:
        pygame = _load_pygame()

        self._mixer = pygame.mixer
        if not self._mixer.get_init():
            try:
                self._mixer.init()
            except pygame.error as error:
                raise PreviewError("Kein Audiogerät gefunden.") from error
            self._sdl_mixer = _load_sdl_mixer()
        self.stop()
        try:
            self._mixer.music.load(path)
            self._mixer.music.set_volume(self._volume)
            self._mixer.music.play()
        except (pygame.error, OSError) as error:
            self.stop()
            raise PreviewError(f"Diese Datei lässt sich nicht abspielen:\n{path.name}") from error

    def stop(self) -> None:
        if self._is_ready():
            self._mixer.music.stop()
            self._mixer.music.unload()

    @property
    def is_playing(self) -> bool:
        return self._is_ready() and self._mixer.music.get_busy()

    @property
    def duration(self) -> float:
        """Seconds, 0 if nothing is playing or the length is unknown."""
        return max(0.0, self._sdl_mixer.Mix_MusicDuration(None)) if self._sdl_mixer and self.is_playing else 0.0

    @property
    def position(self) -> float:
        return max(0.0, self._sdl_mixer.Mix_GetMusicPosition(None)) if self._sdl_mixer and self.is_playing else 0.0

    def seek(self, seconds: float) -> None:
        if self.is_playing:
            self._mixer.music.set_pos(min(max(seconds, 0.0), self.duration))

    def set_volume(self, value: float) -> None:
        self._volume = value
        if self._is_ready():
            self._mixer.music.set_volume(value)

    def close(self) -> None:
        self.stop()
        if self._mixer:
            self._mixer.quit()

    def _is_ready(self) -> bool:
        return self._mixer is not None and bool(self._mixer.get_init())
