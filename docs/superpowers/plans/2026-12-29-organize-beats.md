# Organize Beats – Implementation Plan

> **For Claude Code:** Work through the tasks in order and tick off the steps (`- [ ]`). REQUIRED SUB-SKILL: `superpowers:executing-plans` (or `superpowers:subagent-driven-development`).

**Goal:** Browse the beats without searching first, see one row per beat instead of one per version, and mark beats with a star and tags.

**Features:** group versions · favourites and tags · random beat · sort by column · no BPM/key filter · newest first

**Architecture:** The scan stays as it is and only adds a date to every beat. New logic without a window goes into `core/groups.py` (versions, sorting) and `core/marks.py` (stars, tags, `marks.json`). `core/app.py` shows it.

**Tech stack:** as before (Python 3.11+, tkinter/ttk, `pygame-ce`, `pytest`). No new dependency.

**Checked beforehand:** All tests below passed together with the existing ones in a throwaway prototype on Linux with Tk 8.6. Not checked there: Windows, the real stick, the right-click menu on screen.

---

## 1. How it should work

```
 NAME [                                   ]  BPM [      ]  KEY [    ▾]  [Clear]
 [★ Favourites] [No BPM/key] [All tags ▾]                         [Random beat]
┌──────────────────────────────────────────────────────────────────────────────┐
│     NAME                        BPM  KEY    TAGS      FOLDER        DATE ▼   │
│   ★ Gameboy 160bpm bmin_4   +2  160  bmin   sad       Beats/FL 25…  2026-12-28│
│   ★ Gameboy 160bpm bmin_3   └   160  bmin   sad       Beats/FL 25…  2026-12-25│
│   ★ Gameboy 160bpm bmin     └   160  bmin   sad       Beats/FL 25…  2026-12-22│
│ ▶ ☆ was geht 140bpm gmin        140  gmin   for Juli  Beats/FL 25…  2026-12-19│
└──────────────────────────────────────────────────────────────────────────────┘
 7 beats · 9 files
```

**Newest first**
- Empty fields show **all** beats instead of a hint. The newest beat is at the top.
- "Newest" is the date the file was last changed. It survives copying to the stick, the creation date does not.

**Sort by column**
- A click on NAME, BPM, KEY, FOLDER or DATE sorts, a second click reverses. `▲`/`▼` shows the current order.
- The first click sorts upwards, only DATE starts with the newest.
- Beats without a value are always at the end. Equal values are sorted by name. Keys follow the order of the key list.
- The order stays while searching and is back to newest first after a restart.

**Group versions**
- Files belong together if title, BPM and key are the same. The title is everything before the first BPM or key, without `_2`, `v3` or `(2)` at the end. Extras such as `Premix` after the key count as a version.
- The newest version leads the group. `+2` means two more versions. A click on `+2` or the right arrow key opens the group, another click or the left arrow key closes it.
- A plain number is part of the title: `Track 1 …` and `Track 2 …` stay two beats.
- Beats with neither BPM nor key are never grouped, the name alone is too little to go by.
- Search and filters come first, then grouping. A group therefore only contains versions that match.

**Favourites and tags**
- A star or tag belongs to the whole beat, so it also applies to the next version you export.
- Star: click on `☆`, or `F` in the list. Tags: right-click, or `T` in the list. The menu lists all known tags and `New tag…`.
- Clicking a star changes neither the selection nor the music.
- If a filter is on and you remove a star or tag, the row stays until the next search. A wrong click is easy to undo that way.
- `Sad` and `sad` are the same tag, the first spelling wins. A tag nobody uses any more disappears.
- Everything is stored in `marks.json` next to `config.json`. Beat files are never changed.
- **Limit:** the entry hangs on title, BPM and key. If you rename one of these, the star and tags are gone. Moving or converting a file is fine.

**No BPM/key filter:** shows beats where BPM **or** key is missing.

