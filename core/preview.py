import os
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame


class PreviewError(Exception):
    pass


class Preview:
    def __init__(self) -> None:
        self._volume = 1.0

    def play(self, path: Path) -> None:
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error as error:
                raise PreviewError("Kein Audiogerät gefunden.") from error
        self.stop()
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self._volume)
            pygame.mixer.music.play()
        except (pygame.error, OSError) as error:
            self.stop()
            raise PreviewError(f"Diese Datei lässt sich nicht abspielen:\n{path.name}") from error

    def stop(self) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()

    @property
    def is_playing(self) -> bool:
        return bool(pygame.mixer.get_init()) and pygame.mixer.music.get_busy()

    def set_volume(self, value: float) -> None:
        self._volume = value
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(value)

    def close(self) -> None:
        self.stop()
        pygame.mixer.quit()
