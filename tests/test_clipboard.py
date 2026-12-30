import struct
from pathlib import Path

from core.clipboard import file_list


def test_file_list_is_what_windows_expects():
    path = Path(r"C:\Beats\pi'erre, type beat\märchenkönig 140bpm f♯min.mp3")
    data = file_list(path)
    offset, x, y, outside_window, is_unicode = struct.unpack_from("<IiiII", data)
    assert (offset, x, y, outside_window, is_unicode) == (20, 0, 0, 0, 1)
    assert data[offset:].decode("utf-16-le") == f"{path}\0\0"  # one end for the path, one for the list


def test_file_list_contains_the_whole_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert file_list(Path("x.mp3"))[20:].decode("utf-16-le") == f"{tmp_path / 'x.mp3'}\0\0"


def test_file_list_contains_several_paths_in_their_order():
    paths = [Path(r"C:\Beats\b 90bpm.mp3"), Path(r"D:\märchen\a 100bpm.wav")]
    assert file_list(*paths)[20:].decode("utf-16-le") == f"{paths[0]}\0{paths[1]}\0\0"
