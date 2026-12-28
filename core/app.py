import ctypes
import queue
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import font, messagebox, ttk

from core.config import Config, ConfigError, load_config
from core.explorer import show_in_explorer
from core.parser import KEYS
from core.preview import Preview, PreviewError
from core.scanner import Beat, ScanResult, scan
from core.search import Query, parse_bpm_input, search

TITLE = "Beatfinder"
SEARCH_DELAY_MS = 50
QUEUE_POLL_MS = 10
PREVIEW_POLL_MS = 300
START_VOLUME = 0.7
PRELOAD_DELAY_MS = 100

HINT_EMPTY = "Gib einen Namen, BPM oder Key ein."
HINT_BPM = "BPM bitte als 140 oder 130-150 eingeben."


class App:
    def __init__(self, window: tk.Tk | tk.Toplevel, root: Path, config_path: Path, preview: Preview) -> None:
        self.window = window
        self.root = root
        self.config_path = config_path
        self.preview = preview
        self.beats: list[Beat] = []
        self.rows: dict[str, Beat] = {}
        self.playing: Beat | None = None
        self.scanning = False
        self.search_job: str | None = None
        self.scan_results: queue.Queue[ScanResult | OSError] = queue.Queue()

        self.name = tk.StringVar(window)
        self.bpm = tk.StringVar(window)
        self.key = tk.StringVar(window)
        self.volume = tk.DoubleVar(window, START_VOLUME)
        self.status = tk.StringVar(window, HINT_EMPTY)
        self.scan_status = tk.StringVar(window)

        self._build()
        self.preview.set_volume(START_VOLUME)
        for variable in (self.name, self.bpm, self.key):
            variable.trace_add("write", self._schedule_search)
        window.protocol("WM_DELETE_WINDOW", self.close)
        self.name_entry.focus_set()
        window.after_idle(self.rescan)
        window.after(PREVIEW_POLL_MS, self._release_finished_preview)
        self.scanning = True

    def _build(self) -> None:
        window = self.window
        window.title(TITLE)
        line = font.nametofont("TkDefaultFont", root=window).metrics("linespace")
        window.geometry(f"{line * 56}x{line * 34}")
        window.minsize(line * 42, line * 18)
        ttk.Style(window).configure("Treeview", rowheight=round(line * 1.5))

        content = ttk.Frame(window, padding=12)
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(1, weight=1)

        fields = ttk.Frame(content)
        fields.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        fields.columnconfigure(1, weight=1)
        ttk.Label(fields, text="Name").grid(row=0, column=0, padx=(0, 6))
        self.name_entry = ttk.Entry(fields, textvariable=self.name)
        self.name_entry.grid(row=0, column=1, sticky="ew")
        ttk.Label(fields, text="BPM").grid(row=0, column=2, padx=(14, 6))
        ttk.Entry(fields, textvariable=self.bpm, width=10).grid(row=0, column=3)
        ttk.Label(fields, text="Key").grid(row=0, column=4, padx=(14, 6))
        ttk.Combobox(fields, textvariable=self.key, values=["", *KEYS], width=7, state="readonly").grid(row=0, column=5)
        ttk.Button(fields, text="Leeren", command=self.clear).grid(row=0, column=6, padx=(14, 6))
        self.rescan_button = ttk.Button(fields, text="Neu scannen", command=self.rescan)
        self.rescan_button.grid(row=0, column=7)

        table = ttk.Frame(content)
        table.grid(row=1, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, columns=("name", "bpm", "key", "folder"), show="headings", selectmode="browse")
        for column, title, width, stretch in (
            ("name", "Name", 22, True), ("bpm", "BPM", 4, False), ("key", "Key", 5, False), ("folder", "Ordner", 22, True),
        ):
            self.tree.heading(column, text=title, anchor="w")
            self.tree.column(column, width=line * width, minwidth=line * 3, stretch=stretch, anchor="w")
        scrollbar = ttk.Scrollbar(table, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<FocusIn>", lambda _: window.after_idle(self._select_first))
        self.tree.bind("<space>", self._on_space)
        self.tree.bind("<Return>", lambda _: self.open_folder())
        self.tree.bind("<Double-1>", self._on_double_click)

        controls = ttk.Frame(content)
        controls.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        controls.columnconfigure(4, weight=1)
        ttk.Button(controls, text="▶ Anhören", command=self.play).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(controls, text="■ Stopp", command=self.stop).grid(row=0, column=1)
        ttk.Label(controls, text="Lautstärke").grid(row=0, column=2, padx=(18, 6))
        ttk.Scale(
            controls, variable=self.volume, command=lambda value: self.preview.set_volume(float(value)),
        ).grid(row=0, column=3)
        ttk.Button(controls, text="Im Explorer zeigen", command=self.open_folder).grid(row=0, column=5)

        footer = ttk.Frame(content)
        footer.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        footer.columnconfigure(0, weight=1)
        ttk.Label(footer, textvariable=self.status).grid(row=0, column=0, sticky="w")
        ttk.Label(footer, textvariable=self.scan_status).grid(row=0, column=1, sticky="e")

    def rescan(self) -> None:
        self.scanning = True
        self.rescan_button.state(["disabled"])
        self.scan_status.set("Suche Beats …")
        try:
            config = load_config(self.config_path)
        except ConfigError as error:
            self._finish_scan(f"{len(self.beats)} Beats geladen · config.json fehlerhaft")
            self._show_error(str(error))
            return
        threading.Thread(target=self._scan, args=(config,), daemon=True).start()
        self.window.after(QUEUE_POLL_MS, self._collect_scan)

    def _scan(self, config: Config) -> None:
        try:
            self.scan_results.put(scan(self.root, config))
        except OSError as error:
            self.scan_results.put(error)

    def _collect_scan(self) -> None:
        try:
            result = self.scan_results.get_nowait()
        except queue.Empty:
            self.window.after(QUEUE_POLL_MS, self._collect_scan)
            return
        if isinstance(result, OSError):
            self._finish_scan(f"{len(self.beats)} Beats geladen · Scan fehlgeschlagen")
            self._show_error(f"Die Ordner konnten nicht durchsucht werden:\n{result.strerror}")
            return
        self.beats = result.beats
        status = f"{len(self.beats)} Beats geladen"
        if result.missing_folders:
            status += f" · Nicht gefunden: {', '.join(result.missing_folders)}"
        self._finish_scan(status)

    def _finish_scan(self, status: str) -> None:
        self.scanning = False
        self.scan_status.set(status)
        self.rescan_button.state(["!disabled"])
        self.update_results()

    def _schedule_search(self, *_) -> None:
        if self.search_job:
            self.window.after_cancel(self.search_job)
        self.search_job = self.window.after(SEARCH_DELAY_MS, self.update_results)

    def update_results(self) -> None:
        if self.search_job:
            self.window.after_cancel(self.search_job)
            self.search_job = None
        try:
            query = Query(self.name.get(), parse_bpm_input(self.bpm.get()), self.key.get() or None)
        except ValueError:
            self._show_beats([], HINT_BPM)
            return
        if query.is_empty:
            self._show_beats([], HINT_EMPTY)
            return
        found = search(self.beats, query)
        if found:
            self._show_beats(found, f"{len(found)} Treffer")
        else:
            self._show_beats([], "" if self.scanning else "Kein Beat gefunden.")

    def _show_beats(self, beats: list[Beat], status: str) -> None:
        selected = self.selected_beat()
        self.tree.delete(*self.tree.get_children())
        self.rows = {}
        for beat in beats:
            row = self.tree.insert("", "end", values=(beat.name, beat.bpm or "", beat.key or "", beat.folder))
            self.rows[row] = beat
            if selected and beat.path == selected.path:
                self._select(row)
        self.status.set(status)

    def _select(self, row: str) -> None:
        self.tree.selection_set(row)
        self.tree.focus(row)
        self.tree.see(row)

    def _select_first(self) -> None:
        if not self.tree.selection() and self.tree.get_children():
            self._select(self.tree.get_children()[0])

    def selected_beat(self) -> Beat | None:
        selection = self.tree.selection()
        return self.rows.get(selection[0]) if selection else None

    def clear(self) -> None:
        for variable in (self.name, self.bpm, self.key):
            variable.set("")
        self.name_entry.focus_set()

    def play(self) -> None:
        beat = self.selected_beat()
        if not beat:
            return
        try:
            self.preview.play(beat.path)
            self.playing = beat
        except PreviewError as error:
            self.playing = None
            self._show_error(str(error))

    def stop(self) -> None:
        self.preview.stop()
        self.playing = None

    def open_folder(self) -> None:
        beat = self.selected_beat()
        if not beat:
            return
        self.stop()
        if beat.path.exists():
            show_in_explorer(beat.path)
        else:
            self._show_error(f"Die Datei ist nicht mehr da:\n{beat.path}")

    def close(self) -> None:
        self.preview.close()
        self.window.destroy()

    def _on_select(self, _) -> None:
        beat = self.selected_beat()
        if beat and self.playing and self.preview.is_playing and beat.path != self.playing.path:
            self.play()

    def _on_space(self, _) -> str:
        if self.preview.is_playing:
            self.stop()
        else:
            self.play()
        return "break"

    def _on_double_click(self, event: tk.Event) -> None:
        if self.tree.identify_row(event.y):
            self.open_folder()

    def _release_finished_preview(self) -> None:
        if self.playing and not self.preview.is_playing:
            self.stop()
        self.window.after(PREVIEW_POLL_MS, self._release_finished_preview)

    def _show_error(self, text: str) -> None:
        messagebox.showerror(TITLE, text, parent=self.window)


def run(root: Path, config_path: Path) -> None:
    if sys.platform == "win32":
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    window = tk.Tk()
    preview = Preview()
    App(window, root, config_path, preview)
    window.after(PRELOAD_DELAY_MS, preview.preload)
    window.mainloop()
