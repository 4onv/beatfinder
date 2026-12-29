import tkinter as tk
from tkinter import ttk

from core.theme import BACKGROUND, darken_title_bar, load_theme


def ask_tag(parent: tk.Misc) -> str | None:
    theme = load_theme(parent)
    line = theme.line
    answers: list[str] = []
    window = tk.Toplevel(parent, background=BACKGROUND, padx=line, pady=line)
    window.withdraw()  # otherwise the title bar flashes white
    window.title("New tag")
    window.iconphoto(False, theme.window_icon)
    window.resizable(False, False)
    window.transient(parent.winfo_toplevel())

    def accept(_=None) -> None:
        answers.append(entry.get())
        window.destroy()

    entry = ttk.Entry(window, width=28, font=theme.body)
    entry.grid(row=0, column=0, sticky="ns")
    ttk.Button(window, text="Add", command=accept).grid(row=0, column=1, sticky="ns", padx=(line // 2, 0))
    window.bind("<Return>", accept)
    window.bind("<Escape>", lambda _: window.destroy())

    window.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() - window.winfo_reqwidth()) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - window.winfo_reqheight()) // 3
    window.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    darken_title_bar(window)
    window.deiconify()
    window.grab_set()
    entry.focus_set()
    window.wait_window()
    return answers[0] if answers else None
