# Readable UI – Implementation Plan

> **For Claude Code:** Work through the tasks in order and tick off the steps (`- [ ]`), with `superpowers:executing-plans`. Write the tests of a task first, then the code. Commit after each task.

**Goal:** find the right beat at a glance. Bigger text, less repeated text, and nothing important that is only explained in the README.

**Architecture:** the look stays (dark, violet accent, own ttk theme). `core/parser.py` gets two functions that shorten what the list shows. `core/theme.py` gets new sizes and colours. Two small new modules handle cut text and the shortcuts window. `core/app.py` connects them.

**Tech stack:** as before (Python 3.11+, tkinter/ttk with Tk 8.6, `pygame-ce`, `pytest`). No new dependency.

**Spec:** the two sections below.

## What makes it hard to read today

| Problem | Example | Task |
|---|---|---|
| BPM and key are in every row twice, the title up to three times | `drillish 145bpm f#min`, `145`, `f#min`, `Beats/FL 25.2 Beats/drillish 145bpm` | 1 |
| Small text: 10 pt in the list, 8 pt for column titles | | 2 |
| Weak contrast: greyed-out text 2.6:1, stripes 1.05:1, so they are practically invisible | `Open FL project` | 2 |
| The smallest window shows only 2 whole beats | | 2 |
| Long text is cut in the middle of a letter, and there is no way to see the rest | `Beats/FL 25.2 Beats/Gameboy 160b` | 3 |
| `No beat found.` does not say which filters are on | a forgotten `★ Favourites` | 4 |
| Shortcuts and mouse gestures are only in the README | `R`, `T`, right-drag on the waveform | 5 |

## Design

- **NAME** shows the title without BPM and key, because they have their own columns: `drillish`. Version and additions stay: `Gameboy_3`, `Lay Down Premix`. The player still shows the full file name.
- **FOLDER** leaves out the last folder if it is only the beat's own folder: `Beats/FL 25.2 Beats`.
- Cut text ends with `…`. Resting the mouse on it shows all of it.
- An empty result lists the active filters and offers `Clear search`.
- A `Shortcuts` button at the top right (also `F1`) opens a small window with all keys and gestures.

The sizes, colours and name rules in tasks 1 and 2 were tried in a prototype, on Linux with a font similar to Segoe UI. Before → after, whole rows visible: 9 → 10 in the default window, 2 → 6 in the smallest.

## Rules

- **Only the display changes.** Search, sorting, grouping, stars, tags, copying, dragging and ZIP keep using `beat.name`, `beat.folder` and `beat.path`. Never read a beat's name back out of the table, use `self.rows[row]`.
- **Do not change `normalize`, `beat_title` or what `parse_name` returns.** Stars and tags in `marks.json` depend on them.
- Beatfinder never changes a beat.
- Texts in the window are English. Column titles, field labels and existing button texts stay, the README refers to them.
- All sizes are multiples of `line`, so they also fit at 125 % and 150 % Windows scaling.
- Existing tests stay green. Only the ones named in task 1 may change.
- Run `test_app`, `test_dialogs` and `test_single` in one process, they hang otherwise.
- `test_autoplay_skips_the_versions_of_a_closed_group` can fail depending on the keyboard focus, see `docs/open-bugs.md`.

## Review focus

- A name that is nothing but BPM and key (`140bpm gmin.mp3`): shown in full, never empty. (Task 1)
- A decimal BPM (`92.5bpm`): stays in the name, because the column only shows `92`. (Task 1)
- Thousands of beats on the stick: typing in the search stays as fast as today. (Task 3)
- A small laptop screen with 125 % scaling: the smallest window still fits on it. (Task 2)
- The tooltip never gets in the way of clicking, dragging, double-clicking or typing. (Task 3)

---

### Task 1: Show each detail only once

**Files:** modify `core/parser.py`, `core/app.py`, `tests/test_parser.py`, `tests/test_app.py`, `README.md`

**Produces, in `core/parser.py`:**
- `shown_name(name: str) -> str`
- `shown_folder(folder: str, name: str) -> str`

