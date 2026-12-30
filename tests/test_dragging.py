import ctypes
import os
from ctypes import HRESULT, POINTER, WINFUNCTYPE, byref, c_void_p, wintypes

import pytest

from core import dragging
from core.clipboard import CF_HDROP
from core.dragging import drag_files


def test_file_windows_cannot_find_is_an_error(tmp_path):
    with pytest.raises(OSError):
        drag_files([tmp_path / "missing 140bpm.mp3"], 0)


def test_one_missing_file_among_others_is_an_error(tmp_path):
    (tmp_path / "there.mp3").touch()
    with pytest.raises(OSError):
        drag_files([tmp_path / "there.mp3", tmp_path / "missing.mp3"], 0)


class Format(ctypes.Structure):
    _fields_ = [("format", wintypes.WORD), ("device", c_void_p), ("aspect", wintypes.DWORD), ("index", wintypes.LONG),
                ("medium", wintypes.DWORD)]


class Medium(ctypes.Structure):
    _fields_ = [("medium", wintypes.DWORD), ("handle", c_void_p), ("owner", c_void_p)]


def dropped_files(data):
    """Reads the files like the program they are dropped into."""
    get_data = WINFUNCTYPE(HRESULT, POINTER(Format), POINTER(Medium))(3, "GetData")
    shell32, ole32 = ctypes.WinDLL("shell32"), ctypes.OleDLL("ole32")
    shell32.DragQueryFileW.argtypes = c_void_p, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT
    ole32.ReleaseStgMedium.argtypes, ole32.ReleaseStgMedium.restype = (POINTER(Medium),), None
    medium = Medium()
    get_data(data, byref(Format(CF_HDROP, None, 1, -1, 1)), byref(medium))
    names = []
    for index in range(shell32.DragQueryFileW(medium.handle, 0xFFFFFFFF, None, 0)):
        name = ctypes.create_unicode_buffer(1000)
        shell32.DragQueryFileW(medium.handle, index, name, len(name))
        names.append(name.value)
    ole32.ReleaseStgMedium(byref(medium))
    return names


@pytest.mark.parametrize("names", [
    ["one/a 90bpm.mp3"],
    ["one/b 90bpm.mp3", "two/deeper/märchen, 'f♯min'.wav", "one/a 90bpm.mp3"],
])
def test_files_from_different_folders_are_all_dropped(tmp_path, monkeypatch, names):
    paths = [tmp_path / name for name in names]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"beat")
    dropped, offered = [], []

    def drop(window, data, source, effects, effect):
        dropped.extend(dropped_files(data))
        offered.append(effects)

    monkeypatch.setattr(dragging, "_do_drag_drop", drop)
    drag_files(paths, 0)
    assert [os.path.normcase(name) for name in dropped] == [os.path.normcase(path) for path in paths]
    assert offered == [dragging.DROPEFFECT_COPY]  # never moved
