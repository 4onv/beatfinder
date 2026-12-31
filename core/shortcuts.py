import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from core.dialogs import new_window, show_centered
from core.theme import load_theme
from core.version import VERSION

CLASS = "Shortcuts"  # how an open window is found again
SHORTCUTS = (
    ("Space", "Play / stop"),
    ("Up / down", "Change the beat"),
    ("Right / left", "Open / close the versions"),
    ("F", "Set or remove the star"),
    ("T, right-click", "Choose tags"),
    ("R", "Play a random beat"),
    ("Enter, double-click", "Show in Explorer"),
    ("Ctrl+A", "Select all rows"),
    ("Ctrl+C", "Copy the selected files"),
    ("Drag a beat", "Copy it into another program"),
    ("Click the waveform", "Jump there"),
    ("Right-drag on the waveform", "Repeat this part"),
    ("F1", "Show this list"),
)


def show_shortcuts(
        parent: tk.Misc, updates_allowed: tk.BooleanVar | None = None, on_switch: Callable[[], None] | None = None,
) -> tk.Toplevel:
    """Without waiting for it to be closed, so that Beatfinder can be used beside it."""
    for window in parent.winfo_children():
        if window.winfo_class() == CLASS:
            window.lift()
            window.focus_set()
            return window
    line = load_theme(parent).line
    window = new_window(parent, "Shortcuts", CLASS)
    for row, (keys, effect) in enumerate(SHORTCUTS):
        gap = line // 3 if row else 0
        ttk.Label(window, text=keys).grid(row=row, column=0, sticky="w", pady=(gap, 0))
        ttk.Label(window, text=effect, style="MutedBody.TLabel").grid(
            row=row, column=1, sticky="w", padx=(line * 2, 0), pady=(gap, 0))
    ttk.Label(window, text=f"Beatfinder {VERSION}", style="Muted.TLabel").grid(
        row=len(SHORTCUTS), column=0, sticky="w", pady=(line, 0))
    if updates_allowed:
        ttk.Checkbutton(
            window, text="Look for updates once a day", variable=updates_allowed, command=on_switch,
            style="Toggle.TCheckbutton",
        ).grid(row=len(SHORTCUTS), column=1, sticky="e", padx=(line * 2, 0), pady=(line, 0))
    for key in ("<Escape>", "<F1>"):
        window.bind(key, lambda _: window.destroy())
    show_centered(window, parent)
    window.focus_set()
    return window
