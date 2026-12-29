import re
from dataclasses import dataclass

from core.scanner import Beat
from core.text import normalize

BPM_INPUT = re.compile(r"(\d+)(?:\s*[-–—]\s*(\d+))?")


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


@dataclass(frozen=True)
class Query:
    name: str
    bpm: tuple[int, int] | None
    key: str | None
    incomplete: bool = False

    @property
    def words(self) -> list[str]:
        return [word for part in self.name.split() if (word := normalize(part))]

    @property
    def is_empty(self) -> bool:
        return not self.words and self.bpm is None and not self.key and not self.incomplete


def search(beats: list[Beat], query: Query) -> list[Beat]:
    words = query.words
    return [beat for beat in beats if _matches(beat, words, query)]


def _matches(beat: Beat, words: list[str], query: Query) -> bool:
    if query.bpm and (beat.bpm is None or not query.bpm[0] <= beat.bpm <= query.bpm[1]):
        return False
    if query.key and beat.key != query.key:
        return False
    if query.incomplete and beat.bpm is not None and beat.key is not None:
        return False
    name = normalize(beat.name)
    return all(word in name for word in words)
