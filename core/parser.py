import re

from core.text import normalize

NOTES = ["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"]
KEYS = [f"{note}min" for note in NOTES] + [f"{note}maj" for note in NOTES]

BPM = re.compile(r"(?<![\d.,])(\d{2,3})(?:[.,]\d+)?\s*b+pm", re.IGNORECASE)
KEY = re.compile(r"(?<![a-z0-9#])([a-g])(#|b)?\s?(minor|major|min|maj)(?![a-z])", re.IGNORECASE)
SHORT_MINOR = re.compile(r"b+pm+[\s_]+([a-g])(#|b)?m(?![a-z])", re.IGNORECASE)
VERSION = re.compile(r"(?:_\d{1,2}|[\s_]+v\d{1,2}|\s*\(\d{1,2}\))+$", re.IGNORECASE)

ENHARMONIC = {
    "db": "c#", "eb": "d#", "gb": "f#", "ab": "g#", "bb": "a#",
    "cb": "b", "fb": "e", "e#": "f", "b#": "c",
}


def parse_name(stem: str) -> tuple[int | None, str | None]:
    bpm = BPM.search(stem)
    return int(bpm[1]) if bpm else None, _parse_key(stem)


def parse_beat(stem: str, folder_name: str) -> tuple[int | None, str | None]:
    bpm, key = parse_name(stem)
    if bpm is not None and key is not None:
        return bpm, key
    title = normalize(_before_details(folder_name))
    if not title or title not in normalize(stem):
        return bpm, key
    folder_bpm, folder_key = parse_name(folder_name)
    return bpm if bpm is not None else folder_bpm, key or folder_key


def _parse_key(stem: str) -> str | None:
    match = KEY.search(stem)
    mode = "min"
    if match:
        mode = match[3][:3].lower()
    else:
        match = SHORT_MINOR.search(stem)
        if not match:
            return None
    note = (match[1] + (match[2] or "")).lower()
    return ENHARMONIC.get(note, note) + mode


def beat_title(stem: str) -> str:
    """The name without BPM, key and version, the same for every version of a beat."""
    return _without_version(_before_details(stem)) or _without_version(stem)


def _without_version(text: str) -> str:
    return normalize(VERSION.sub("", text.rstrip(" _-")))


def _before_details(text: str) -> str:
    starts = [match.start() for pattern in (BPM, KEY, SHORT_MINOR) if (match := pattern.search(text))]
    return text[:min(starts, default=len(text))]
