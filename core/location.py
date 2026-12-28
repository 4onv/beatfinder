"""Finds the beat folder again, even when Windows gives the USB stick another drive letter."""
import ctypes
import sys
from pathlib import Path
from string import ascii_uppercase

from core.config import Config

NO_DISK_DIALOGS = 1  # otherwise Windows complains about empty card readers
NETWORK_DRIVE, CD_DRIVE = 4, 5


def drive_id(path: Path) -> str:
    """The volume serial number. Letters change and two sticks can share a name, but this stays with the stick."""
    if sys.platform != "win32" or not path.anchor:
        return ""
    kernel32 = ctypes.windll.kernel32
    kernel32.SetThreadErrorMode(NO_DISK_DIALOGS, None)
    serial = ctypes.c_uint32()
    if not kernel32.GetVolumeInformationW(path.anchor, None, 0, ctypes.byref(serial), None, None, None, 0):
        return ""
    return f"{serial.value >> 16:04X}-{serial.value & 0xFFFF:04X}"


def drives() -> list[Path]:
    """Every drive that can hold beats, without network drives, because unreachable ones block for a long time."""
    if sys.platform != "win32":
        return []
    kernel32 = ctypes.windll.kernel32
    used = kernel32.GetLogicalDrives()
    roots = [f"{letter}:\\" for bit, letter in enumerate(ascii_uppercase) if used >> bit & 1]
    return [Path(root) for root in roots if kernel32.GetDriveTypeW(root) not in (NETWORK_DRIVE, CD_DRIVE)]


def find_beats_folder(config: Config, program: Path) -> Path | None:
    if not config.beats_folder:
        # Beatfinder lies on the stick, right next to the folders it should search.
        return program if any((program / folder).is_dir() for folder in config.search_folders) else None

    folder = program / f"{config.beats_folder}/"  # the slash turns "F:" into the whole drive
    if not config.beats_drive or drive_id(folder) == config.beats_drive:
        return folder if folder.is_dir() else None
    for drive in drives():
        moved = drive / folder.relative_to(folder.anchor)
        if drive_id(drive) == config.beats_drive and moved.is_dir():
            return moved
    return None
