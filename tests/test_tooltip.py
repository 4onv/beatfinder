import tkinter as tk
from tkinter import ttk

import pytest

from core.tooltip import Tooltip


@pytest.fixture
def root():
    root = tk.Tk()
    yield root
    root.destroy()


@pytest.fixture
def tooltip(root):
    return Tooltip(root)


def popup(root):
    return next(child for child in root.winfo_children() if isinstance(child, tk.Toplevel))


def test_show_sets_the_text_and_leaves_the_focus_where_it_was(root, tooltip):
    entry = ttk.Entry(root)
    entry.pack()
    root.update()
    entry.focus_force()
    root.update()
    before = str(root.tk.call("focus"))
    tooltip.show("night drive.mp3", 100, 100)
    root.update()
    assert tooltip.text == "night drive.mp3"
    assert popup(root).winfo_viewable()
    assert str(root.tk.call("focus")) == before == str(entry)


def test_hiding_twice_is_fine(root, tooltip):
    tooltip.show("night drive.mp3", 100, 100)
    for _ in range(2):
        tooltip.hide()
        root.update()
        assert tooltip.text == "" and not popup(root).winfo_viewable()


@pytest.mark.parametrize("text", ["night drive 140bpm f#min.mp3", "a very long folder/" * 20])
def test_it_stays_on_the_screen_and_never_under_the_mouse(root, tooltip, text):
    right, bottom = root.winfo_screenwidth(), root.winfo_screenheight()
    for x, y in ((100, 100), (right - 5, 100), (100, bottom - 5), (right - 5, bottom - 5)):
        tooltip.show(text, x, y)
        root.update()
        window = popup(root)
        left, top = window.winfo_rootx(), window.winfo_rooty()
        width, height = window.winfo_width(), window.winfo_height()
        assert 0 <= left and left + width <= right and 0 <= top and top + height <= bottom
        assert not (left <= x < left + width and top <= y < top + height)