**Random beat:** the button or `R` in the list plays a random row from the current results, never the selected one again as long as there is another.

**Clear** also resets the three filters, but not the sorting.

**Not included:** renaming files, guessing BPM/key from audio, tags for single versions, remembering the sorting.

## 2. Approaches

| Decision | Chosen | Not chosen |
|---|---|---|
| Where stars and tags live | **`marks.json` next to `config.json`**: beats stay untouched, readable, easy to back up | In the audio files: would break "only reads". Database: too much for a few hundred entries |
| How a beat is recognized | **Title + BPM + key**: survives new versions, other folders, another drive letter | File path: lost after every move |
| When versions are grouped | **For every search, from the scanned list**: no extra state | During the scan: filters would have to look inside groups |
| Empty search | **All beats**: one rule for everything. 8,000 rows took about 50 ms | Only the newest 50: sorting and random would need special cases |

## Global constraints

- Beatfinder **only reads** in the beat folders. It writes only `config.json` and `marks.json`, both next to the program.
- Interface, code and identifiers in English, no unnecessary comments, dark theme everywhere.
- `F`, `T`, `R` and Space only work in the list, never in the text fields.
- `core/groups.py`, `core/marks.py` and `core/search.py` do not import tkinter.
- Run tests on Windows with `.venv\Scripts\python -m pytest`.

## Review focus

1. **Enter and double-click:** Tk opens and closes groups with them on its own. They must only open Explorer. → Task 2
2. **Star clicked while music plays:** the beat must keep playing. → Task 5
3. **`marks.json` has a mistake:** message, beats still load, and the file is never overwritten. → Tasks 4 and 5
4. **Stick pulled out while saving:** the old `marks.json` stays intact. → Task 4
5. **`New tag…` with a tag the beat already has:** must not remove it. → Task 6

## Corrections after checking on Windows (2026-12-29, Tk 9.0.5)

These take precedence over the tasks below.

1. **Headings (Task 2):** the double-click handler returns `"break"` only on beat rows. Otherwise a quick second click on a heading does not reverse the order.
2. **Indentation (Task 2):** `indent=0` for `Treeview`, otherwise `▶` can be cut off in version rows.
3. **Closing a group (Task 2):** if one of its versions is selected, the top row gets selected. A running preview follows, as with the left arrow key.
4. **Caps Lock (Tasks 3, 5, 6):** bind `R`, `F` and `T` in upper and lower case.
5. **README (Task 7):** `main.py` and `Beatfinder.exe` each use the `marks.json` beside them.

## Files

| File | |
|---|---|
| `core/groups.py`, `core/marks.py`, `core/dialogs.py` | new |
| `core/scanner.py`, `core/parser.py`, `core/search.py`, `core/theme.py`, `core/app.py` | change |
| `tests/test_groups.py`, `tests/test_marks.py`, `tests/test_dialogs.py` | new |
| `tests/test_app.py`, `tests/test_scanner.py`, `tests/test_search.py` | change |
| `README.md`, `.gitignore` | change |

Before starting: `git switch -c feature/organize-beats`, then run the tests once. All must be green.

---

## Task 1: Dates, versions and sorting (without the window)

**Files:** `core/scanner.py`, `core/parser.py`, `core/groups.py`, `tests/test_groups.py`, `tests/test_scanner.py`

**Provides:**
- `Beat.modified: float = 0.0` (new last field)
- `parser.beat_title(stem: str) -> str`
- `@dataclass(frozen=True) Group(main: Beat, others: tuple[Beat, ...])`
- `group_key(beat: Beat) -> str`, `group_beats(beats: list[Beat]) -> list[Group]`
- `sort_groups(groups: list[Group], column: str, descending: bool) -> list[Group]`, `column` is `name`, `bpm`, `key`, `folder` or `date`

- [x] **Write the tests** in `tests/test_groups.py`

