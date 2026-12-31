import ctypes
import sys
import tkinter as tk
from collections.abc import Callable
from math import hypot
from tkinter import font, ttk

BACKGROUND = "#0f0e14"
PANEL = "#191722"
STRIPE = "#211e2d"
FIELD = "#221f2e"
FIELD_HOVER = "#2d293c"
BORDER = "#4d4666"
HOVER = "#2f2a40"
SELECTED = "#3b2d68"
TEXT = "#ece9f5"
MUTED = "#b4aec6"
DISABLED = "#7f7894"
ACCENT = "#8b5cf6"
ACCENT_LIGHT = "#b79cff"

NAME = "beatfinder"
ICON_FONT = "Segoe MDL2 Assets"

Shape = Callable[[float, float], float]


def _box(center: float, half: float, radius: float, half_height: float | None = None) -> Shape:
    half_height = half if half_height is None else half_height

    def distance(x: float, y: float) -> float:
        across, down = abs(x - center) - half + radius, abs(y - center) - half_height + radius
        return hypot(max(across, 0), max(down, 0)) + min(max(across, down), 0) - radius
    return distance


def _triangle(left: float, tip: float, middle: float, half: float) -> Shape:
    length = hypot(half, tip - left)
    return lambda x, y: max(left - x, ((x - tip) * half + abs(y - middle) * (tip - left)) / length)


def _blend(below: str, above: str, amount: float) -> str:
    pairs = ((int(below[i:i + 2], 16), int(above[i:i + 2], 16)) for i in (1, 3, 5))
    return "#" + "".join(f"{round(a + (b - a) * amount):02x}" for a, b in pairs)


