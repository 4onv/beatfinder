import re
from dataclasses import dataclass

from core.text import normalize

NOTES = ["c", "c#", "d", "d#", "e", "f", "f#", "g", "g#", "a", "a#", "b"]
KEYS = [f"{note}min" for note in NOTES] + [f"{note}maj" for note in NOTES]

VERSION = re.compile(r"(?:_\d{1,2}|[\s_]+v\d{1,2}|\s*\(\d{1,2}\))+$", re.IGNORECASE)

ENHARMONIC = {
    "db": "c#", "eb": "d#", "gb": "f#", "ab": "g#", "bb": "a#",
    "cb": "b", "fb": "e", "e#": "f", "b#": "c",
}

KEY = r"(?<![a-z0-9#])(?P<note>[a-g][#b]?)[\s_-]?(?P<mode>minor|major|min|maj)(?![a-z])"
SHORT_MINOR = r"(?<![a-z0-9#])(?P<note>[a-g][#b]?)m(?![a-z])"
NUMBER = r"(\d{2,3})(?:[.,]\d+)?"
BETWEEN = r"(?:\s*|[_-])"
NOT_A_MAJOR_CITY = r"(?!a[\s_](?:minor|major|min|maj)[\s_-]+[a-z])"
NOT_I_AM = r"(?<!^i[\s_](?=am))(?<![\W_]i[\s_](?=am))"


@dataclass(frozen=True)
class Spelling:
    """One way to write the BPM, with the places next to it where a key can stand."""

    bpm: re.Pattern
    key_places: tuple[re.Pattern, ...]


def _spelling(bpm: str, before_key: str, after_key: str) -> Spelling:
    before_key, after_key = before_key + r"[\W_]+", r"[\W_]+" + after_key
    # The most reliable place comes first, because titles can contain words that look like keys.
    places = (
        before_key + KEY,
        KEY + after_key,
        NOT_A_MAJOR_CITY + KEY,
        before_key + SHORT_MINOR,
        NOT_I_AM + SHORT_MINOR + after_key,
    )
    return Spelling(re.compile(bpm, re.IGNORECASE), tuple(re.compile(place, re.IGNORECASE) for place in places))


def _number_first(between: str) -> Spelling:
    bpm = NUMBER + between + "b+pm"
    return _spelling(r"(?<![\d.,])" + bpm, "b+pm+", bpm)


def _number_last(between: str) -> Spelling:
    bpm = r"(?<![a-z])b+pm+" + between + NUMBER + r"(?!\d)"
    return _spelling(bpm, bpm, bpm)


Spellings = tuple[Spelling, ...]

# The first one found in a name counts, so "140bpm 808" stays 140.
SPELLINGS: Spellings = (_number_first(BETWEEN), _number_last(BETWEEN))
# What Beatfinder understood before. Only needed to find stars and tags saved back then.
OLD_SPELLINGS: Spellings = (_number_first(r"\s*"),)


def parse_name(stem: str, spellings: Spellings = SPELLINGS) -> tuple[int | None, str | None]:
    bpm, key = _find_details(stem, spellings)
    return int(bpm[1]) if bpm else None, _key_name(key) if key else None


def parse_beat(stem: str, folder_name: str, spellings: Spellings = SPELLINGS) -> tuple[int | None, str | None]:
    bpm, key = parse_name(stem, spellings)
    if bpm is not None and key is not None:
        return bpm, key
    title = normalize(_before_details(folder_name, spellings))
    if not title or title not in normalize(stem):
        return bpm, key
    folder_bpm, folder_key = parse_name(folder_name, spellings)
    return bpm if bpm is not None else folder_bpm, key or folder_key


def _find_details(text: str, spellings: Spellings) -> tuple[re.Match | None, re.Match | None]:
    used = next((spelling for spelling in spellings if spelling.bpm.search(text)), spellings[0])
    key = next((match for place in used.key_places if (match := place.search(text))), None)
    return used.bpm.search(text), key


def _key_name(match: re.Match) -> str:
    note = match["note"].lower()
    mode = match.groupdict().get("mode") or "min"
    return ENHARMONIC.get(note, note) + mode[:3].lower()


def beat_title(stem: str, spellings: Spellings = SPELLINGS) -> str:
    """The name without BPM, key and version, the same for every version of a beat."""
    return _without_version(_before_details(stem, spellings)) or _without_version(stem)


def _without_version(text: str) -> str:
    return normalize(VERSION.sub("", text.rstrip(" _-")))


def _before_details(text: str, spellings: Spellings) -> str:
    bpm, key = _find_details(text, spellings)
    starts = [bpm.start()] if bpm else []
    if key:
        starts.append(key.start("note"))
    return text[:min(starts, default=len(text))]