```python
def make(stem, modified=0.0, folder="Beats"):
    return Beat(Path(folder, f"{stem}.mp3"), stem, folder, *parse_beat(stem, Path(folder).name), modified)

def shown(groups):
    return [(group.main.name, [beat.name for beat in group.others]) for group in groups]

@pytest.mark.parametrize("stem, title", [
    ("Gameboy 160bpm bmin_4", "gameboy"),
    ("Gameboy_2", "gameboy"),
    ("Gameboy v3 160bpm bmin", "gameboy"),
    ("Gameboy (2) 160bpm bmin", "gameboy"),
    ("BEAT_83bpm_fmin_808", "beat"),
    ("orchestral try fmin 123bpm", "orchestraltry"),
    ("Track 2 140bpm gmin", "track2"),
    ("raf x galactico 80", "rafxgalactico80"),
    ("140bpm gmin", "140bpmgmin"),
    ("140bpm gmin_2", "140bpmgmin"),
])
def test_beat_title(stem, title):
    assert beat_title(stem) == title

def test_newest_version_leads_the_group():
    beats = [make("x 90bpm emin", 1), make("x 90bpm emin_3", 3), make("x 90bpm emin Premix", 2)]
    assert shown(group_beats(beats)) == [("x 90bpm emin_3", ["x 90bpm emin Premix", "x 90bpm emin"])]

def test_versions_are_found_across_folders_and_by_folder_name():
    beats = [make("x 90bpm emin", 2), make("x_2", 1, "Collabs/x 90bpm emin")]
    assert shown(group_beats(beats)) == [("x 90bpm emin", ["x_2"])]

@pytest.mark.parametrize("first, second", [
    ("x 90bpm emin", "x 95bpm emin"),
    ("x 90bpm emin", "x 90bpm gmin"),
    ("Track 1 140bpm gmin", "Track 2 140bpm gmin"),
    ("Euro Million", "Euro Million_2"),
])
def test_different_beats_stay_apart(first, second):
    assert group_key(make(first)) != group_key(make(second))

BEATS = [make("b 140bpm cmaj", 1), make("A 90bpm bmin", 3), make("c", 2), make("d 90bpm cmin", 4)]

@pytest.mark.parametrize("column, descending, expected", [
    ("name", False, "Abcd"), ("name", True, "dcbA"),
    ("bpm", False, "Adbc"), ("bpm", True, "bAdc"),
    ("key", False, "dAbc"), ("key", True, "bAdc"),
    ("date", True, "dAcb"), ("date", False, "bcAd"),
])
def test_sort_groups(column, descending, expected):
    groups = sort_groups(group_beats(BEATS), column, descending)
    assert "".join(group.main.name[0] for group in groups) == expected
```

  In `tests/test_scanner.py`, `test_beat_fields` sets the file time with `os.utime(path, (1000, 1000))` and expects `modified=1000.0`.
- [x] **Run them** → fail
- [x] **Implement `beat_title`:** cut before the first BPM or key, `rstrip(" _-")`, remove the pattern below, `normalize`. If nothing is left before the details, use the whole name. Share the cutting with the existing `_title`.

```python
VERSION = re.compile(r"(?:_\d{1,2}|[\s_]+v\d{1,2}|\s*\(\d{1,2}\))+$", re.IGNORECASE)
```

- [x] **Implement `group_key`:** `"<title>|<bpm>|<key>"` with an empty text for a missing value, or `beat.name.casefold()` if both are missing. `|` cannot occur in Windows file names, so the two never clash.
- [x] **Implement `group_beats` and `sort_groups`:** within a group newest first, then by name. When sorting, put groups without a value aside and append them at the end.
- [x] **Implement the date in `scan`:** `path.stat().st_mtime`, `0.0` on `OSError`. Read it **after** `remove_duplicates`, so only the files that are shown are asked.
- [x] **Run all tests** → green
- [x] **Commit:** `add beat dates, version groups and sorting`

