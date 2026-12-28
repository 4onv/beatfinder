import json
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
        self.length = 200
        self.position = 0

    @property
    def duration(self):
        return self.length if self.current else 0

    def seek(self, seconds):
        self.position = seconds

    @property
    def is_playing(self):
        return self.current is not None

    def play(self, path):
        if self.error:
            raise self.error
        self.current = path
        self.position = 0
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


def settle(app):
    wait(app, lambda: app.search_job is None)
    app.window.update()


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
    assert app.status.get() == "Enter a name, BPM or key."
    assert app.scan_status.get() == "3 beats loaded"


def test_typing_filters_the_list(app):
    find(app, "was")
    assert rows(app) == ["was geht 140bpm gmin", "was geht 140bpm gmin_2"]
    assert app.status.get() == "2 matches"
    find(app, "was", key="bmin")
    assert rows(app) == []
    assert app.status.get() == "No beat found."


def test_invalid_bpm_shows_hint(app, errors):
    find(app, bpm="130-")
    assert app.status.get() == "Enter the BPM as 140 or 130-150."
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
    app.preview.error = PreviewError("No audio device found.")
    press(app, "<space>")
    assert errors == ["No audio device found."]
    assert app.window.winfo_exists()


def test_rescan_reads_config_again(app, stick):
    (stick / "config.json").write_text('{"search_folders": ["Beats", "Collabs"], "exclude_folders": ["Gameboy*"]}', encoding="utf-8")
    app.rescan()
    wait(app, lambda: not app.scanning)
    assert app.scan_status.get() == "2 beats loaded · Not found: Collabs"


def test_broken_config_on_rescan_keeps_beats_and_window(app, stick, errors):
    (stick / "config.json").write_text("{", encoding="utf-8")
    app.rescan()
    wait(app, lambda: not app.scanning)
    assert "line 1" in errors[0]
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


def marked(app):
    return [app.tree.item(row, "values")[0] for row in app.tree.get_children() if app.tree.tag_has("playing", row)]


def test_playing_beat_is_marked_until_it_stops(app):
    find(app, "was")
    press(app, "<Home>")
    press(app, "<space>")
    assert marked(app) == ["was geht 140bpm gmin"]
    press(app, "<Down>")
    assert marked(app) == ["was geht 140bpm gmin_2"]
    press(app, "<space>")
    assert marked(app) == []


def test_mark_disappears_when_the_beat_ends(app):
    find(app, "gameboy")
    press(app, "<space>")
    app.preview.current = None
    wait(app, lambda: marked(app) == [])
    assert app.playing is None


def test_mark_survives_a_new_search(app):
    find(app, "was")
    app.tree.selection_set(app.tree.get_children()[1])
    app.play()
    find(app, "gameboy")
    assert marked(app) == []
    find(app, "was")
    assert marked(app) == ["was geht 140bpm gmin_2"]


def test_play_button_toggles_the_preview(app):
    assert app.play_button.instate(["disabled"])
    find(app, "gameboy")
    press(app, "<Home>")
    app.play_button.invoke()
    assert app.preview.is_playing is True
    app.play_button.invoke()
    assert app.preview.is_playing is False


def test_playing_beat_can_be_stopped_when_it_is_filtered_out(app):
    find(app, "gameboy")
    press(app, "<space>")
    find(app, "was")
    assert app.player_title.get() == "Gameboy 160bpm bmin"
    app.play_button.invoke()
    assert app.preview.is_playing is False
    assert app.player_title.get() == "No beat selected"


def test_player_shows_the_selected_beat(app):
    find(app, "gameboy")
    press(app, "<Home>")
    assert app.player_title.get() == "Gameboy 160bpm bmin"
    assert app.player_details.get() == "160 BPM · bmin"


def test_hint_is_only_shown_without_results(app):
    assert app.hint.winfo_manager() == "place"
    find(app, "was")
    assert app.hint.winfo_manager() == ""
    find(app, "nothing like this")
    assert app.hint.winfo_manager() == "place"


def mouse(app, event, fraction):
    app.window.update()
    app.progress_bar.event_generate(event, x=round(app.progress_bar.winfo_width() * fraction), y=2)
    app.window.update()


def times(app):
    return app.elapsed.get(), app.total.get()


def test_progress_follows_the_preview(app):
    find(app, "gameboy")
    assert times(app) == ("–:––", "–:––")
    press(app, "<space>")
    app.preview.position = 65
    wait(app, lambda: times(app) == ("1:05", "3:20"))
    assert app.progress.get() == pytest.approx(65 / 200)
    press(app, "<space>")
    assert times(app) == ("–:––", "–:––")
    assert app.progress.get() == 0


