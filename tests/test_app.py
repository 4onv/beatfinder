import time
import tkinter as tk

import pytest

from core import app as app_module
from core.app import App
from core.preview import PreviewError


class SilentPreview:
    def __init__(self):
        self.current = None
        self.played = []
        self.closed = False
        self.error = None

    @property
    def is_playing(self):
        return self.current is not None

    def play(self, path):
        if self.error:
            raise self.error
        self.current = path
        self.played.append(path.stem)

    def stop(self):
        self.current = None

    def set_volume(self, value):
        pass

    def close(self):
        self.stop()
        self.closed = True


@pytest.fixture(scope="module")
def tk_root():
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def errors(monkeypatch):
    shown = []
    monkeypatch.setattr(app_module.messagebox, "showerror", lambda title, text, **_: shown.append(text))
    return shown


@pytest.fixture
def opened(monkeypatch):
    paths = []
    monkeypatch.setattr(app_module, "show_in_explorer", lambda path: paths.append(path.stem))
    return paths


@pytest.fixture
def stick(tmp_path):
    for name in ["was geht 140bpm gmin", "was geht 140bpm gmin_2", "Gameboy 160bpm bmin"]:
        file = tmp_path / "Beats" / name / f"{name}.mp3"
        file.parent.mkdir(parents=True)
        file.touch()
    (tmp_path / "config.json").write_text('{"search_folders": ["Beats"]}', encoding="utf-8")
    return tmp_path


@pytest.fixture
def app(tk_root, stick, errors, opened):
    window = tk.Toplevel(tk_root)
    app = App(window, stick, stick / "config.json", SilentPreview())
    wait(app, lambda: not app.scanning)
    yield app
    if window.winfo_exists():
        app.close()


def wait(app, condition, seconds=3):
    end = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < end, "timed out"
        app.window.update()
        time.sleep(0.005)


def settle(app, seconds=0.35):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.window.update()
        time.sleep(0.005)


def rows(app):
    return [app.tree.item(row, "values")[0] for row in app.tree.get_children()]


def find(app, name="", bpm="", key=""):
    app.name.set(name)
    app.bpm.set(bpm)
    app.key.set(key)
    settle(app)


def press(app, key):
    app.tree.focus_force()
    app.window.update()
    app.tree.event_generate(key)
    app.window.update()


def test_starts_empty_with_hint_and_count(app):
    assert rows(app) == []
    assert app.status.get() == "Gib einen Namen, BPM oder Key ein."
    assert app.scan_status.get() == "3 Beats geladen"


def test_typing_filters_the_list(app):
    find(app, "was")
    assert rows(app) == ["was geht 140bpm gmin", "was geht 140bpm gmin_2"]
    assert app.status.get() == "2 Treffer"
    find(app, "was", key="bmin")
    assert rows(app) == []
    assert app.status.get() == "Kein Beat gefunden."


def test_invalid_bpm_shows_hint(app, errors):
    find(app, bpm="130-")
    assert app.status.get() == "BPM bitte als 140 oder 130-150 eingeben."
    assert errors == []


def test_clear_empties_all_fields(app):
    find(app, "was", "140", "gmin")
    app.clear()
    settle(app)
    assert (app.name.get(), app.bpm.get(), app.key.get(), rows(app)) == ("", "", "", [])


def test_space_toggles_and_arrows_switch_the_preview(app):
    find(app, "was")
    app.tree.selection_set(app.tree.get_children()[0])
    app.tree.focus(app.tree.get_children()[0])
    press(app, "<Down>")
    assert app.preview.played == []
    press(app, "<space>")
    press(app, "<Up>")
    assert app.preview.played == ["was geht 140bpm gmin_2", "was geht 140bpm gmin"]
    press(app, "<space>")
    assert app.preview.is_playing is False


def test_enter_opens_explorer_and_stops_preview(app, opened):
    find(app, "gameboy")
    press(app, "<space>")
    press(app, "<Return>")
    assert opened == ["Gameboy 160bpm bmin"]
    assert app.preview.is_playing is False


def test_narrowing_the_search_keeps_the_playing_beat_selected(app):
    find(app, "was")
    app.tree.selection_set(app.tree.get_children()[1])
    app.window.update()
    app.play()
    find(app, "was", "140")
    assert app.selected_beat().name == "was geht 140bpm gmin_2"
    assert app.preview.played == ["was geht 140bpm gmin_2"]


def test_preview_error_is_shown(app, errors):
    find(app, "gameboy")
    app.preview.error = PreviewError("Kein Audiogerät gefunden.")
    press(app, "<space>")
    assert errors == ["Kein Audiogerät gefunden."]
    assert app.window.winfo_exists()


def test_rescan_reads_config_again(app, stick):
    (stick / "config.json").write_text('{"search_folders": ["Beats", "Collabs"], "exclude_folders": ["Gameboy*"]}', encoding="utf-8")
    app.rescan()
    wait(app, lambda: not app.scanning)
    assert app.scan_status.get() == "2 Beats geladen · Nicht gefunden: Collabs"


def test_broken_config_on_rescan_keeps_beats_and_window(app, stick, errors):
    (stick / "config.json").write_text("{", encoding="utf-8")
    app.rescan()
    wait(app, lambda: not app.scanning)
    assert "Zeile 1" in errors[0]
    find(app, "gameboy")
    assert rows(app) == ["Gameboy 160bpm bmin"]


def test_vanished_file_is_reported_instead_of_opened(app, stick, errors, opened):
    find(app, "gameboy")
    (stick / "Beats/Gameboy 160bpm bmin/Gameboy 160bpm bmin.mp3").unlink()
    press(app, "<Return>")
    assert opened == [] and len(errors) == 1


def test_close_closes_the_preview(app):
    app.close()
    assert app.preview.closed is True