## Task 2: Show groups, sorting and newest first

**Files:** `core/app.py`, `core/search.py`, `tests/test_app.py`, `tests/test_search.py`

**Uses:** everything from Task 1
**Provides:** `App.order: tuple[str, bool]` (start `("date", True)`), `App.sort_by(column: str)`, `App._on_click(event)`, tree columns `versions` and `date`

- [x] **Adapt the old tests**
  - `test_search.py`: `test_empty_query_finds_nothing` becomes `test_empty_query_finds_everything`.
  - `test_app.py`: in `stick` and all old tests, `was geht 140bpm gmin_2` becomes `was los 140bpm gmin`. Otherwise both would share a row now. Create the beats with `add_beat`, in the order `Gameboy`, `was geht`, `was los`, each one day older.
  - `test_clear_empties_all_fields` expects 3 rows. `test_hint_is_only_shown_without_results` loses its first line. `test_first_start_…` expects `3 beats` instead of the old hint.
- [x] **Write the new tests.** `test_starts_with_every_beat_newest_first` replaces `test_starts_empty_with_hint_and_count`.

```python
NOON = 1798455600  # 2026-12-28, midday in Europe

def add_beat(stick, name, days_old, folder=None):
    file = stick / "Beats" / (folder or name) / f"{name}.mp3"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.touch()
    os.utime(file, (NOON - days_old * 86400,) * 2)

def rescan(app):
    app.rescan()
    wait(app, lambda: not app.scanning)

def click(app, row, column):
    app.window.update()
    x, y, width, height = app.tree.bbox(row, column)
    app.tree.event_generate("<ButtonPress-1>", x=x + width // 2, y=y + height // 2)
    app.tree.event_generate("<ButtonRelease-1>", x=x + width // 2, y=y + height // 2)
    app.window.update()

def click_heading(app, column):
    app.tree.tk.call(*app.tree.tk.splitlist(app.tree.heading(column, "command")))
    app.window.update()

def names_below(app, row):
    return [app.tree.set(child, "name") for child in app.tree.get_children(row)]

def headings(app):
    return [app.tree.heading(column, "text") for column in ("name", "bpm", "key", "folder", "date")]

@pytest.fixture
def versions(app, stick):
    add_beat(stick, "Gameboy 160bpm bmin_2", 5, "Gameboy 160bpm bmin")
    add_beat(stick, "Gameboy 160bpm bmin_3", -1, "Gameboy 160bpm bmin")
    rescan(app)
    return app.tree.get_children()[0]
```

```python
def test_starts_with_every_beat_newest_first(app):
    assert rows(app) == ["Gameboy 160bpm bmin", "was geht 140bpm gmin", "was los 140bpm gmin"]
    assert app.tree.set(app.tree.get_children()[0], "date") == "2026-12-28"
    assert app.status.get() == "3 beats"
    assert app.scan_status.get() == "3 beats loaded"

def test_versions_share_one_row_led_by_the_newest(app, versions):
    assert rows(app) == ["Gameboy 160bpm bmin_3", "was geht 140bpm gmin", "was los 140bpm gmin"]
    assert names_below(app, versions) == ["Gameboy 160bpm bmin", "Gameboy 160bpm bmin_2"]
    assert app.tree.set(versions, "versions") == "+2"
    assert app.status.get() == "3 beats · 5 files"
    find(app, "gameboy")
    assert app.status.get() == "1 match · 3 files"

def test_click_on_the_version_count_opens_and_closes_the_group(app, versions):
    click(app, versions, "versions")
    assert app.tree.item(versions, "open")
    click(app, versions, "versions")
    assert not app.tree.item(versions, "open")
    assert app.selected_beat() is None

def test_explorer_does_not_open_the_group(app, versions, opened):
    press(app, "<Home>")
    press(app, "<Return>")
    click(app, versions, "name")
    click(app, versions, "name")
    assert opened == ["Gameboy 160bpm bmin_3"] * 2
    assert not app.tree.item(versions, "open")

def test_arrow_keys_reach_the_versions(app, versions):
    press(app, "<Home>")
    press(app, "<Right>")
    press(app, "<Down>")
    press(app, "<space>")
    assert app.preview.played == ["Gameboy 160bpm bmin"]

def test_open_group_stays_open_after_sorting(app, versions):
    press(app, "<Home>")
    press(app, "<Right>")
    click_heading(app, "name")
    row = app.tree.get_children()[0]
    assert app.tree.set(row, "name") == "Gameboy 160bpm bmin_3" and app.tree.item(row, "open")

def test_click_on_a_heading_sorts_and_a_second_click_reverses(app):
    assert headings(app) == ["NAME", "BPM", "KEY", "FOLDER", "DATE ▼"]
    click_heading(app, "bpm")
    assert rows(app)[-1] == "Gameboy 160bpm bmin"
    assert headings(app)[1] == "BPM ▲"
    click_heading(app, "bpm")
    assert rows(app)[0] == "Gameboy 160bpm bmin"
    find(app, "was")
    assert headings(app) == ["NAME", "BPM ▼", "KEY", "FOLDER", "DATE"]
```

