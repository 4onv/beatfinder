import tkinter as tk

import pytest

from core.dialogs import ask_tag


@pytest.mark.parametrize("key, expected", [("<Return>", "sad"), ("<Escape>", None)])
def test_ask_tag(key, expected):
    root = tk.Tk()

    def answer():
        window = next(child for child in root.winfo_children() if isinstance(child, tk.Toplevel))
        entry = next(child for child in window.winfo_children() if child.winfo_class() == "TEntry")
        entry.focus_force()
        entry.insert(0, "sad")
        window.update()
        entry.event_generate(key)

    root.after(100, answer)
    result = ask_tag(root)
    root.destroy()
    assert result == expected
