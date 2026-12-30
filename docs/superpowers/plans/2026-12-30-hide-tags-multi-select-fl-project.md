# Hide Tags, Select Several Beats, Open FL Project – Implementation Plan

> **For Claude Code:** Work through the tasks in order and tick off the steps (`- [ ]`). Write the tests of a task first, then the code. Commit after each task. If the code has changed since commit `4b192d9` and something here no longer fits, say so before working around it.

**Goal:** Find a beat that is still free, send a whole selection to an artist, and get from a beat to its FL Studio project in one click.

**Features**

1. **Hide tags:** beats tagged `used` or `sold` disappear from the list and from `Random beat`.
2. **Open FL project:** a button that opens the newest `.flp`, only if it is in the same folder as the beat.
3. **Select several beats:** star, tag, copy or drag them together, or save them as a ZIP.

**Tech stack:** as before (Python 3.11+, tkinter/ttk, `pygame-ce`, `pytest`). No new dependency.

**Rules that stay**

- Beatfinder never changes, moves or renames a beat or a project.
- Do not change `normalize` or what `parse_name` returns (see `docs/open-bugs.md`). Stars and tags would be lost.
- With one beat selected, everything works exactly as today. All existing tests stay green without being changed, except fakes for `copy_file` and `drag_file`, whose names change in task 5.

---

## 1. How it should work

```
 [★ Favourites] [No BPM/key] [All tags ▾] [Hiding 2 tags]        [Random beat]
┌──────────────────────────────────────────────────────────────────────────────┐
│     NAME                        BPM  KEY    TAGS      FOLDER        DATE ▼   │
│ ▌ ★ Gameboy 160bpm bmin_4   +2  160  bmin   sad       Beats/FL 25…  2026-12-28│
│ ▌ ☆ was geht 140bpm gmin        140  gmin   for Juli  Beats/FL 25…  2026-12-19│
│   ☆ Lay Down 143bpm f#min       143  f#min            Beats/FL 25…  2026-12-16│
└──────────────────────────────────────────────────────────────────────────────┘
 5 matches · 7 files          2 selected [Save as ZIP…]  [Beat folder…] [Rescan]

 ▶ Gameboy 160bpm bmin_4   Autoplay  🔊 ──●──  [Open FL project] [Show in Explorer]
```

`▌` only stands for the selection colour here.

### Hide tags

- A button next to `All tags` opens a menu with every tag. A click sets or removes the `✓`. Several tags can be hidden at once.
- Button text: `Hide tags`, then `Hiding 1 tag`, `Hiding 2 tags`. It must always be visible that something is hidden.
- Without any tags yet, the menu has one greyed-out entry: `No tags yet`.
- A beat disappears if it has **at least one** hidden tag. Tags belong to all versions, so the whole group disappears.
- Upper and lower case do not matter, as with the tag filter.
- The tag chosen in `All tags` wins over hiding **that same tag**. Otherwise choosing `used` while `used` is hidden would show an empty list. Other hidden tags still apply, so `for Juli` plus hidden `used` shows what is still free for Juli.
- If you tag a beat with a hidden tag, its row stays until the list is next rebuilt (search, sort, rescan). This is how stars and tags work already, and a misclick can be undone. **`Random beat` skips it at once**, so listening, tagging `used` and pressing `R` never brings the beat back.
- `Clear` also resets the hidden tags. They are not remembered after a restart, like the other filters.

### Open FL project

- New button `Open FL project` to the left of `Show in Explorer`. It always refers to the same beat as `Show in Explorer`.
- Only `.flp` files **directly in the folder of the beat's audio file** count. No subfolders, no parent folder, no search on the rest of the stick.
- Which one is opened:
  - If all listed beats in that folder are versions of this one beat: the `.flp` changed last, whatever its name.
  - If the folder contains different beats (such as a flat `Public` folder): only an `.flp` that belongs to this beat by name, and of those the one changed last. Its title must be the same (`beat_title`). If its name also contains a BPM or key, they must match too. Without this rule, the button would open the project of another beat.
- If there is no such file, the button is greyed out. It does not disappear, so the player does not jump.
- The preview stops when a project is opened, as with `Show in Explorer`.
- With several beats selected, it still opens only one project.

### Select several beats