class Theme:
    """Colours, fonts and shapes. Shapes are drawn here, because ttk itself has no rounded corners."""

    def __init__(self, root: tk.Misc) -> None:
        self.root = root
        self.line = font.nametofont("TkDefaultFont", root=root).metrics("linespace")
        self.cell_margin = round(self.line * 0.25)  # left and right of the text in the list
        self.images: list[tk.PhotoImage] = []
        self.style = ttk.Style(root)
        self.style.theme_create(NAME, parent="default")
        self.style.theme_use(NAME)

        self.body = self._font("Segoe UI", 11)
        self.small = self._font("Segoe UI", 10)
        self.caption = self._font("Segoe UI Semibold", 9)
        self.strong = self._font("Segoe UI Semibold", 12)
        self.title = self._font("Segoe UI Semibold", 14)
        self.icons = self._font(ICON_FONT, 12)
        self.big_icon = self._font(ICON_FONT, 30)

        self._labels()
        self._fields()
        self._buttons("Player.TButton", PANEL)
        for name, background in (
            ("TButton", BACKGROUND), ("Toggle.TCheckbutton", BACKGROUND), ("PlayerToggle.TCheckbutton", PANEL),
        ):
            self._buttons(name, background, ("selected", self._rounded(background, SELECTED, ACCENT)))
        self._play_button()
        self._table()
        self._scrollbar()
        self._sliders()
        self.style.configure(
            "Horizontal.TProgressbar", background=ACCENT, troughcolor=FIELD, borderwidth=0, troughborderwidth=0,
            troughrelief="flat", pbarrelief="flat", thickness=round(self.line * 0.5))
        size = round(self.line * 2)
        self.window_icon = self._draw(
            size, BACKGROUND,
            (_box(size / 2, size / 2, size / 4), ACCENT),
            (_triangle(size * 0.36, size * 0.74, size / 2, size * 0.22), "#ffffff"),
        )

    def _font(self, family: str, size: int) -> font.Font:
        return font.Font(root=self.root, family=family, size=size)

    def _draw(self, size: int, background: str, *shapes: tuple[Shape, str]) -> tk.PhotoImage:
        rows = []
        for y in range(size):
            row = []
            for x in range(size):
                color = background
                for distance, fill in shapes:
                    coverage = 0.5 - distance(x + 0.5, y + 0.5)
                    if coverage >= 1:
                        color = fill
                    elif coverage > 0:
                        color = _blend(color, fill, coverage)
                row.append(color)
            rows.append("{" + " ".join(row) + "}")
        image = tk.PhotoImage(master=self.root, width=size, height=size)
        image.put(" ".join(rows))
        self.images.append(image)
        return image

    def _rounded(self, background: str, fill: str, border: str) -> tk.PhotoImage:
        radius = self.line * 0.4
        size = round(self.line * 1.6)
        edge = max(1, self.line // 15)
        middle = size / 2
        return self._draw(
            size, background, (_box(middle, middle, radius), border), (_box(middle, middle - edge, radius - edge), fill),
        )

    def _labels(self) -> None:
        self.style.configure(".", background=BACKGROUND, foreground=TEXT, font=self.body, borderwidth=0)
        self.style.configure("Title.TLabel", font=self.title)
        self.style.configure("Caption.TLabel", font=self.caption, foreground=MUTED)
        self.style.configure("Muted.TLabel", font=self.small, foreground=MUTED)
        self.style.configure(
            "Tooltip.TLabel", background=FIELD, font=self.small, padding=(round(self.line * 0.5), round(self.line * 0.3)))
        self.style.configure("MutedBody.TLabel", foreground=MUTED)
        self.style.configure("Hint.TFrame", background=PANEL)
        self.style.configure("Hint.TLabel", background=PANEL, foreground=MUTED, font=self.strong)
        self.style.configure("HintIcon.TLabel", background=PANEL, foreground=ACCENT, font=self.big_icon)
        self.style.configure("Player.TFrame", background=PANEL)
        self.style.configure("PlayerTitle.TLabel", background=PANEL, font=self.strong)
        self.style.configure("PlayerDetails.TLabel", background=PANEL, foreground=MUTED, font=self.small)
        self.style.configure("PlayerIcon.TLabel", background=PANEL, foreground=MUTED, font=self.icons)

    def _fields(self) -> None:
        self.style.element_create(
            "Beat.field", "image", self._rounded(BACKGROUND, FIELD, BORDER),
            ("focus", self._rounded(BACKGROUND, FIELD, ACCENT)),
            ("active", self._rounded(BACKGROUND, FIELD_HOVER, BORDER)),
            border=round(self.line * 0.6), padding=0, sticky="nsew",
        )
        size = round(self.line * 0.7)
        # x and y are swapped, so the triangle points down.
        down = _triangle(size * 0.25, size * 0.75, size / 2, size * 0.42)

        def arrow(background: str) -> tk.PhotoImage:
            return self._draw(size, background, (lambda x, y: down(y, x), MUTED))

        self.style.element_create("Beat.arrow", "image", arrow(FIELD), ("focus", arrow(FIELD)), ("active", arrow(FIELD_HOVER)))
        padding = (round(self.line * 0.7), round(self.line * 0.5))
        for name in ("TEntry", "TCombobox"):
            self.style.configure(
                name, padding=padding, foreground=TEXT, insertcolor=TEXT, insertwidth=max(1, self.line // 12),
                selectbackground=ACCENT, selectforeground="#ffffff",
            )
        self.style.layout("TEntry", [("Beat.field", {"sticky": "nsew", "children": [
            ("Entry.padding", {"sticky": "nsew", "children": [("Entry.textarea", {"sticky": "nsew"})]}),
        ]})])
        self.style.layout("TCombobox", [("Beat.field", {"sticky": "nsew", "children": [
            ("Combobox.padding", {"sticky": "nsew", "children": [
                ("Beat.arrow", {"side": "right", "sticky": ""}),
                ("Combobox.textarea", {"sticky": "nsew"}),
            ]}),
        ]})])
        # A readonly combobox marks its text as selected, which only looks like a mistake here.
        self.style.map(
            "TCombobox", selectbackground=[("readonly", "")], selectforeground=[("readonly", TEXT)],
        )
        for option, value in (
            ("background", FIELD), ("foreground", TEXT), ("selectBackground", ACCENT), ("selectForeground", "#ffffff"),
            ("borderWidth", 0), ("highlightThickness", 0), ("font", self.body),
        ):
            self.root.option_add(f"*TCombobox*Listbox.{option}", value)

    def _buttons(self, name: str, background: str, *states: tuple[str, tk.PhotoImage]) -> None:
        element = f"{name}.shape"
        self.style.element_create(
            element, "image", self._rounded(background, FIELD, BORDER), *states,
            ("disabled", self._rounded(background, background, FIELD)),
            ("pressed", self._rounded(background, SELECTED, ACCENT)),
            ("focus", self._rounded(background, FIELD, ACCENT)),
            ("active", self._rounded(background, FIELD_HOVER, BORDER)),
            border=round(self.line * 0.6), padding=0, sticky="nsew",
        )
        self.style.layout(name, [(element, {"sticky": "nsew", "children": [
            ("Button.padding", {"sticky": "nsew", "children": [("Button.label", {"sticky": ""})]}),
        ]})])
        self.style.configure(name, padding=(round(self.line * 0.9), round(self.line * 0.4)), background=background)
        self.style.map(name, foreground=[("disabled", DISABLED)], background=[])

    def _play_button(self) -> None:
        size = round(self.line * 2.8)
        middle = size / 2
        circle = _box(middle, middle - 1, middle - 1)
        ring = _box(middle, middle - 1 - self.line / 8, middle - 1 - self.line / 8)
        triangle = _triangle(size * 0.39, size * 0.69, middle, size * 0.18)
        square = _box(middle, size * 0.14, size * 0.03)

        def button(symbol: Shape, fill: str, symbol_color: str = "#ffffff", edge: str | None = None) -> tk.PhotoImage:
            return self._draw(size, PANEL, (circle, edge or fill), (ring, fill), (symbol, symbol_color))

        # "selected" means playing.
        self.style.element_create(
            "Play.shape", "image", button(triangle, ACCENT),
            ("disabled", button(triangle, FIELD, DISABLED)),
            ("selected", "active", button(square, ACCENT_LIGHT)),
            ("selected", "focus", button(square, ACCENT, edge=TEXT)),
            ("selected", button(square, ACCENT)),
            ("active", button(triangle, ACCENT_LIGHT)),
            ("focus", button(triangle, ACCENT, edge=TEXT)),
        )
        self.style.layout("Play.TButton", [("Play.shape", {"sticky": ""})])
        self.style.configure("Play.TButton", background=PANEL)
        self.style.map("Play.TButton", background=[])

    def _table(self) -> None:
        self.style.configure(
            "Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=round(self.line * 2.1),
            indent=0,
        )
        self.style.configure("Treeview.Cell", padding=(self.cell_margin, 0))
        self.style.map("Treeview", background=[("selected", SELECTED)], foreground=[])
        self.style.layout("Treeview", [("Treeview.treearea", {"sticky": "nsew"})])
        self.style.layout("Treeview.Item", [("Treeitem.text", {"sticky": ""})])
        self.style.configure(
            "Treeview.Heading", background=PANEL, foreground=MUTED, font=self.caption, relief="flat",
            padding=(self.cell_margin, round(self.line * 0.5)),
        )
        self.style.map("Treeview.Heading", background=[])

    def _scrollbar(self) -> None:
        size = round(self.line * 0.7)
        middle = size / 2
        half = size * 0.3

        def thumb(color: str) -> tk.PhotoImage:
            return self._draw(size, PANEL, (_box(middle, half, half), color))

        self.style.element_create(
            "Beat.thumb", "image", thumb(BORDER), ("disabled", thumb(PANEL)), ("pressed", thumb(ACCENT)),
            ("active", thumb(DISABLED)), border=(0, size // 2 - 1), padding=0, sticky="nsew",
        )
        self.style.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
            ("Beat.thumb", {"sticky": "nsew"}),
        ]})])
        self.style.configure("Vertical.TScrollbar", troughcolor=PANEL, troughborderwidth=0, troughrelief="flat")

    def _sliders(self) -> None:
        size = round(self.line * 0.9)
        middle = size / 2
        thin = self.line * 0.12

        def knob(color: str) -> tk.PhotoImage:
            return self._draw(size, PANEL, (_box(middle, middle - 1, middle - 1), color))

        def bar(color: str) -> tk.PhotoImage:
            return self._draw(size, PANEL, (_box(middle, middle, thin, thin), color))

        self.style.element_create(
            "Beat.trough", "image", bar(BORDER),
            border=(size // 2 - 1, 0), padding=0, sticky="ew",
        )
        self.style.element_create(
            "Beat.slider", "image", knob(ACCENT),
            ("pressed", knob(ACCENT_LIGHT)), ("active", knob(ACCENT_LIGHT)), ("focus", knob(TEXT)),
        )
        self.style.layout("Horizontal.TScale", [("Beat.trough", {"sticky": "ew", "children": [
            ("Beat.slider", {"side": "left", "sticky": ""}),
        ]})])
        self.style.configure("Horizontal.TScale", background=PANEL)


def load_theme(window: tk.Misc) -> Theme:
    root = window.nametowidget(".")
    if not hasattr(root, "beatfinder_theme"):
        root.beatfinder_theme = Theme(root)
    return root.beatfinder_theme


def darken_title_bar(window: tk.Tk | tk.Toplevel) -> None:
    if sys.platform != "win32":
        return
    dark_mode, caption_color = 20, 35  # Older Windows versions ignore what they do not know.
    red, green, blue = (int(BACKGROUND[i:i + 2], 16) for i in (1, 3, 5))
    handle = ctypes.c_void_p(int(window.wm_frame(), 16))
    for attribute, value in ((dark_mode, 1), (caption_color, blue << 16 | green << 8 | red)):
        number = ctypes.c_int(value)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(handle, attribute, ctypes.byref(number), ctypes.sizeof(number))
