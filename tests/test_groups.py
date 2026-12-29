from pathlib import Path

import pytest

from core.groups import group_beats, group_key, sort_groups
from core.parser import beat_title, parse_beat
from core.scanner import Beat


def make(stem, modified=0.0, folder="Beats"):
    return Beat(Path(folder, f"{stem}.mp3"), stem, folder, *parse_beat(stem, Path(folder).name), modified)


def shown(groups):
    return [(group.main.name, [beat.name for beat in group.others]) for group in groups]


@pytest.mark.parametrize("stem, title", [
    ("Gameboy 160bpm bmin_4", "gameboy"),
    ("Gameboy_2", "gameboy"),
    ("Gameboy v3 160bpm bmin", "gameboy"),
    ("Gameboy (2) 160bpm bmin", "gameboy"),
    ("BEAT_83bpm_fmin_808", "beat"),
    ("orchestral try fmin 123bpm", "orchestraltry"),
    ("Track 2 140bpm gmin", "track2"),
    ("raf x galactico 80", "rafxgalactico80"),
    ("night in a major city 140bpm fmin", "nightinamajorcity"),
    ("orchestral try fm 123bpm", "orchestraltry"),
    ("x bpm140 gmin", "x"),
    ("x BPM 140 gmin_2", "x"),
    ("x 140-bpm gm", "x"),
    ("x 140_bpm gmin", "x"),
    ("140bpm gmin", "140bpmgmin"),
    ("140bpm gmin_2", "140bpmgmin"),
])
def test_beat_title(stem, title):
    assert beat_title(stem) == title


def test_newest_version_leads_the_group():
    beats = [make("x 90bpm emin", 1), make("x 90bpm emin_3", 3), make("x 90bpm emin Premix", 2)]
    assert shown(group_beats(beats)) == [("x 90bpm emin_3", ["x 90bpm emin Premix", "x 90bpm emin"])]


def test_versions_are_found_across_folders_and_by_folder_name():
    beats = [make("x 90bpm emin", 2), make("x_2", 1, "Collabs/x 90bpm emin")]
    assert shown(group_beats(beats)) == [("x 90bpm emin", ["x_2"])]


def test_every_bpm_spelling_belongs_to_the_same_group():
    stems = ["x bpm140 gmin", "x bpm140 gmin_2", "x BPM 140 gm", "x 140-bpm gmin", "x 140_bpm gmin", "x 140bpm gmin"]
    assert {group_key(make(stem)) for stem in stems} == {"x|140|gmin"}


def test_every_key_spelling_belongs_to_the_same_group():
    stems = ["x 140bpm a#min", "x 140bpm a#moll", "x 140bpm a♯ Moll_2", "x b♭min 140bpm", "x b♭-moll 140bpm"]
    assert {group_key(make(stem)) for stem in stems} == {"x|140|a#min"}


@pytest.mark.parametrize("first, second", [
    ("x 90bpm emin", "x 95bpm emin"),
    ("x 90bpm emin", "x 90bpm gmin"),
    ("Track 1 140bpm gmin", "Track 2 140bpm gmin"),
    ("Euro Million", "Euro Million_2"),
])
def test_different_beats_stay_apart(first, second):
    assert group_key(make(first)) != group_key(make(second))


BEATS = [make("b 140bpm cmaj", 1), make("A 90bpm bmin", 3), make("c", 2), make("d 90bpm cmin", 4)]


@pytest.mark.parametrize("column, descending, expected", [
    ("name", False, "Abcd"), ("name", True, "dcbA"),
    ("bpm", False, "Adbc"), ("bpm", True, "bAdc"),
    ("key", False, "dAbc"), ("key", True, "bAdc"),
    ("date", True, "dAcb"), ("date", False, "bcAd"),
])
def test_sort_groups(column, descending, expected):
    groups = sort_groups(group_beats(BEATS), column, descending)
    assert "".join(group.main.name[0] for group in groups) == expected