| Action | Effect |
|---|---|
| Ctrl+click | Add or remove a beat |
| Shift+click | Everything from the last clicked beat to here |
| Ctrl+A | All rows you can see. In a search field it still selects the text |
| Click | Only this beat, as today |
| `F` | If all selected beats have a star, remove it, otherwise give all of them one |
| `T` or right-click on a selected beat | Tag menu for all selected beats |
| Right-click on another beat | Tag menu only for that beat, the selection stays (as today) |
| Click on `☆` | Only this beat, the selection stays (as today) |
| Ctrl+C, dragging a selected beat | All selected files |
| Dragging a beat that is not selected | Only that beat |
| Enter, double-click, space | One beat, as today |

- **Tag menu for several beats:** `✓` if all of them have the tag, `–` if only some do. A click on `✓` removes it from all, a click on anything else gives it to all.
- **What you see is what is selected.** Versions in a closed group are never selected. A closed group stands for its newest version. This applies to Shift+click, Ctrl+A and closing a group.
- **The music keeps playing** while several beats are selected. A Ctrl+click must not switch the preview.
- **Autoplay** moves on without touching a selection of several beats. `Random beat` replaces the selection, as today.
- After a search or sort, the selected beats that are still listed stay selected.
- **Missing files:** if one of the files is gone, nothing is copied, dragged or zipped, and one message names the missing files. An incomplete package should never go out unnoticed.

### Save as ZIP

