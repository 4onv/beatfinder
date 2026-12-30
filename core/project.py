"""Finds the FL Studio project of a beat. Only files directly next to the beat count, and they are only read."""
import os
import stat
from collections.abc import Iterable
from pathlib import Path

from core.parser import beat_title, parse_name
from core.scanner import Beat, is_project


def newest_project(beat: Beat, alone: bool) -> Path | None:
    """Looks into the folder again, so that a project saved after the scan is found too."""
    folder = beat.path.parent
    try:
        names = [name for name in os.listdir(folder) if is_project(name)]
    except OSError:
        return None
    dates = {path: date for name in belonging(names, beat, alone) if (date := _date(path := folder / name)) is not None}
    return max(dates, key=dates.get, default=None)


def belonging(names: Iterable[str], beat: Beat, alone: bool) -> list[str]:
    """Alone in its folder, a beat owns every project there. Next to other beats, only those with its name."""
    return [name for name in names if alone or _has_name_of(beat, Path(name).stem)]


def _has_name_of(beat: Beat, project: str) -> bool:
    bpm, key = parse_name(project)
    return beat_title(project) == beat_title(beat.name) and bpm in (None, beat.bpm) and key in (None, beat.key)


def _date(path: Path) -> float | None:
    try:
        details = path.stat()
    except OSError:
        return None
    return details.st_mtime if stat.S_ISREG(details.st_mode) else None


def start_project(path: Path) -> None:
    os.startfile(path)  # only exists on Windows