- [x] **Run them** → fail
- [x] **`search`:** remove the early return for an empty `Query`. `HINT_EMPTY` is no longer needed.
- [x] **Columns:** keep `name` first in `columns` (the tests read it there) and set the visible order with `displaycolumns`: `name, versions, bpm, key, folder, date`. Date as `%Y-%m-%d`. Make the window wider: `line * 68` by `line * 42`.
- [x] **Rows:** `group.main` is the parent row, `group.others` are its children with `└` in `versions` and the muted tag `version`. Create `version` after `playing` and before `hover`. Remember open groups by `group_key` before rebuilding the list.
- [x] **Clicks:** `<Button-1>` on `versions` toggles `item(row, open=…)` and returns `"break"`, so the selection stays. `<Double-1>` calls the same handler first, because Tk reports two quick clicks as a double-click.
- [x] **Enter and double-click** open Explorer and return `"break"`.
- [x] **Status:** `3 beats` without a search, `2 matches` with one, plus ` · 5 files` if versions are hidden behind them.
- [x] **Run all tests** → green
- [x] **Commit:** `show all beats newest first with grouped versions and sortable columns`

## Task 3: No BPM/key filter and random beat

**Files:** `core/search.py`, `core/theme.py`, `core/app.py`, `tests/test_app.py`

**Provides:** `Query.incomplete: bool = False`, style `Toggle.TCheckbutton`, a filter row below the search fields, `App.incomplete: tk.BooleanVar`, `App.play_random()`, `App.random_button`

- [x] **Write the tests**

```python
def test_filter_for_missing_details(app, stick):
    add_beat(stick, "Euro Million", 0)
    add_beat(stick, "helldiver 175bpm unknown key", 1)
    rescan(app)
    app.incomplete.set(True)
    settle(app)
    assert rows(app) == ["Euro Million", "helldiver 175bpm unknown key"]

def test_random_beat_comes_from_the_results_and_is_never_the_same_twice(app):
    find(app, "was")
    for _ in range(6):
        app.random_button.invoke()
        app.window.update()
    played = app.preview.played
    assert len(played) == 6 and "Gameboy 160bpm bmin" not in played
    assert all(first != second for first, second in zip(played, played[1:]))

def test_random_beat_with_one_or_no_result(app):
    find(app, "nothing like this")
    app.random_button.invoke()
    assert app.preview.played == []
    find(app, "gameboy")
    app.random_button.invoke()
    app.random_button.invoke()
    assert app.preview.played == ["Gameboy 160bpm bmin"] * 2
```