- With two or more beats selected, `2 selected` and `Save as ZIP…` appear at the bottom.
- A save dialog suggests `Beats 2026-12-30.zip` (today's date).
- The ZIP contains the listed files without folders. If a beat exists as mp3 and wav, that is the one Beatfinder lists.
- While it is being written, the button is greyed out and the text says `Saving 10 beats…`. The window stays usable and the music plays on.
- Afterwards, Explorer shows the finished ZIP.
- If something goes wrong, there is a message and no half-finished file. An existing ZIP with that name is only replaced once the new one is complete.

---

## 2. Approaches

**Hide tags**
- **Own button with a menu (chosen):** several tags at once, and it combines with `All tags`.
- `Without used` entries in the `All tags` dropdown: only one choice at a time, so no `used` **and** `sold`, and no `for Juli` without `used`.

**Find the project**
- **Collect `.flp` names during the scan, choose the newest on click (chosen):** the scan visits every folder anyway. Choosing on click finds a project that was saved after the scan.
- Look into the folder on every selection: noticeable on a slow stick while scrolling with the arrow keys.

**Select several**
- **`selectmode="extended"` of the Treeview (chosen):** Ctrl+click and Shift+click already work.
- Checkboxes in every row: another column, and the star is already there.

---

## 3. Traps

The first five were tested with a small script on Linux with Tk 8.6.12 and 9.0.3, with the same result in both.

1. **`tree.selection()` is in list order, not click order.** After a click on E and a Ctrl+click on C, `selection()[0]` is C. `selected_beat()` uses exactly that. It has to return the row with the focus if that row is selected, and otherwise the first selected row.
2. **Pressing the mouse on a selected row immediately selects only that row**, before the drag starts. So dragging 10 beats would drag one. On a plain press on a row that is already part of a larger selection, return `"break"` and reduce the selection only on release, if nothing was dragged. The `break` also skips Tk's own handling, so set the focus to the list yourself.
3. **The binding for `<Button-1>` also runs for Ctrl+click and Shift+click.** Check `event.state & 0x0005`. Trap 2 must not apply to them.
4. **Shift+click also selects the versions in closed groups.** Remove them from the selection afterwards.
5. **Ctrl+A does nothing in a Treeview.** It needs its own binding, for `a` and `A` (Caps Lock).
6. **Stars and tags belong to a beat, not to a file.** If two versions of a beat are selected and `toggle_tag` runs for each, the tag is set and removed again. Reduce the selection to one beat per `group_key`, and set a fixed value instead of toggling.
7. **`Marks._save` writes the whole `marks.json` every time.** Ten beats must be one write, so that either all or none are saved.
8. **`_play_next` calls `_select`**, which would replace a selection of several beats. `_toggle_group` does too when a group is closed. `_show_beats` only restores one selected beat.
9. **`_on_select` starts the preview of the selected beat** while music is playing. With several selected, it must only update the display.
10. **ZIP cannot store dates before 1980** and raises `ValueError`. A broken stick can report any date (see `format_date`). Use `zipfile.ZipFile(..., strict_timestamps=False)`.

---

## 4. Tasks

### Task 1: Hide tags

Files: `core/search.py`, `core/app.py`, `tests/test_search.py`, `tests/test_app.py`

- [x] **Tests, search:** a hidden tag removes the beat · one of several tags is enough · case does not matter · the chosen tag wins over hiding the same tag · another hidden tag still applies · a query with only hidden tags is not empty.
- [x] **Implement:** `Query` gets `hidden: frozenset[str] = frozenset()`, already in `casefold`. Include it in `is_empty`.
- [x] **Tests, window:** hiding two tags removes both kinds of beats · the button text shows the number · `Clear` resets it · a tag that no beat has any more is also removed from the hidden tags · `Random beat` never plays a beat that was just given a hidden tag, even though its row is still there · if only hidden beats are left, `Random beat` does nothing.
- [x] **Implement:** move the menu colours from `tag_menu` into a shared helper so both menus look the same. Extend `_update_tag_filter` for removed tags.
- [x] Check that the filter row fits into the smallest window.
- [x] Commit.

### Task 2: Open FL project

Files: new `core/project.py` and `tests/test_project.py`, plus `core/scanner.py`, `core/app.py` and their tests

- [ ] **Check on the real stick first**, if it is plugged in, and only by reading: how many listed beats have an `.flp` in the same folder, and how many of those folders contain different beats? If almost none have one, stop and tell the user before building this.
- [ ] **Tests, choice:** only one beat in the folder → newest `.flp`, whatever its name · different beats → only the matching name, newest first · different beats and no matching name → none · `Gameboy_2.flp` belongs to `Gameboy 160bpm bmin` · `night 150bpm.flp` does not belong to `night 140bpm gmin` · `.FLP` in capitals counts · an `.flp` in a subfolder does not count.
- [ ] **Implement:** `core/project.py` without any window code. One function decides which files belong to the beat, one picks the newest. A file that cannot be read is skipped.
- [ ] **Scan:** `ScanResult` also returns the `.flp` files per folder. Use the file names `os.walk` already provides, without an extra `stat`.
- [ ] **Window:** after the scan, store per folder which beats are in it. `_update_player` runs on every selection and must not go through all beats. On click, read the folder again and then choose the newest file.
- [ ] **Open** with `os.startfile`. Put it into its own function, because it only exists on Windows and tests have to replace it.
- [ ] **Messages:** the project is gone → `There is no FL project next to this beat any more.` · Windows knows no program for `.flp` or opening fails → `The project could not be opened:` plus the reason.
- [ ] `test_player_fits_into_the_smallest_window` has to include the new button. The beat's name must remain readable there. If it does not, shorten the volume slider.
- [ ] Commit.

### Task 3: Selection

Files: `core/app.py`, `tests/test_app.py`

- [ ] **Tests:** Ctrl+click adds and removes · Shift+click over a closed group selects only its newest version · over an open group also the visible versions · Ctrl+A selects the visible rows, and in the name field only text · the player keeps showing the beat clicked first (trap 1) · Ctrl+click does not switch the music · autoplay leaves several selected beats alone · searching and sorting keep the selection · closing a group with a selected version selects its newest one and leaves the other beats selected · a plain click reduces to one beat · `2 selected` appears and disappears.
- [ ] **Implement:** `selectmode="extended"`, plus a `selected_beats()` in list order. `selected_beat()` stays for everything that concerns one beat.
- [ ] `_on_tag_key` opens the menu at the row of `selected_beat()`, not at `selection()[0]`.
- [ ] Commit.

### Task 4: Stars and tags for several beats

Files: `core/marks.py`, `core/app.py`, `tests/test_marks.py`, `tests/test_app.py`

- [ ] **Tests:** `F` with mixed stars gives all one, a second `F` removes all · two versions of one beat count once (trap 6) · `marks.json` is written once · if saving fails, no beat is changed · the menu shows `✓`, `–` or nothing · a new tag goes to all selected beats, and existing spelling is kept · right-click on another beat changes only that beat · clicking `☆` in a selection changes only that beat.
- [ ] **Implement:** `Marks` gets methods that set a fixed value for a list of beats. The existing methods for one beat can use them.
- [ ] `_mark` takes a list. `_remember_files` must then receive the files of **all** marked beats, otherwise their stars are lost after renaming.
- [ ] Commit.

### Task 5: Copy and drag several files

Files: `core/clipboard.py`, `core/dragging.py`, `core/app.py` and their tests

- [ ] **Tests:** `file_list` with several paths · Ctrl+C copies all in list order · dragging a selected beat drags all and keeps the selection · dragging another beat drags only that one · pressing and releasing without moving reduces the selection to that beat · double-click on a selected beat opens Explorer once · one missing file: nothing is copied, one message with its name.
- [ ] **Clipboard:** `file_list` takes several paths. Every path ends with `\0`, the whole list with one more `\0`. Rename `copy_file` to `copy_files`.
- [ ] **Dragging:** the beats are usually in different folders. The current way through `IShellItem` only works for one file. For several, use `IShellItemArray`:
  1. `SHParseDisplayName` for each path gives an ID list.
  2. `SHCreateShellItemArrayFromIDLists` turns them into one array.
  3. `BindToHandler` with the existing `AS_DATA_OBJECT` (`BHID_DataObject`) gives the data object. It is in slot 3 here as well. Do **not** use `BHID_SFUIObject`, which only allows files from a single folder ([Microsoft](https://learn.microsoft.com/windows/win32/api/shobjidl_core/nf-shobjidl_core-ishellitemarray-bindtohandler)).
  4. `SHDoDragDrop` as before, only with `DROPEFFECT_COPY`.
  5. Free every ID list with `CoTaskMemFree` and release both objects, also after an error.

  Use this way for a single file too, so there is only one. Rename `drag_file` to `drag_files`.
- [ ] Set `argtypes` for every new Windows function, otherwise 64-bit pointers are cut off.
- [ ] Commit.

### Task 6: Save as ZIP

Files: new `core/package.py` and `tests/test_package.py`, plus `core/app.py`

- [ ] **Tests:** the ZIP contains exactly the selected files without folders · umlauts in names survive · a file dated 1970 works (trap 10) · after an error, neither a half-finished file is left nor an existing ZIP changed · cancelling the dialog does nothing · the button is greyed out while saving · afterwards Explorer is asked to show the ZIP.
- [ ] **Implement:** write to `<name>.zip.tmp`, then `os.replace`. Use `ZIP_STORED`: mp3 does not get smaller, and wav hardly does for the time it takes. File names cannot collide, because `remove_duplicates` lists every name only once.
- [ ] Write in a separate thread and hand over the result through a queue, as the scan does. Not a daemon thread, so that a ZIP is finished even if the window is closed.
- [ ] Commit.

### Task 7: Finish

- [ ] **README:** `Hide tags` under *Searching*, a new section on selecting several beats and the ZIP, `Open FL project` with its folder rule, Ctrl+A in the key table. Correct the sentences that only mention one beat (Ctrl+C, dragging, `F`, `T`, `Clear`, `Random beat`).
- [ ] All tests pass: `.venv\Scripts\python -m pytest`. Note that `test_autoplay_skips_the_versions_of_a_closed_group` can fail depending on the keyboard focus. This is already known.
- [ ] `build_windows.bat` works, and `Beatfinder.exe` can write a ZIP. `Beatfinder.spec` leaves out some modules, so check this in the `.exe` itself.
- [ ] Commit. Push only if the user asks for it.

---

## 5. To check by hand on Windows

Automated tests cannot cover this:

- [ ] Drag 3 beats from **different folders** into Explorer: 3 files arrive, the originals stay
- [ ] The same into Discord
- [ ] Ctrl+C with 3 beats, then Ctrl+V into Explorer and Discord
- [ ] `Open FL project` starts FL Studio with the right project
- [ ] `Open FL project` is greyed out for a beat without an `.flp` next to it
- [ ] Save 10 beats as a ZIP while a beat is playing: no stutter, and the ZIP opens in Explorer
- [ ] Hide `used` and `sold`, then press `R` several times: none of them is played

## 6. Not part of this

- Remembering hidden tags after a restart
- Keeping a selection across different searches. Instead: give the beats a tag such as `for Juli`, choose that tag, press Ctrl+A
- Searching for projects outside the beat's folder
- Selecting with Shift+arrow keys
- Converting wav to mp3 for the ZIP
