import re
from dataclasses import dataclass

from core.marks import Marks
from core.scanner import Beat
from core.text import normalize, search_forms

DECIMALS = r"(?:[.,]\d+)?"  # beats are stored without them, so they do not count here either
BPM_INPUT = re.compile(rf"(\d+){DECIMALS}(?:\s*[-–—]\s*(\d+){DECIMALS})?")


def parse_bpm_input(text: str) -> tuple[int, int] | None:
    text = text.strip()
    if not text:
        return None
    match = BPM_INPUT.fullmatch(text)
    if not match:
        raise ValueError(text)
    first = int(match[1])
    second = int(match[2] or first)
    return min(first, second), max(first, second)


def parse_bpm_range(first: str, last: str) -> tuple[int, int] | None:
    """Only the first field means exactly this BPM, only the second one means everything up to it."""
    if not last.strip():
        return parse_bpm_input(first)
    return parse_bpm_input(f"{first.strip() or 0}-{last.strip()}")


@dataclass(frozen=True)
class Query:
    name: str
    bpm: tuple[int, int] | None
    key: str | None
    incomplete: bool = False
    favourites: bool = False
    tag: str = ""
    hidden: frozenset[str] = frozenset()  # tags in casefold

    @property
    def words(self) -> list[str]:
        return [word for part in self.name.split() if (word := normalize(part))]

    @property
    def is_empty(self) -> bool:
        return not (
            self.words or self.bpm or self.key or self.incomplete or self.favourites or self.tag or self.hidden)


def search(beats: list[Beat], query: Query, marks: Marks) -> list[Beat]:
    words = [search_forms(word) for word in query.words]
    return [beat for beat in beats if _matches(beat, words, query, marks)]


def is_hidden(tags: tuple[str, ...], hidden: frozenset[str], chosen: str) -> bool:
    """The chosen tag wins over hiding the same tag, otherwise choosing it would show an empty list."""
    return not (hidden - {chosen.casefold()}).isdisjoint(tag.casefold() for tag in tags)


def _matches(beat: Beat, words: list[tuple[str, str]], query: Query, marks: Marks) -> bool:
    if query.bpm and (beat.bpm is None or not query.bpm[0] <= beat.bpm <= query.bpm[1]):
        return False
    if query.key and beat.key != query.key:
        return False
    if query.incomplete and beat.bpm is not None and beat.key is not None:
        return False
    if query.favourites and not marks.get(beat).favourite:
        return False
    if query.tag and query.tag.casefold() not in (tag.casefold() for tag in marks.get(beat).tags):
        return False
    if query.hidden and is_hidden(marks.get(beat).tags, query.hidden, query.tag):
        return False
    plain, spelled_out = search_forms(beat.name)
    return all(word in plain or long_word in spelled_out for word, long_word in words)