**How `shown_name` works:**
- Find BPM and key with `_find_details(name, SPELLINGS)` and cut both out. The match of the key can include text around it, so cut only from `start("note")` to the end of `mode`, or for the short form (`f#m`) to one character after `note`.
- Keep the BPM if it has decimals.
- Take the version (`VERSION`) off the end first and put it back unchanged.
- Strip spaces and `_-,;|()[]` from the remaining parts, join them with one space.
- If nothing is left or nothing was found, return `name` unchanged.

`shown_folder` drops the last part of the path if its `beat_title` equals that of the name.

- [x] Tests for `shown_name`:

| Name | Shown |
|---|---|
| `Gameboy 160bpm bmin` | `Gameboy` |
| `Gameboy 160bpm bmin_3` | `Gameboy_3` |
| `Lay Down 143bpm f#min Premix` | `Lay Down Premix` |
| `night drive v3 140bpm f#min` | `night drive v3` |
| `night drive 140bpm f#min v3` | `night drive v3` |
| `night drive [140 BPM] [F# Minor] (2)` | `night drive (2)` |
| `bpm140 C-Dur Nacht` | `Nacht` |
| `!wip 140bpm f#m prod. x` | `!wip prod. x` |
| `helldiver 175bpm unknown key` | `helldiver unknown key` |
| `who i am 140bpm bmin` | `who i am` |
| `a major city 140bpm` | `a major city` |
| `x 92.5bpm gmin` | `x 92.5bpm` |
| `Euro Million` | `Euro Million` |
| `140bpm gmin` | `140bpm gmin` |
| `140bpm gmin_2` | `140bpm gmin_2` |

- [x] Tests for `shown_folder`:

| Folder | Name | Shown |
|---|---|---|
| `Beats/FL 25.2 Beats/was geht 140bpm gmin` | `was geht 140bpm gmin` | `Beats/FL 25.2 Beats` |
| `Beats/Gameboy 160bpm bmin` | `Gameboy 160bpm bmin_3` | `Beats` |
| `Beats/Euro Million` | `Euro Million` | `Beats` |
| `Collabs/Juli` | `drillish 145bpm f#min` | `Collabs/Juli` |
| `Gameboy 160bpm bmin` | `Gameboy 160bpm bmin` | empty |
| empty | `x` | empty |

- [x] See them fail, implement, see them pass
- [x] `App._insert` uses both functions for the `name` and `folder` columns
- [x] In `tests/test_app.py`, the helpers that read names from the table read `app.rows[row].name` instead: `rows`, `names_below`, `marked`, and one assertion in `test_open_group_stays_open_after_sorting`. No other test needs a change.
- [x] New test in `test_app.py`: the row of `Gameboy 160bpm bmin` shows `Gameboy`, `160`, `bmin` and the folder `Beats`. A search for `160bpm` still finds it, and the player shows `Gameboy 160bpm bmin`.
- [x] README, "Browsing": NAME leaves out BPM and key, FOLDER leaves out the beat's own folder, the player shows the full name
- [x] Run all tests, commit

### Task 2: Bigger text, clearer colours, more beats

**Files:** modify `core/theme.py`, `core/app.py`, `tests/test_app.py`; create `tests/test_theme.py`

**Sizes in `Theme.__init__` (pt):** `body` 10 → 11, `small` 9 → 10, `caption` 8 → 9, `strong` 11 → 12, `title` 17 → 14. The icon fonts stay.

**Colours:**

| Name | Old | New | Why |
|---|---|---|---|
| `MUTED` | `#9d97b0` | `#b4aec6` | older versions stay readable when selected |
| `DISABLED` | `#5d576e` | `#7f7894` | greyed out, but readable |
| `BORDER` | `#353047` | `#4d4666` | fields and buttons stand out |
| `STRIPE` | `#14121b` | `#211e2d` | stripes become visible |
| `HOVER` | `#242031` | `#2f2a40` | still differs from the new stripes |

