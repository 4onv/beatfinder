import tkinter as tk
from tkinter import ttk

from core.theme import BORDER, load_theme


class Tooltip:
    """A small window next to the mouse. It never takes the focus."""

    def __init__(self, window: tk.Misc) -> None:
        theme = load_theme(window)
        self.line = theme.line
        self.text = ""
        self.window = tk.Toplevel(window, background=BORDER, padx=1, pady=1)
        self.window.withdraw()
        self.window.overrideredirect(True)  # no title bar, and Windows does not give it the focus
        self.label = ttk.Label(self.window, style="Tooltip.TLabel", wraplength=self.line * 40)
        self.label.pack()

    def show(self, text: str, x: int, y: int) -> None:
        """Below this point, which is where the mouse is, or above it at the bottom of the screen."""
        self.text = text
        self.label.configure(text=text)
        self.window.update_idletasks()
        width, height = self.window.winfo_reqwidth(), self.window.winfo_reqheight()
        # The virtual root spans all screens, so the tooltip also works on a second one.
        left, top = self.window.winfo_vrootx(), self.window.winfo_vrooty()
        right, bottom = left + self.window.winfo_vrootwidth(), top + self.window.winfo_vrootheight()
        below, above = y + self.line * 5 // 4, y - self.line // 2 - height
        self.window.geometry(f"+{max(min(x, right - width), left)}+{below if below + height <= bottom else max(above, top)}")
        self.window.deiconify()

    def hide(self) -> None:
        if self.text:
            self.text = ""
            self.window.withdraw()
