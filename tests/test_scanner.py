import os

import pytest

from core.config import Config
from core.scanner import Beat, is_excluded, is_short, scan


def make_config(folders=("Beats",), exclude=(), extensions=("mp3", "wav", "flac", "ogg")):
    return Config(search_folders=list(folders), exclude_folders=list(exclude), extensions=list(extensions))


def touch(root, *paths):
    for path in paths:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.touch()


def names(result):
    return [beat.name for beat in result.beats]


def test_beat_fields(tmp_path):
    path = "Beats/FL 25.2 Beats/perimeter 93bpm emin/rappen auf perimeter.mp3"
    touch(tmp_path, path)
    os.utime(tmp_path / path, (1000, 1000))
    assert scan(tmp_path, make_config()).beats == [Beat(
        path=tmp_path / "Beats/FL 25.2 Beats/perimeter 93bpm emin/rappen auf perimeter.mp3",
        name="rappen auf perimeter",
        folder="Beats/FL 25.2 Beats/perimeter 93bpm emin",
        bpm=93,
        key="emin",
        modified=1000.0,
    )]


def test_excludes_folder_at_any_depth(tmp_path):
    touch(tmp_path, "Beats/a/b/.SCRAPBOOK/x 90bpm emin.mp3", "Beats/a/b/y.mp3")
    assert names(scan(tmp_path, make_config(exclude=[".scrapbook"]))) == ["y"]


def test_fl_25_excluded_but_fl_25_2_found(tmp_path):
    touch(tmp_path, "Beats/FL 25 Beats/old.mp3", "Beats/FL 25.2 Beats/new.mp3")
    assert names(scan(tmp_path, make_config(exclude=["FL25 Beats"]))) == ["new"]


def test_search_folder_itself_is_never_excluded(tmp_path):
    touch(tmp_path, "Audio/x.mp3")
    assert names(scan(tmp_path, make_config(["Audio"], ["Audio"]))) == ["x"]


def test_only_audio_files(tmp_path):
    touch(tmp_path, "Beats/a.flp", "Beats/b.txt", "Beats/c.MP3", "Beats/mp3")
    assert names(scan(tmp_path, make_config())) == ["c"]


def test_folder_named_like_audio_file_is_not_a_beat(tmp_path):
    (tmp_path / "Beats/bittersweet.wav").mkdir(parents=True)
    assert scan(tmp_path, make_config()).beats == []


def test_missing_search_folder_is_reported(tmp_path):
    touch(tmp_path, "Beats/x.mp3")
    result = scan(tmp_path, make_config(["Beats", "Collabs"]))
    assert result.missing_folders == ["Collabs"]
    assert names(result) == ["x"]


def test_no_search_folders_means_everything(tmp_path):
    touch(tmp_path, "top.mp3", "Trap/x.mp3", "Trap/Backup/old.mp3")
    result = scan(tmp_path, make_config([], ["Backup"]))
    assert [(beat.name, beat.folder) for beat in result.beats] == [("top", ""), ("x", "Trap")]
    assert result.missing_folders == []


def test_windows_folders_on_a_drive_are_always_skipped(tmp_path):
    touch(tmp_path, "$RECYCLE.BIN/S-1-5/$R1.mp3", "System Volume Information/x.mp3", "y.mp3")
    assert names(scan(tmp_path, make_config([]))) == ["y"]


def test_sorted_by_name_ignoring_case(tmp_path):
    touch(tmp_path, "Beats/b.mp3", "Beats/C.mp3", "Beats/z/A.mp3")
    assert names(scan(tmp_path, make_config())) == ["A", "b", "C"]


@pytest.mark.parametrize("name, patterns, expected", [
    ("!STEMS LONG GONE", ["Stem*"], True),
    ("!STEM", ["Stem*"], True),
    ("stems", ["Stem*"], True),
    ("Vocal Stems", ["Stem*"], False),
    ("FL 25.2 Beats", ["FL25 Beats"], False),
    ("Beats", ["*", "!!!", ""], False),
    ("...", ["!!!"], False),
])
def test_is_excluded(name, patterns, expected):
    assert is_excluded(name, patterns) is expected


@pytest.mark.parametrize("stem, expected", [
    ("Destiny_SHORT", True),
    ("Destiny SHORT 2", True),
    ("short story 90bpm", False),
    ("Short 90bpm", False),
    ("SHORTY 90bpm", False),
])
def test_is_short(stem, expected):
    assert is_short(stem) is expected


def test_shorts_are_skipped(tmp_path):
    touch(tmp_path, "Beats/Destiny_SHORT.mp3", "Beats/Destiny.mp3")
    assert names(scan(tmp_path, make_config())) == ["Destiny"]


@pytest.mark.parametrize("extensions, winner", [(["mp3", "wav"], ".mp3"), (["wav", "mp3"], ".wav")])
def test_first_configured_format_wins(tmp_path, extensions, winner):
    touch(tmp_path, "Beats/x 90bpm.mp3", "Beats/X 90bpm.wav")
    assert [beat.path.suffix for beat in scan(tmp_path, make_config(extensions=extensions)).beats] == [winner]


def test_same_name_in_two_folders_is_listed_once(tmp_path):
    touch(tmp_path, "Beats/b/x.mp3", "Beats/a/x.mp3", "Beats/b/x_2.mp3")
    beats = scan(tmp_path, make_config()).beats
    assert [(beat.name, beat.folder) for beat in beats] == [("x", "Beats/a"), ("x_2", "Beats/b")]