- [x] **Run them** → fail
- [x] **`Toggle.TCheckbutton`:** built like `_buttons`, without the checkbox symbol. `selected` uses `SELECTED` with an `ACCENT` border and comes first in the state list.
- [x] **Filter row:** `No BPM/key` on the left, `Random beat` on the right. The filter triggers `_schedule_search`, `clear()` switches it off. `Query.is_empty` takes it into account.
- [x] **`play_random`:** `random.choice` over the top rows without the selected one, then `_select` and `play`. Also on `<r>` in the list.
- [x] **Run all tests** → green
- [x] **Commit:** `add filter for missing details and random beat`

## Task 4: Store stars and tags (without the window)

**Files:** `core/marks.py`, `tests/test_marks.py`, `.gitignore`

**Uses:** `group_key`
**Provides:**
- `@dataclass(frozen=True) Mark(favourite: bool = False, tags: tuple[str, ...] = ())`
- `class MarksError(Exception)`
- `class Marks(path: Path)` with `load() -> None`, `get(beat) -> Mark`, `tags() -> list[str]`, `toggle_favourite(beat) -> None`, `toggle_tag(beat, tag: str) -> None`. Every toggle saves immediately. `load` and the toggles raise `MarksError` with a readable message.

```json
{
  "gameboy|160|bmin": { "favourite": true, "tags": ["for Juli", "sad"] }
}
```

- [x] **Write the tests** in `tests/test_marks.py` (`make` comes from `tests.test_groups`)

```python
BEAT = make("x 90bpm emin")

@pytest.fixture
def marks(tmp_path):
    return Marks(tmp_path / "marks.json")

def reload(marks):
    fresh = Marks(marks.path)
    fresh.load()
    return fresh

def test_missing_file_means_no_marks_and_creates_nothing(marks):
    marks.load()
    assert marks.get(BEAT) == Mark(False, ())
    assert not marks.path.exists()

def test_marks_survive_a_restart_and_belong_to_every_version(marks):
    marks.toggle_favourite(BEAT)
    marks.toggle_tag(BEAT, "für Juli")
    assert reload(marks).get(make("x 90bpm emin_2", folder="Other")) == Mark(True, ("für Juli",))
    assert "für Juli" in marks.path.read_text(encoding="utf-8")

def test_removing_everything_removes_the_entry(marks):
    for _ in range(2):
        marks.toggle_favourite(BEAT)
        marks.toggle_tag(BEAT, "sad")
    assert json.loads(marks.path.read_text(encoding="utf-8")) == {}
    assert marks.tags() == []

def test_tags_keep_their_first_spelling(marks):
    marks.toggle_tag(BEAT, "Sad")
    marks.toggle_tag(make("y 90bpm emin"), "  sad ")
    marks.toggle_tag(BEAT, "   ")
    assert marks.tags() == ["Sad"]

@pytest.mark.parametrize("content", ["{", "[]", '{"x|90|emin": 5}', '{"x|90|emin": {"tags": 5}}'])
def test_broken_file_is_never_overwritten(marks, content):
    marks.path.write_text(content, encoding="utf-8")
    with pytest.raises(MarksError):
        marks.load()
    with pytest.raises(MarksError):
        marks.toggle_favourite(BEAT)
    assert marks.path.read_text(encoding="utf-8") == content

def test_failed_save_changes_nothing(marks, monkeypatch):
    marks.toggle_favourite(BEAT)
    monkeypatch.setattr("core.marks.os.replace", lambda *_: (_ for _ in ()).throw(PermissionError("locked")))
    with pytest.raises(MarksError):
        marks.toggle_tag(BEAT, "sad")
    assert marks.get(BEAT) == Mark(True, ())
    assert reload(marks).get(BEAT) == Mark(True, ())
```

