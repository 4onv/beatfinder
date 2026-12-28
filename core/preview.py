import os
import threading
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


class PreviewError(Exception):
    pass


def _load_pygame():
    import pygame  # not at the top, it would delay the window on every program start

    return pygame


class Preview:
    def __init__(self) -> None:
        self._volume = 1.0
        self._mixer = None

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