def test_click_on_the_progress_bar_jumps(app):
    find(app, "gameboy")
    press(app, "<space>")
    mouse(app, "<ButtonPress-1>", 0.5)
    mouse(app, "<ButtonRelease-1>", 0.5)
    assert app.preview.position == pytest.approx(100, abs=1)
    assert app.preview.is_playing is True


def test_dragging_jumps_only_on_release(app):
    find(app, "gameboy")
    press(app, "<space>")
    mouse(app, "<ButtonPress-1>", 0.1)
    mouse(app, "<B1-Motion>", 0.75)
    wait(app, lambda: app.elapsed.get() in ("2:29", "2:30"))
    assert app.preview.position == 0
    mouse(app, "<B1-Motion>", 1.5)
    mouse(app, "<ButtonRelease-1>", 1.5)
    assert app.preview.position == 200


def test_progress_bar_does_nothing_without_a_playing_beat(app):
    find(app, "gameboy")
    mouse(app, "<ButtonPress-1>", 0.5)
    mouse(app, "<ButtonRelease-1>", 0.5)
    assert app.preview.position == 0
    assert app.progress.get() == 0


def test_switching_beats_while_dragging_cancels_the_jump(app):
    find(app, "was")
    press(app, "<Home>")
    press(app, "<space>")
    mouse(app, "<ButtonPress-1>", 0.5)
    press(app, "<Down>")
    mouse(app, "<ButtonRelease-1>", 0.5)
    assert app.preview.position == 0


def test_unknown_length_is_not_seekable(app):
    find(app, "gameboy")
    app.preview.length = 0
    press(app, "<space>")
    mouse(app, "<ButtonPress-1>", 0.5)
    mouse(app, "<ButtonRelease-1>", 0.5)
    assert app.preview.position == 0
    assert app.progress.get() == 0


@pytest.fixture
def start(tk_root, tmp_path, errors, opened):
    """Starts the app like a double-click does, without --root."""
    apps = []

    def start(config=None):
        program = tmp_path / "program"
        program.mkdir(exist_ok=True)
        if config is not None:
            (program / "config.json").write_text(json.dumps(config), encoding="utf-8")
        app = App(tk.Toplevel(tk_root), None, program / "config.json", SilentPreview())
        apps.append(app)
        wait(app, lambda: not app.scanning)
        return app

    yield start
    for app in apps:
        if app.window.winfo_exists():
            app.close()


def pick(monkeypatch, folder):
    monkeypatch.setattr(app_module.filedialog, "askdirectory", lambda **_: str(folder).replace("\\", "/") if folder else "")


def test_first_start_asks_for_the_folder_and_remembers_it(start, stick, monkeypatch):
    app = start()
    assert app.status.get() == app_module.ASK_FOLDER
    assert app.choose_button.winfo_manager() == "pack"
    pick(monkeypatch, stick / "Beats")
    app.choose_button.invoke()
    wait(app, lambda: not app.scanning)
    assert app.scan_status.get() == "3 beats loaded"
    assert app.status.get() == "Enter a name, BPM or key."
    assert app.choose_button.winfo_manager() == ""
    app.close()
    assert start().scan_status.get() == "3 beats loaded"


def test_cancelling_the_folder_dialog_changes_nothing(start, monkeypatch):
    app = start()
    before = app.config_path.read_text(encoding="utf-8")
    pick(monkeypatch, None)
    app.choose_button.invoke()
    assert app.scanning is False
    assert app.status.get() == app_module.ASK_FOLDER
    assert app.config_path.read_text(encoding="utf-8") == before


def test_unplugged_stick_is_explained_and_found_by_rescan(start, tmp_path):
    stick = tmp_path / "stick"
    app = start({"beats_folder": stick.as_posix()})
    assert stick.as_posix() in app.status.get() and "Plug in" in app.status.get()
    assert app.choose_button.winfo_manager() == "pack"
    stick.mkdir()
    (stick / "x 90bpm.mp3").touch()
    app.rescan()
    wait(app, lambda: not app.scanning)
    assert app.scan_status.get() == "1 beat loaded"
    assert app.choose_button.winfo_manager() == ""


def test_folder_without_beats_offers_to_choose_another_one(start, tmp_path):
    (tmp_path / "empty").mkdir()
    app = start({"beats_folder": (tmp_path / "empty").as_posix()})
    assert "No beats found in" in app.status.get()
    assert app.choose_button.winfo_manager() == "pack"


def test_choosing_a_folder_with_a_broken_config_shows_the_error(app, stick, errors, monkeypatch):
    (stick / "config.json").write_text("{", encoding="utf-8")
    pick(monkeypatch, stick)
    app.choose_folder()
    assert "line 1" in errors[0]
    assert app.scan_status.get() == "3 beats loaded"