- [x] **Run them** → fail
- [x] **Implement.** Read as `utf-8-sig` like `config.json`. Write to `marks.json.tmp` first, then `os.replace`. Only take over the new state after saving worked. After a failed `load`, every toggle raises the same error until a later `load` works.
- [x] **Messages:** `marks.json has a mistake in line 3, column 5.` for broken JSON, `marks.json is not in the expected format.` for wrong contents, `marks.json cannot be saved in this folder:` plus the folder for write errors.
- [x] **`.gitignore`:** add `marks.json` and `marks.json.tmp` next to `config.json`.
- [x] **Run all tests** → green
- [x] **Commit:** `store favourites and tags`

## Task 5: Stars in the window

**Files:** `core/search.py`, `core/app.py`, `tests/test_app.py`, `tests/test_search.py`

**Uses:** `Marks`, `MarksError`, `_on_click` from Task 2, `Toggle.TCheckbutton` from Task 3
**Provides:** `search(beats, query, marks: Marks)`, `Query.favourites: bool = False`, `App.marks`, `App.favourites: tk.BooleanVar`, `App.toggle_favourite(beat: Beat | None = None)`, `App._mark(change: Callable[[], None])`

- [x] **Write the tests.** `found` in `test_search.py` passes `Marks(Path("none"))`.

```python
def stars(app):
    return [app.tree.set(row, "star") for row in app.tree.get_children()]

def test_click_on_a_star_keeps_the_selection_and_the_music(app):
    press(app, "<Home>")
    press(app, "<space>")
    click(app, app.tree.get_children()[1], "star")
    assert stars(app) == ["☆", "★", "☆"]
    assert app.selected_beat().name == "Gameboy 160bpm bmin"
    assert app.preview.played == ["Gameboy 160bpm bmin"]
    click(app, app.tree.get_children()[1], "star")
    assert stars(app) == ["☆", "☆", "☆"]

def test_f_marks_all_versions_and_the_filter_finds_them(app, versions):
    press(app, "<Home>")
    press(app, "<f>")
    app.favourites.set(True)
    settle(app)
    assert app.status.get() == "1 match · 3 files"
    press(app, "<f>")
    assert stars(app) == ["☆"]
    settle(app)
    find(app, "gam")
    assert rows(app) == []

def test_f_in_the_name_field_is_only_a_letter(app):
    press(app, "<Home>")
    app.name_entry.focus_force()
    app.window.update()
    app.name_entry.event_generate("<f>")
    settle(app)
    assert app.name.get() == "f"
    assert app.marks.tags() == [] and not app.marks.path.exists()

def test_broken_marks_are_reported_and_beats_still_load(app, stick, errors):
    (stick / "marks.json").write_text("{", encoding="utf-8")
    rescan(app)
    assert len(errors) == 1 and "marks.json" in errors[0]
    assert len(rows(app)) == 3
    press(app, "<Home>")
    press(app, "<f>")
    assert len(errors) == 2 and stars(app) == ["☆", "☆", "☆"]
```

- [x] **Run them** → fail
- [x] **Load:** `marks.json` is next to `config_path`. `rescan` loads it **before** `config.json`, so a mistake in one does not affect the other.
- [x] **Column `star`** (`★`/`☆`), visible to the left of `name`. `_on_click` toggles it and returns `"break"`. `<f>` in the list marks the selected beat.
- [x] **`_mark`** runs the change, shows a `MarksError` as a message, and otherwise updates star and tags directly in all visible rows. Do not rebuild the list, it would jump to the top.
- [x] **`★ Favourites`** as the first button in the filter row, `clear()` switches it off.
- [x] **Run all tests** → green
- [x] **Commit:** `add favourites`

## Task 6: Tags in the window

**Files:** `core/dialogs.py`, `core/search.py`, `core/app.py`, `tests/test_dialogs.py`, `tests/test_app.py`

**Uses:** `Marks.toggle_tag`, `Marks.tags`, `App._mark`
**Provides:** `ask_tag(parent: tk.Misc) -> str | None`, `Query.tag: str = ""`, `App.tag: tk.StringVar` (start `ALL_TAGS = "All tags"`), `App.tag_menu(beat: Beat) -> tk.Menu`

