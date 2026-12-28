import sys
from pathlib import Path

import main

PROJECT = Path(main.__file__).resolve().parent


def test_without_root_the_config_decides():
    assert main.resolve_paths([]) == (None, PROJECT / "config.json")


def test_root_does_not_move_the_config(tmp_path):
    assert main.resolve_paths(["--root", str(tmp_path)]) == (tmp_path, PROJECT / "config.json")


def test_exe_keeps_the_config_in_its_own_folder(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "Beatfinder.exe"))
    assert main.resolve_paths([]) == (None, tmp_path / "config.json")
