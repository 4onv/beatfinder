import subprocess
from pathlib import Path

import pytest

from core import location
from core.config import Config
from core.location import drive_id, find_beats_folder


def make_config(folder="", drive="", search_folders=()):
    return Config(
        beats_folder=folder, beats_drive=drive, search_folders=list(search_folders), exclude_folders=[], extensions=["mp3"],
    )


@pytest.fixture
def plugged_in(monkeypatch, tmp_path):
    """Folders stand in for drives: plugged_in["E"] = "1111-1111" creates one."""
    ids = {}

    class Drives(dict):
        def __setitem__(self, letter, serial):
            (tmp_path / letter).mkdir()
            ids[tmp_path / letter] = serial

    monkeypatch.setattr(location, "drives", lambda: list(ids))
    monkeypatch.setattr(location, "drive_id", lambda path: ids.get(path, "C000-0000"))
    return Drives()


def test_drive_id_is_the_serial_number_windows_shows():
    shown = subprocess.run("vol C:", shell=True, capture_output=True, text=True, errors="replace").stdout.split()[-1]
    assert drive_id(Path("C:/Windows")) == shown


def test_unknown_drive_has_no_id():
    assert drive_id(Path("relative")) == ""


def test_drives_contains_the_system_drive():
    assert Path("C:/") in location.drives()


def test_nothing_chosen_yet(tmp_path):
    assert find_beats_folder(make_config(), tmp_path) is None
    assert find_beats_folder(make_config(search_folders=["Beats"]), tmp_path) is None


def test_program_next_to_the_search_folders_needs_no_choice(tmp_path):
    (tmp_path / "Beats").mkdir()
    assert find_beats_folder(make_config(search_folders=["Beats", "Collabs"]), tmp_path) == tmp_path


def test_chosen_folder_wins_over_the_program_folder(tmp_path):
    (tmp_path / "Beats").mkdir()
    (tmp_path / "chosen").mkdir()
    config = make_config((tmp_path / "chosen").as_posix(), drive_id(tmp_path), ["Beats"])
    assert find_beats_folder(config, tmp_path) == tmp_path / "chosen"


def test_folder_without_a_drive_id_is_used_as_written(tmp_path):
    (tmp_path / "chosen").mkdir()
    assert find_beats_folder(make_config((tmp_path / "chosen").as_posix()), tmp_path) == tmp_path / "chosen"
    assert find_beats_folder(make_config("chosen"), tmp_path) == tmp_path / "chosen"
    assert find_beats_folder(make_config("gone"), tmp_path) is None


def test_drive_letter_without_slash_means_the_whole_drive(tmp_path):
    assert find_beats_folder(make_config("C:"), tmp_path) == Path("C:/")


def test_stick_is_found_under_another_letter(plugged_in, tmp_path):
    plugged_in["E"] = "1111-1111"
    plugged_in["G"] = "2222-2222"
    (tmp_path / "G" / "Music").mkdir()
    assert find_beats_folder(make_config("Q:/", "2222-2222"), tmp_path) == tmp_path / "G"
    assert find_beats_folder(make_config("Q:/Music", "2222-2222"), tmp_path) == tmp_path / "G" / "Music"


def test_other_stick_under_the_old_letter_is_not_used(plugged_in, tmp_path):
    plugged_in["E"] = "1111-1111"
    assert find_beats_folder(make_config("C:/", "2222-2222"), tmp_path) is None
