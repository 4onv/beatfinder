from pathlib import PureWindowsPath

from core.explorer import explorer_command


def test_explorer_command_quotes_only_the_path():
    path = PureWindowsPath(r"F:\Beats\pi'erre, type beat\märchenkönig 140bpm fmin.mp3")
    assert explorer_command(path) == (
        'explorer /select,"F:\\Beats\\pi\'erre, type beat\\märchenkönig 140bpm fmin.mp3"'
    )