**Layout in `core/app.py`:**
- Space above the title: `line` → `round(line * 0.6)`
- Waveform height: `line * 4` → `line * 3`
- Smallest window: `line * 51` × `line * 30` → `line * 56` × `min(line * 36, height)`, with the `height` calculated just above it
- Column widths: `tags` 9 → 11, `folder` 13 → 11

- [x] Tests in `tests/test_theme.py`, with a small helper for the WCAG contrast ratio:
  - `TEXT` and `MUTED` on `BACKGROUND`, `PANEL`, `STRIPE`, `FIELD`, `HOVER`, `SELECTED`: at least 4.5
  - `ACCENT_LIGHT` on `PANEL`, `STRIPE`, `HOVER`, `SELECTED`: at least 4.5
  - `DISABLED` on `BACKGROUND`, `PANEL`, `FIELD`: at least 3
- [x] Tests in `tests/test_app.py`:
  - with 12 beats, the smallest window shows at least 5 whole rows
  - with a screen height of `line * 40` (replace `winfo_screenheight`), `minsize` is not taller than the window
- [x] See them fail, implement, see them pass
- [x] `test_all_columns_fit_into_the_window` and the three `…_fits_into_the_smallest_window` / `…_fit_into_the_smallest_window` tests are still green. If one fails with the real Segoe UI, widen the smallest window only as far as needed.
- [x] Run all tests, commit

### Task 3: Cut text ends with `…` and can be read in full

**Files:** create `core/fit.py`, `core/tooltip.py`, `tests/test_fit.py`, `tests/test_tooltip.py`; modify `core/app.py`, `tests/test_app.py`, `README.md`

**Produces:**
- `core/fit.py`: `class Fitter`, with `__init__(self, measure: Callable[[str], int])` and `fit(self, text: str, width: int) -> str`
- `core/tooltip.py`: `class Tooltip`, with `__init__(self, window: tk.Misc)`, `show(self, text: str, x: int, y: int) -> None`, `hide(self) -> None` and `text: str` (empty while hidden)

**Fitter:** measure every character only once and add up the stored widths. Asking Tk for whole texts is far too slow: 5 s instead of 0.02 s for 5000 names in the prototype.

**In the table:**
- Fit `name`, `folder` and `tags` to the column width minus 8 px (Tk leaves 4 px on each side). `_mark` changes tags too, so it needs the same.
- Fit again after the window or a column changes its width. Collect several changes into one with `after_idle`.

**Tooltip:** a borderless window in `FIELD` with a `BORDER` edge and the `small` font. It never takes the focus and stays on the screen. It opens after `TOOLTIP_DELAY_MS = 500` without moving to another cell:

| Column | Text |
|---|---|
| NAME | file name with extension |
| FOLDER | whole folder, as in `beat.folder` |
| TAGS | all tags, only if they are cut |

It closes when the mouse moves to another cell or leaves the list, and on a click, key press, mouse wheel, or when the list is built again.

- [x] Tests for `Fitter`, with every character 10 wide:
  - `abcdef` in 60 → `abcdef`; in 40 → `abc…`
  - `ab cd` in 40 → `ab…`, no space before `…`
  - `abc` in 5 → `…`; empty text stays empty
  - fitting `aabb` twice calls `measure` once per different character
- [x] Tests for `Tooltip`: `show` sets the text and leaves the focus where it was; `hide` twice is fine; near the right and bottom edge it stays on the screen
- [x] Tests in `test_app.py`:
  - a beat with a 100-character title ends with `…`, a wider window shows more of it
  - copying and dragging this beat still use its real path
  - resting on NAME shows `Gameboy 160bpm bmin.mp3`; pressing the mouse button closes it, and a drag from there still works
  - a new search closes the tooltip
- [x] See them fail, implement, see them pass
- [x] README, "Browsing": one sentence about resting the mouse on a name
- [x] Run all tests, commit

### Task 4: Show which filters are on

**Files:** modify `core/app.py`, `core/theme.py`, `tests/test_app.py`, `README.md`

**Produces, on `App`:** `active_filters(self) -> list[str]`, `clear_button`, `clear_search_button`, `filter_summary: tk.StringVar`

