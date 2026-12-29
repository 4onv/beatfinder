"""Recognizes a file by its content, so that stars and tags can follow a beat to a new name. Files are only read."""
import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from core.location import drive_id

# Spread over the whole file, because WAVs of the same length have the same size and often the same beginning.
SAMPLES = 16
SAMPLE_SIZE = 64 * 1024

Place = tuple[str, str]


@dataclass(frozen=True)
class KnownFile:
    drive: str
    path: str  # without the drive letter, which can change
    size: int
    modified: float
    hash: str

    @property
    def place(self) -> Place:
        return self.drive, self.path.casefold()

    @property
    def content(self) -> tuple[int, str]:
        return self.size, self.hash


def drive_name(path: Path) -> str:
    return drive_id(path) or path.anchor


def path_on_drive(path: Path) -> str:
    return path.relative_to(path.anchor).as_posix()


def read_file(path: Path) -> KnownFile | None:
    """None if the file cannot be read or is empty, because all empty files look the same."""
    try:
        with path.open("rb") as file:
            details = os.fstat(file.fileno())
            size = details.st_size
            if not size:
                return None
            if size <= SAMPLES * SAMPLE_SIZE:
                found = hashlib.blake2b(file.read(), digest_size=16)
            else:
                found = hashlib.blake2b(digest_size=16)
                for index in range(SAMPLES):
                    file.seek((size - SAMPLE_SIZE) * index // (SAMPLES - 1))
                    found.update(file.read(SAMPLE_SIZE))
    except OSError:
        return None
    return KnownFile(drive_name(path), path_on_drive(path), size, details.st_mtime, found.hexdigest())


def is_gone(file: KnownFile, drives: dict[str, str]) -> bool:
    """Only if its drive is there and Windows says that the file is not. Any other error leaves it open."""
    if file.drive not in drives:
        return False
    try:
        os.stat(Path(drives[file.drive], file.path))
    except FileNotFoundError:
        return True
    except OSError:
        return False
    return False