- [x] **Write the tests**

```python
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
```

```python
def test_new_tag_is_offered_for_other_beats_and_can_be_filtered(app, monkeypatch):
    first, second = (app.rows[row] for row in app.tree.get_children()[:2])
    monkeypatch.setattr(app_module, "ask_tag", lambda _: "for Juli")
    app.tag_menu(first).invoke("end")
    app.tag_menu(second).invoke(0)
    assert [app.tree.set(row, "tags") for row in app.tree.get_children()] == ["for Juli", "for Juli", ""]
    assert app.tag_menu(second).entrycget(0, "label") == "✓ for Juli"
    app.tag.set("for Juli")
    settle(app)
    assert rows(app) == [first.name, second.name]
    app.clear()
    settle(app)
    assert len(rows(app)) == 3

@pytest.mark.parametrize("answer", [None, "  ", "SAD"])
def test_new_tag_never_removes_one(app, monkeypatch, answer):
    beat = app.rows[app.tree.get_children()[0]]
    app.marks.toggle_tag(beat, "sad")
    monkeypatch.setattr(app_module, "ask_tag", lambda _: answer)
    app.tag_menu(beat).invoke("end")
    assert app.marks.get(beat).tags == ("sad",)

def test_removing_the_last_use_of_a_tag_resets_its_filter(app):
    beat = app.rows[app.tree.get_children()[0]]
    app.marks.toggle_tag(beat, "sad")
    app.tag.set("sad")
    settle(app)
    app.tag_menu(beat).invoke(0)
    settle(app)
    assert app.tag.get() == "All tags" and len(rows(app)) == 3
```

- [x] **Run them** → fail
- [x] **`ask_tag`:** small dark window with a text field and `Add`. Enter accepts, Escape cancels. Use `load_theme` and `darken_title_bar`, not `simpledialog`, which is white.
- [x] **`tag_menu`:** one entry per known tag, with `✓` if the beat has it, then `New tag…`. Colours from `core/theme.py`. Open it with `tk_popup`, on right-click at the mouse and on `<t>` at the selected row.
- [x] **Column `tags`** after `key`, separated by commas. **Filter** `All tags ▾` after `No BPM/key`. Update its list after every change and go back to `All tags` if the chosen tag no longer exists. `clear()` resets it.
- [x] **Run all tests** → green
- [x] **Commit:** `add tags`

## Task 7: README, check by hand and build

**Files:** `README.md`

- [x] **README:** "Fill in at least one field" is no longer true. Describe sorting, versions, stars and tags, the filters and `Random beat`. Add `F`, `T`, `R` and the left/right arrow keys to the key table. Mention `marks.json`: keep it when you move Beatfinder, and rename beats **before** you mark them.
- [x] **Check with the real stick:** `.venv\Scripts\python main.py --root F:\` (adjust the drive)
  - The list is there right after the scan, the newest beat is at the top.
  - `gameboy` shows one row. Its `+` number matches the versions in the folder.
  - Look through about 20 groups: does anything share a row that should not? If so, add the names to `test_different_beats_stay_apart` first and then change the rule.
  - Set a star and a tag, restart, both are still there.
  - Right-click menu and `New tag…` are dark and open in the right place.
  - Arrow keys through an open group while a beat plays.
- [x] **All tests** → green
- [x] **Commit:** `document browsing, favourites and tags`
- [x] **Build** with `build_windows.bat`. **Ask before copying to the stick.** Only replace `Beatfinder.exe`, keep `config.json` and `marks.json`.

---

## Done when

- Beatfinder starts with all beats, newest first, one row per beat.
- Sorting, both filters, tags and `Random beat` work together with the search.
- Stars and tags survive a restart, a moved file and a new version.
- All tests are green and nothing in the beat folders was changed.
