import os

import pytest

from core import fingerprint
from core.fingerprint import SAMPLE_SIZE, SAMPLES, is_gone, read_file

BIG = SAMPLES * SAMPLE_SIZE * 3


def write(path, content):
    path.write_bytes(content)
    return path


def test_the_same_content_is_recognized_under_another_name(tmp_path):
    first = read_file(write(tmp_path / "a.mp3", b"beat"))
    second = read_file(write(tmp_path / "b.mp3", b"beat"))
    assert first.content == second.content and first.place != second.place


@pytest.mark.parametrize("size", [100, SAMPLES * SAMPLE_SIZE, BIG])
@pytest.mark.parametrize("changed", ["start", "end"])
def test_files_of_the_same_size_are_told_apart(tmp_path, size, changed):
    content = bytearray(size)
    first = read_file(write(tmp_path / "a.wav", content))
    content[0 if changed == "start" else -1] = 1
    assert read_file(write(tmp_path / "b.wav", content)).content != first.content


def test_beats_with_the_same_beginning_and_end_are_told_apart(tmp_path):
    first = read_file(write(tmp_path / "a.wav", bytes(BIG)))
    middle = b"\0" * (BIG // 3) + b"\1" * (BIG // 3) + b"\0" * (BIG - BIG // 3 * 2)
    assert read_file(write(tmp_path / "b.wav", middle)).content != first.content


def test_empty_and_missing_files_have_no_fingerprint(tmp_path):
    assert read_file(write(tmp_path / "a.mp3", b"")) is None
    assert read_file(tmp_path / "b.mp3") is None


def test_reading_leaves_the_file_as_it_was(tmp_path):
    path = write(tmp_path / "a.mp3", b"beat")
    os.utime(path, (1000, 1000))
    file = read_file(path)
    assert path.read_bytes() == b"beat" and path.stat().st_mtime == file.modified == 1000


def test_a_file_is_only_gone_if_its_drive_is_there(tmp_path):
    path = write(tmp_path / "a.mp3", b"beat")
    file = read_file(path)
    drives = {file.drive: path.anchor}
    assert not is_gone(file, drives)
    path.unlink()
    assert is_gone(file, drives)
    assert not is_gone(file, {})


def test_a_file_that_cannot_be_checked_is_not_gone(tmp_path, monkeypatch):
    path = write(tmp_path / "a.mp3", b"beat")
    file = read_file(path)
    monkeypatch.setattr(fingerprint.os, "stat", lambda *_, **__: (_ for _ in ()).throw(PermissionError("denied")))
    assert not is_gone(file, {file.drive: path.anchor})