Texts of `active_filters`, in this order:

| Filter | Text |
|---|---|
| Name | `name "zzz"` |
| BPM | `BPM 140`, `BPM 130 to 150` or `BPM up to 150` |
| Key | `f#min` |
| Favourites | `★ Favourites` |
| No BPM/key | `No BPM/key` |
| Tag | `tag "for Juli"` |
| Hidden tags | `1 hidden tag`, `2 hidden tags` |

- `Clear` is greyed out while `active_filters()` returns nothing. Update it first thing in `update_results`, which returns early for some hints.
- `Hide tags` gets the violet look of an active switch while tags are hidden. Add a `selected` image to `TButton` like the one of `Toggle.TCheckbutton`, and set the state in `_show_hidden_count`.
- Under `No beat found.`, the hint shows the filters joined with ` · ` and a `Clear search` button that calls `clear`. The text in `status` stays exactly `No beat found.`. Neither appears with the other hints (no folder, wrong BPM).

- [x] Tests:
  - every filter from the table alone, and name + BPM range + favourites together in the right order
  - spaces alone in the name field do not count as a filter
  - `Clear` is greyed out at the start, active after typing, greyed out again after `clear`
  - a search without results shows the summary and the button; clicking it brings all beats back
  - with `abc` as BPM and with a missing beat folder, neither is visible
  - hiding a tag sets `selected` on `hide_button`, showing it again removes it
- [x] See them fail, implement, see them pass
- [x] README, "Searching": one sentence about `Clear search`
- [x] Run all tests, commit

### Task 5: Shortcuts window

**Files:** create `core/shortcuts.py`, `tests/test_shortcuts.py`; modify `core/app.py`, `tests/test_app.py`, `README.md`

**Produces:** `SHORTCUTS: tuple[tuple[str, str], ...]` and `show_shortcuts(parent: tk.Misc) -> tk.Toplevel`

| Keys | Effect |
|---|---|
| Space | Play / stop |
| Up / down | Change the beat |
| Right / left | Open / close the versions |
| F | Set or remove the star |
| T, right-click | Choose tags |
| R | Play a random beat |
| Enter, double-click | Show in Explorer |
| Ctrl+A | Select all rows |
| Ctrl+C | Copy the selected files |
| Drag a beat | Copy it into another program |
| Click the waveform | Jump there |
| Right-drag on the waveform | Repeat this part |
| F1 | Show this list |

- Build the window like `ask_tag` in `core/dialogs.py` (icon, dark title bar, centred, no white flash), but without `grab_set`, so that Beatfinder can still be used beside it.
- Two columns: keys in `TEXT`, effects in `MUTED`.
- `Shortcuts` button in the header, to the right of the scan status and `Show folders`. `F1` does the same everywhere in the window.
- `Esc` and `F1` close it. Opening it twice brings the first one to the front.

- [x] Tests:
  - the window shows every entry of `SHORTCUTS`
  - `F1` in the name field opens it, a second call does not create another window, `Esc` closes it
  - the music keeps playing while it opens and closes
  - in the smallest window, the header fits with the status `1234 beats loaded · 2 folders could not be read` and `Show folders` visible
- [x] See them fail, implement, see them pass
- [x] README, "Keys in the result list": `F1` and the button
- [x] Run all tests, commit

### Task 6: Look at the real window

Tests cannot judge readability. Start Beatfinder with the real beats and take a screenshot of each state.

- [x] Default and smallest window, at 100 % and 150 % Windows scaling: nothing overlaps, no button is cut
- [x] A playing beat, several selected beats, an open group with versions, hidden tags, no results
- [x] `▶`, `★`, the loudspeaker and the music icon look right in the new sizes
- [x] Typing in the search is as fast as before with the whole stick
- [x] `build_windows.bat` works and `dist\Beatfinder.exe` looks the same

## Not part of this plan

- **A coloured star:** Tk 8.6 can only colour whole rows, not single cells.
- **A setting for the text size or a light look:** only if 11 pt turns out to be too small or too big.
- **Moving or renaming existing buttons:** everything stays where it is.
