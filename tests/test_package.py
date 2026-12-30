import os
import zipfile

import pytest

from core.package import save_package


@pytest.fixture
def beats(tmp_path):
    files = [tmp_path / "one/night 140bpm.mp3", tmp_path / "two/deeper/Märchen f♯min.wav"]
    for file in files:
        file.parent.mkdir(parents=True)
        file.write_bytes(file.name.encode() * 1000)
    return files


def contents(target):
    with zipfile.ZipFile(target) as package:
        assert package.testzip() is None
        return {name: package.read(name) for name in package.namelist()}


def test_contains_exactly_the_files_without_folders(tmp_path, beats):
    (tmp_path / "one/night 140bpm.flp").touch()
    save_package(tmp_path / "Beats.zip", beats)
    assert contents(tmp_path / "Beats.zip") == {file.name: file.read_bytes() for file in beats}
    assert not (tmp_path / "Beats.zip.tmp").exists()


@pytest.mark.parametrize("modified", [0, -1e9, 1e10])  # 1970, 1938 and 2286
def test_dates_a_zip_cannot_store_do_not_matter(tmp_path, beats, modified):
    os.utime(beats[0], (modified, modified))
    save_package(tmp_path / "Beats.zip", beats)
    assert len(contents(tmp_path / "Beats.zip")) == 2


def test_error_leaves_no_unfinished_file_and_keeps_the_old_zip(tmp_path, beats):
    target = tmp_path / "Beats.zip"
    target.write_bytes(b"old")
    with pytest.raises(FileNotFoundError):
        save_package(target, [*beats, tmp_path / "missing.mp3"])
    assert target.read_bytes() == b"old"
    assert not (tmp_path / "Beats.zip.tmp").exists()


def test_existing_zip_is_replaced(tmp_path, beats):
    target = tmp_path / "Beats.zip"
    target.write_bytes(b"old")
    save_package(target, beats[:1])
    assert list(contents(target)) == ["night 140bpm.mp3"]
