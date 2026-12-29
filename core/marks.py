import json
import os
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from core.groups import group_key
from core.scanner import Beat

WRONG_FORMAT = "marks.json is not in the expected format."


class MarksError(Exception):
    pass


@dataclass(frozen=True)
class Mark:
    favourite: bool = False
    tags: tuple[str, ...] = ()


class Marks:
    """Stars and tags. They belong to a beat with all its versions, not to a file."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._marks: dict[str, Mark] = {}
        self._problem = ""

    def load(self) -> None:
        try:
            self._marks = _read(self.path)
        except MarksError as error:
            self._problem = str(error)
            raise
        self._problem = ""

    def get(self, beat: Beat) -> Mark:
        return self._marks.get(group_key(beat), Mark())

    def tags(self) -> list[str]:
        spellings: dict[str, str] = {}
        for mark in self._marks.values():
            for tag in mark.tags:
                spellings.setdefault(tag.casefold(), tag)
        return [spellings[tag] for tag in sorted(spellings)]

    def toggle_favourite(self, beat: Beat) -> None:
        mark = self.get(beat)
        self._save(beat, replace(mark, favourite=not mark.favourite))

    def add_tag(self, beat: Beat, tag: str) -> None:
        if " ".join(tag.split()).casefold() not in (known.casefold() for known in self.get(beat).tags):
            self.toggle_tag(beat, tag)

    def toggle_tag(self, beat: Beat, tag: str) -> None:
        tag = " ".join(tag.split())
        if not tag:
            return
        mark = self.get(beat)
        tags = [known for known in mark.tags if known.casefold() != tag.casefold()]
        if len(tags) == len(mark.tags):
            tags.append(next((known for known in self.tags() if known.casefold() == tag.casefold()), tag))
        self._save(beat, replace(mark, tags=tuple(sorted(tags, key=str.casefold))))

    def _save(self, beat: Beat, mark: Mark) -> None:
        if self._problem:
            raise MarksError(self._problem)  # saving would destroy what is still in the file
        marks = {**self._marks, group_key(beat): mark}
        if mark == Mark():
            del marks[group_key(beat)]
        _write(self.path, marks)
        self._marks = marks


def _read(path: Path) -> dict[str, Mark]:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as error:
        raise MarksError(f"marks.json has a mistake in line {error.lineno}, column {error.colno}.") from error
    except UnicodeDecodeError as error:
        raise MarksError("marks.json must be saved as UTF-8.") from error
    except OSError as error:
        raise MarksError(f"marks.json cannot be read: {error.strerror}") from error
    if not isinstance(data, dict):
        raise MarksError(WRONG_FORMAT)
    return {key: _parse(entry) for key, entry in data.items()}


def _parse(entry: object) -> Mark:
    if not isinstance(entry, dict):
        raise MarksError(WRONG_FORMAT)
    favourite, tags = entry.get("favourite", False), entry.get("tags", [])
    if not isinstance(favourite, bool) or not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
        raise MarksError(WRONG_FORMAT)
    return Mark(favourite, tuple(tags))


def _write(path: Path, marks: dict[str, Mark]) -> None:
    text = json.dumps({key: asdict(marks[key]) for key in sorted(marks)}, indent=2, ensure_ascii=False)
    unfinished = path.with_name(path.name + ".tmp")
    try:
        with unfinished.open("w", encoding="utf-8") as file:
            file.write(text + "\n")
            file.flush()
            os.fsync(file.fileno())  # the stick may be pulled out right after
        os.replace(unfinished, path)
    except OSError as error:
        raise MarksError(f"marks.json cannot be saved in this folder:\n{path.parent}") from error
