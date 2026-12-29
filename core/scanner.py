import os
import re
from dataclasses import dataclass, replace
from pathlib import Path

from core.config import Config
from core.parser import parse_beat
from core.text import normalize

SYSTEM_FOLDERS = ["$RECYCLE.BIN", "System Volume Information"]
SHORT = re.compile(r"(?<![A-Za-z])SHORT(?![A-Za-z])")


@dataclass(frozen=True)
class Beat:
    path: Path
    name: str
    folder: str
    bpm: int | None
    key: str | None
    modified: float = 0.0


@dataclass(frozen=True)
class ScanResult:
    beats: list[Beat]
    missing_folders: list[str]


def scan(root: Path, config: Config) -> ScanResult:
    beats = []
    missing_folders = []
    exclude_folders = [*SYSTEM_FOLDERS, *config.exclude_folders]
    for search_folder in config.search_folders or [""]:
        start = root / search_folder
        if not start.is_dir():
            missing_folders.append(search_folder)
            continue
        for current, dirnames, filenames in os.walk(start):
            dirnames[:] = [name for name in dirnames if not is_excluded(name, exclude_folders)]
            folder = Path(current)
            shown_folder = "" if folder == root else folder.relative_to(root).as_posix()
            for filename in filenames:
                path = folder / filename
                if path.suffix[1:].lower() in config.extensions and not is_short(path.stem):
                    bpm, key = parse_beat(path.stem, folder.name)
                    beats.append(Beat(path, path.stem, shown_folder, bpm, key))
    beats = [replace(beat, modified=_modified(beat.path)) for beat in remove_duplicates(beats, config.extensions)]
    return ScanResult(sorted(beats, key=lambda beat: beat.name.casefold()), missing_folders)


def _modified(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def is_excluded(name: str, patterns: list[str]) -> bool:
    folder = normalize(name)
    for pattern in patterns:
        wanted = normalize(pattern)
        if not wanted:
            continue
        if folder == wanted or (pattern.rstrip().endswith("*") and folder.startswith(wanted)):
            return True
    return False


def is_short(stem: str) -> bool:
    return SHORT.search(stem) is not None


def remove_duplicates(beats: list[Beat], extensions: list[str]) -> list[Beat]:
    def rank(beat: Beat) -> tuple[int, str]:
        return extensions.index(beat.path.suffix[1:].lower()), str(beat.path).casefold()

    unique: dict[str, Beat] = {}
    for beat in sorted(beats, key=rank):
        unique.setdefault(beat.name.casefold(), beat)
    return list(unique.values())
