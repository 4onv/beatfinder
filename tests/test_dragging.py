import pytest

from core.dragging import drag_file


def test_file_windows_cannot_find_is_an_error(tmp_path):
    with pytest.raises(OSError):
        drag_file(tmp_path / "missing 140bpm.mp3", 0)
