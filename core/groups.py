from dataclasses import dataclass

from core.parser import KEYS, beat_title
from core.scanner import Beat


@dataclass(frozen=True)
class Group:
    main: Beat
    others: tuple[Beat, ...]


def group_key(beat: Beat) -> str:
    if beat.bpm is None and beat.key is None:
        return beat.name.casefold()
    return f"{beat_title(beat.name)}|{beat.bpm or ''}|{beat.key or ''}"


def group_beats(beats: list[Beat]) -> list[Group]:
    versions: dict[str, list[Beat]] = {}
    for beat in beats:
        versions.setdefault(group_key(beat), []).append(beat)
    groups = []
    for found in versions.values():
        main, *others = sorted(found, key=lambda beat: (-beat.modified, beat.name.casefold()))
        groups.append(Group(main, tuple(others)))
    return groups


def sort_groups(groups: list[Group], column: str, descending: bool) -> list[Group]:
    def value(group: Group) -> str | float | None:
        beat = group.main
        if column == "name":
            return beat.name.casefold()
        if column == "bpm":
            return beat.bpm
        if column == "key":
            return KEYS.index(beat.key) if beat.key else None
        if column == "folder":
            return beat.folder.casefold() or None
        return beat.modified or None

    by_name = sorted(groups, key=lambda group: group.main.name.casefold())
    known = [group for group in by_name if value(group) is not None]
    unknown = [group for group in by_name if value(group) is None]
    return sorted(known, key=value, reverse=descending) + unknown
