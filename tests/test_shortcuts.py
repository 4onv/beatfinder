import tkinter as tk

import pytest

from core.shortcuts import SHORTCUTS, show_shortcuts
from core.version import VERSION


@pytest.fixture
def root():
    root = tk.Tk()
    yield root
    root.destroy()


def texts(widget):
    own = [str(widget["text"])] if widget.winfo_class() == "TLabel" else []
    return own + [text for child in widget.winfo_children() for text in texts(child)]


def test_the_window_shows_every_shortcut_and_the_version(root):
    window = show_shortcuts(root)
    root.update()
    assert window.winfo_viewable()
    assert texts(window) == [*(text for shortcut in SHORTCUTS for text in shortcut), f"Beatfinder {VERSION}"]


@pytest.mark.parametrize("key", ["<Escape>", "<F1>"])
def test_the_window_can_be_closed_with_a_key(root, key):
    window = show_shortcuts(root)
    window.focus_force()
    window.update()
    window.event_generate(key)
    assert not window.winfo_exists()


def test_opening_it_twice_shows_the_same_window_again(root):
    window = show_shortcuts(root)
    assert show_shortcuts(root) is window
    window.destroy()
    assert show_shortcuts(root) is not window


def test_beatfinder_can_be_used_beside_it(root):
    show_shortcuts(root)
    root.update()
    assert not root.grab_current()


def checkboxes(window):
    return [child for child in window.winfo_children() if child.winfo_class() == "TCheckbutton"]


def test_without_updates_there_is_no_checkbox(root):
    assert not checkboxes(show_shortcuts(root))


def test_the_checkbox_for_updates(root):
    allowed, calls = tk.BooleanVar(root, True), []
    box, = checkboxes(show_shortcuts(root, allowed, lambda: calls.append(allowed.get())))
    assert box["text"] == "Look for updates once a day"
    assert box.instate(["selected"])
    box.invoke()
    box.invoke()
    assert calls == [False, True]
