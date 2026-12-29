from dataclasses import dataclass

from core.parser import KEYS, OLD_SPELLINGS, SPELLINGS, Spellings, beat_title, parse_beat
from core.scanner import Beat


@dataclass(frozen=True)
class Group:
    main: Beat
    others: tuple[Beat, ...]


def group_key(beat: Beat) -> str:
    return _group_key(beat.name, beat.bpm, beat.key, SPELLINGS)


def old_group_keys(beat: Beat) -> list[str]:
    """The keys this beat had before Beatfinder understood more spellings, in the order of OLD_SPELLINGS."""
    folder = beat.path.parent.name
    return [_group_key(beat.name, *parse_beat(beat.name, folder, old), old) for old in OLD_SPELLINGS]


def _group_key(name: str, bpm: int | None, key: str | None, spellings: Spellings) -> str:
    if bpm is None and key is None:
        return name.casefold()
    return f"{beat_title(name, spellings)}|{bpm or ''}|{key or ''}"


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
