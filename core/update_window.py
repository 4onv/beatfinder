import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from core.dialogs import new_window, show_centered
from core.theme import load_theme

QUESTION = "Look for updates once a day?"
EXPLANATION = (
    "Beatfinder then asks GitHub for the newest version when you start it. "
    "GitHub sees your IP address, as with any website. Nothing about you or your beats is sent."
)
WIDTH = 24  # lines of text


def ask_for_updates(parent: tk.Misc) -> bool:
    """Closing the window counts as No."""
    line = load_theme(parent).line
    answers: list[bool] = []
    window = new_window(parent, "Updates")

    def answer(allowed: bool) -> None:
        answers.append(allowed)
        window.destroy()

    ttk.Label(window, text=QUESTION).grid(row=0, column=0, columnspan=2, sticky="w")
    ttk.Label(window, text=EXPLANATION, style="MutedBody.TLabel", wraplength=line * WIDTH).grid(
        row=1, column=0, columnspan=2, sticky="w", pady=(line // 2, line))
    window.columnconfigure(0, weight=1)
    yes = ttk.Button(window, text="Yes", command=lambda: answer(True))
    yes.grid(row=2, column=0, sticky="e")
    ttk.Button(window, text="No", command=lambda: answer(False)).grid(row=2, column=1, padx=(line // 2, 0))
    window.bind("<Escape>", lambda _: window.destroy())

    show_centered(window, parent)
    window.grab_set()
    window.focus_set()
    window.wait_window()
    return bool(answers and answers[0])


class UpdateWindow:
    """Blocks the main window, so that nothing starts to play or to be saved shortly before the restart."""

    def __init__(self, parent: tk.Misc, current: str, new: str, on_close: Callable[[], None]) -> None:
        line = load_theme(parent).line
        self.on_close = on_close
        window = self.window = new_window(parent, "Updating…")
        window.columnconfigure(0, weight=1, minsize=line * WIDTH)
        self.status = tk.StringVar(window, "Downloading…")
        ttk.Label(window, text=f"Beatfinder {current} → {new}").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(window, textvariable=self.status, style="MutedBody.TLabel", wraplength=line * WIDTH).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(line // 2, 0))
        self.bar = ttk.Progressbar(window, maximum=100)
        self.bar.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(line // 2, 0))
        self.note = ttk.Label(window, text="Your stars, tags and settings stay.", style="Muted.TLabel")
        self.note.grid(row=3, column=0, sticky="w", pady=(line, 0))
        self.link = ttk.Button(window, text="Open download page")
        self.button = ttk.Button(window, text="Not now", command=self.close)
        self.button.grid(row=3, column=1, sticky="e", padx=(line // 2, 0), pady=(line, 0))
        window.protocol("WM_DELETE_WINDOW", self.close)
        window.bind("<Escape>", lambda _: self.close())
        show_centered(window, parent)
        window.grab_set()
        window.focus_set()

    def show_progress(self, received: int, size: int) -> None:
        percent = received * 100 // size
        self.bar["value"] = percent
        self.status.set("Checking the file…" if received >= size else f"Downloading… {percent} %")

    def show_restart(self) -> None:
        self.status.set("Restarting…")
        self.window.update_idletasks()

    def show_failure(self, text: str, open_page: Callable[[], None] | None = None) -> None:
        self.status.set(text)
        self.bar.grid_remove()
        self.note.grid_remove()
        self.button.configure(text="Close")
        if open_page:
            self.link.configure(command=open_page)
            self.link.grid(row=3, column=0, sticky="e", pady=self.button.grid_info()["pady"])

    def close(self) -> None:
        self.window.destroy()
        self.on_close()
