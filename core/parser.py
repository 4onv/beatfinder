import re

from core.text import normalize

NOTES = ["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"]
KEYS = [f"{note}min" for note in NOTES] + [f"{note}maj" for note in NOTES]

BPM = re.compile(r"(?<![\d.,])(\d{2,3})(?:[.,]\d+)?\s*b+pm", re.IGNORECASE)
VERSION = re.compile(r"(?:_\d{1,2}|[\s_]+v\d{1,2}|\s*\(\d{1,2}\))+$", re.IGNORECASE)

ENHARMONIC = {
    "db": "c#", "eb": "d#", "gb": "f#", "ab": "g#", "bb": "a#",
    "cb": "b", "fb": "e", "e#": "f", "b#": "c",
}

KEY = r"(?<![a-z0-9#])(?P<note>[a-g][#b]?)[\s_-]?(?P<mode>minor|major|min|maj)(?![a-z])"
SHORT_MINOR = r"(?<![a-z0-9#])(?P<note>[a-g][#b]?)m(?![a-z])"
AFTER_BPM = r"b+pm+[\W_]+"
BEFORE_BPM = r"[\W_]+\d{2,3}(?:[.,]\d+)?\s*b+pm"
NOT_A_MAJOR_CITY = r"(?!a[\s_](?:minor|major|min|maj)[\s_-]+[a-z])"
NOT_I_AM = r"(?<!^i[\s_](?=am))(?<![\W_]i[\s_](?=am))"

# The most reliable place comes first, because titles can contain words that look like keys.
KEY_PLACES = [re.compile(pattern, re.IGNORECASE) for pattern in (
    AFTER_BPM + KEY,
    KEY + BEFORE_BPM,
    NOT_A_MAJOR_CITY + KEY,
    AFTER_BPM + SHORT_MINOR,
    NOT_I_AM + SHORT_MINOR + BEFORE_BPM,
)]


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


def _find_key(text: str) -> re.Match | None:
    return next((match for place in KEY_PLACES if (match := place.search(text))), None)


def _parse_key(stem: str) -> str | None:
    match = _find_key(stem)
    if not match:
        return None
    note = match["note"].lower()
    mode = match.groupdict().get("mode") or "min"
    return ENHARMONIC.get(note, note) + mode[:3].lower()


def beat_title(stem: str) -> str:
    """The name without BPM, key and version, the same for every version of a beat."""
    return _without_version(_before_details(stem)) or _without_version(stem)


def _without_version(text: str) -> str:
    return normalize(VERSION.sub("", text.rstrip(" _-")))


def _before_details(text: str) -> str:
    bpm, key = BPM.search(text), _find_key(text)
    starts = [bpm.start()] if bpm else []
    if key:
        starts.append(key.start("note"))
    return text[:min(starts, default=len(text))]
