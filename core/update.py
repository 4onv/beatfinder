"""Finds a newer Beatfinder.exe on GitHub. Only the .exe updates itself, see docs/auto-update.md."""
import json
import os
import re
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

PROJECT = "https://github.com/suspectedesp/beatfinder"
PROGRAM = "Beatfinder.exe"  # how the file is called on GitHub, on the PC it can have another name
LARGEST = 100 * 1024 * 1024  # bytes
VERSION_NUMBER = re.compile("(0|[1-9][0-9]{0,5})[.](0|[1-9][0-9]{0,5})[.](0|[1-9][0-9]{0,5})")


@dataclass(frozen=True)
class Release:
    version: str
    url: str
    size: int
    sha256: str


@dataclass(frozen=True)
class UpdateState:
    last_check: str = ""
    installed: str = ""  # by an update, so that a release with a forgotten version number is not installed every day


def load_state(path: Path) -> UpdateState:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        state = UpdateState(data.get("last_check", ""), data.get("installed", ""))
    except (OSError, ValueError, AttributeError, RecursionError):
        return UpdateState()
    return state if isinstance(state.last_check, str) and isinstance(state.installed, str) else UpdateState()


def save_state(path: Path, state: UpdateState) -> None:
    unfinished = path.with_name(path.name + ".tmp")
    with unfinished.open("w", encoding="utf-8") as file:
        file.write(json.dumps(asdict(state)) + "\n")
        file.flush()
        os.fsync(file.fileno())  # the stick may be pulled out right after
    os.replace(unfinished, path)


def may_check(path: Path, today: date) -> bool:
    """Once a day. The date is saved first, so a failed check counts too."""
    state = load_state(path)
    if state.last_check == today.isoformat():
        return False
    try:
        save_state(path, UpdateState(today.isoformat(), state.installed))
    except OSError:
        return False
    return True


def find_update(answer: str | bytes, current: str, installed: str) -> Release | None:
    """Only a complete official release that is newer. Nothing in the answer is trusted before it is checked."""
    try:
        release = json.loads(answer)
        tag = release["tag_name"]
        if release["draft"] is not False or release["prerelease"] is not False or not isinstance(tag, str):
            return None
        version = tag.removeprefix("v")
        if tag != f"v{version}" or not _is_newer(version, current) or version == installed:
            return None
        file, = (asset for asset in release["assets"] if asset["name"] == PROGRAM)
        size, digest = file["size"], file["digest"]
        if file["state"] != "uploaded" or type(size) is not int or not 0 < size <= LARGEST:
            return None
        sha256 = re.fullmatch("sha256:([0-9a-f]{64})", digest)
        url = f"{PROJECT}/releases/download/{tag}/{PROGRAM}"
        if not sha256 or file["browser_download_url"] != url:
            return None
    except (ValueError, TypeError, KeyError, RecursionError):
        return None
    return Release(version, url, size, sha256[1])


def _is_newer(version: str, current: str) -> bool:
    new, old = VERSION_NUMBER.fullmatch(version), VERSION_NUMBER.fullmatch(current)
    return bool(new and old) and [int(part) for part in new.groups()] > [int(part) for part in old.groups()]
