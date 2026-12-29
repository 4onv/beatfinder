# Beatfinder – Implementation plan

> **Note:** This is the original plan for the first version. The README describes how Beatfinder works today, for example how it finds the beat folder and what the default settings are.

> **For Claude Code:** Work through the tasks in order and tick off the steps (`- [ ]`). If the Superpowers skills are installed, use `superpowers:executing-plans`. Most file names in the tests come from the real USB stick, and the patterns were checked against them.

**Goal:** A small Windows program that sits at the top level of the USB stick, finds beats by file name, BPM and/or key, plays them and shows them in Explorer.

**Structure:** On start, the program reads `config.json`, searches the configured folders once in the background and keeps the list in memory. After that, only this list is filtered, so results appear immediately. Search logic and interface are separate, so the logic can be tested without a window.

**Technology:** Python 3.11+, tkinter/ttk, `pygame-ce` (2.5.9, only for the preview), `pytest`, `pyinstaller` for the finished `.exe`.

---

## 1. What the tool should do

**Search**
- Three fields: **Name**, **BPM**, **Key**. All are optional, but at least one must be filled in. Several filled fields apply together (AND).
- **Name:** A part is enough. `was` finds `was geht 140bpm gmin.mp3`. Case, spaces and symbols do not matter, so `wasgeht` finds the beat too. If there are several words, all must occur, in any order.
- **BPM:** one field, either `140` (exact) or `130-150` (range, both ends included).
- **Key:** drop-down list with the 24 keys and an empty entry.

**Select**
- Result list with name, BPM, key and folder.
- Preview inside the program: click through, listen, stop.
- Double-click, Enter or a button opens Explorer with the file selected.

**Configure with `config.json`**
- Which folders are searched.
- Which subfolders are skipped, no matter how deep they are. Small differences in spelling do not matter. A `*` at the end means "starts with".

**Hidden automatically**
- YouTube Shorts: files with `SHORT` in capital letters as a separate word at the end of the name (`Destiny_SHORT.mp3`), optionally followed by a version number of one or two digits (`Destiny_SHORT_2.mp3`). `SHORT` anywhere else, `short`, `Short` and `SHORTY` stay.
- Duplicate file names: each name appears only once, compared without extension and case, across all search folders. The newest file wins. Files changed at most 10 minutes before the newest one count as the same export: among them the format listed first in `extensions` wins, then the newer file, then the alphabetically first path.

**Not included:** calculating BPM/key from the audio, renaming, moving or deleting files, searching FLP files, creating music.

## 2. What the stick really looks like

The top level contains `Analyse, Assets, Beat Battles, Beats, Collabs, Loops, Public, Rapping`. `Beats` contains `.SCRAPBOOK, .SPEEDRUN, Akai Beats, FL 25 Beats, FL 25.2 Beats, Type Beats`.

- The pattern is almost always `<name> <BPM>bpm <key>[ _2][ v3][ extra].mp3`, in a project folder with the same name. Example: `FL 25.2 Beats/Gameboy 160bpm bmin/Gameboy 160bpm bmin_4.mp3`.
- **`FL 25 Beats` and `FL 25.2 Beats` are two different folders.** Only the first one is excluded. A similarity comparison (such as `difflib`) would match both and hide most of the current beats. That is why the rule from task 1 applies and nothing fuzzier.
- FL Studio creates folders such as `Backup`, `Audio`, `Samples` and `!STEMS` in projects. They contain hundreds of recordings and single tracks, but no finished beats. They are therefore in the default exclude list.
- Stem folders are often called `!STEMS LONG GONE` or `!STEM`. The entry `Stem*` covers them. Entries without `*` still only match exactly.
- `Mixing` and `Recorded` in `Public` contain vocals and masters, not beats, and are therefore excluded.
- 12 beats exist as mp3 and wav in the same folder. Only the mp3 is shown.
- Variations that occur: `orchestral try fmin 123bpm` (order), `a#m` instead of `a#min`, `140bpmm`, `153bbpm`, `unknown key`, no details at all (`Euro Million.mp3`).

## 3. Fixed requirements

- The tool **only reads**. It does not change, move or delete anything in the beat folders.
- All paths are relative to the folder the program is in. The drive letter may change.
- `config.json` is always next to the `.exe` or next to `main.py`, even if `--root` is given.
- In the end, the stick only contains `Beatfinder.exe` and `config.json`, both at the top level.
- Interface, code and identifiers in English, no unnecessary comments.
- Audio formats: `mp3, wav, flac, ogg`.
- Keys are always stored and shown as `f#min` / `cmaj`, with sharps instead of flats (`bbmin` becomes `a#min`).
- The window stays usable during a scan.

## 4. Chosen approach

| Approach | Advantage | Disadvantage |
|---|---|---|
| **Python + tkinter, built as an `.exe` (chosen)** | A double-click on the stick is enough, also works on PCs without Python | Starts a few seconds slower from the stick, virus scanners may ask about a new `.exe` |
| Only Python files on the stick | No build needed | Every PC needs Python and `pygame-ce` |
| Local website in the browser | Free design | More parts, opening Explorer only works through a server |

## 5. Files

```
beatfinder/                 (project folder on the PC, not on the stick)
  main.py                   start, --root, open the window
  config.json               default settings
  core/
    text.py                 normalize()
    config.py               load and check config.json
    parser.py               read BPM and key from names
    scanner.py              search the folders
    search.py               check input and filter
    preview.py              playback
    explorer.py             open Explorer
    app.py                  interface
  tests/                    test_text.py, test_config.py, test_parser.py,
                            test_scanner.py, test_search.py, test_explorer.py
  setup_windows.bat         install dependencies
  build_windows.bat         build Beatfinder.exe
  README.md
```

Default `config.json`:

```json
{
  "search_folders": ["Beats", "Collabs", "Public"],
  "exclude_folders": [
    ".scrapbook", ".speedrun", "Akai Beats", "FL25 Beats", "Type Beats",
    "Backup", "Audio", "Samples", "Stem*", "Vocal Stems", "Mixing", "Recorded"
  ],
  "extensions": ["mp3", "wav", "flac", "ogg"]
}
```

## 6. What to check with special care

1. `config.json` was saved with Windows Notepad (BOM) or has a typo: a BOM is accepted, and for a mistake a message names the line. The file is never overwritten. → Task 1
2. A search folder is missing: the rest is searched anyway, and the status line names the missing folder. → Task 3
3. German words look like keys (`am meer`): they do not count as A minor. → Task 2
4. The preview keeps a file open, so the stick cannot be ejected: the file is released on stop and on close. → Task 5
5. Paths with spaces, commas, apostrophes or umlauts (`pi'erre type beat`, `märchenkönig`): Explorer and preview still work. → Tasks 5 and 6

---

## Task 1: Project, spelling rule and config

**Files:** `core/text.py`, `core/config.py`, `config.json`, `setup_windows.bat`, `tests/test_text.py`, `tests/test_config.py`

**Provides:**
- `normalize(text: str) -> str`
- `@dataclass(frozen=True) Config(search_folders: list[str], exclude_folders: list[str], extensions: list[str])`
- `load_config(path: Path) -> Config`, raises `ConfigError(str)` with a readable message

`normalize`: Unicode NFC, `casefold()`, then keep only characters with `isalnum()`. Two folder names count as equal if their normalized forms are **exactly equal**. The only exception: an exclude entry with `*` at the end matches all folders whose normalized name starts that way. Entries that are empty after `normalize` (`*`, `!!!`) are ignored.

- [ ] **Write tests**

```python
@pytest.mark.parametrize("name", ["FL25 Beats", "FL 25 Beats", "fl25beats", "FL_25-BEATS", "Fl 25  beats"])
def test_spelling_variants_are_equal(name):
    assert normalize(name) == "fl25beats"

def test_fl_25_2_is_a_different_folder():
    assert normalize("FL 25.2 Beats") != normalize("FL25 Beats")

def test_leading_symbols_are_ignored():
    assert normalize(".SCRAPBOOK") == normalize("scrapbook")
    assert normalize("!STEMS") == normalize("Stems")
```

  For `load_config` with `tmp_path`:
  - `test_accepts_utf8_bom`: a file written with `utf-8-sig` loads normally.
  - `test_missing_file_creates_default`: the file is created with the values from section 5.
  - `test_broken_json_names_line_and_keeps_file`: `ConfigError` contains `line 3`, the file content is unchanged afterwards.
  - `test_missing_key_uses_default`: only `search_folders` is given, the rest comes from the defaults.
- [ ] **Run the tests:** `python -m pytest tests/test_text.py tests/test_config.py -v` → fails
- [ ] **Implement**, `setup_windows.bat` installs `pygame-ce==2.5.9 pytest pyinstaller`
- [ ] **Run the tests** → all green
- [ ] **Commit:** `add config loading and folder name normalization`

## Task 2: Read BPM and key from the name

**Files:** `core/parser.py`, `tests/test_parser.py`

**Uses:** `normalize`
**Provides:**
- `KEYS: list[str]` (24 entries, `cmin … bmin`, `cmaj … bmaj`, only with `#`)
- `parse_name(stem: str) -> tuple[int | None, str | None]`
- `parse_beat(stem: str, folder_name: str) -> tuple[int | None, str | None]`

These patterns were tested with the real file names, please use them as they are (all with `re.IGNORECASE`):

```python
BPM = r"(?<![\d.,])(\d{2,3})(?:[.,]\d+)?\s*b+pm"
KEY = r"(?<![a-z0-9#])([a-g])(#|b)?\s?(minor|major|min|maj)(?![a-z])"
SHORT_MINOR = r"b+pm+[\s_]+([a-g])(#|b)?m(?![a-z])"   # only if KEY finds nothing
```

Then convert flats: `db→c#, eb→d#, gb→f#, ab→g#, bb→a#, cb→b, fb→e, e#→f, b#→c`.

**Folder name as a fallback (`parse_beat`):** If BPM or key is missing in the file name, the missing value is taken from the direct parent folder. This only applies if the title of the folder (everything before the first BPM or key, normalized, not empty) occurs in the normalized file name. This way `rappen auf perimeter.mp3` gets the 93 BPM of its folder, but `Clap 7.wav` in the folder of a beat does not. Values in the file name always take priority.

- [ ] **Write tests**

```python
@pytest.mark.parametrize("stem, expected", [
    ("Gameboy 160bpm bmin_4", (160, "bmin")),
    ("orchestral try fmin 123bpm", (123, "fmin")),
    ("Mr. Feel 150bpm a#m", (150, "a#min")),
    ("orchestra meets rap 140bpmm dmin", (140, "dmin")),
    ("playboi carti like 153bbpm cmin", (153, "cmin")),
    ("shibuya on crack140bpm f#min", (140, "f#min")),
    ("BEAT_83bpm_fmin_808", (83, "fmin")),
    ("x 90 BPM Eb Major", (90, "d#maj")),
    ("x 92.5bpm Bbmin", (92, "a#min")),
    ("raf x bonez am meer aus benzin 130bpm amin", (130, "amin")),
    ("raf x bonez am meer", (None, None)),
    ("helldiver 175bpm unknown key", (175, None)),
    ("1999 type beat", (None, None)),
])
def test_parse_name(stem, expected):
    assert parse_name(stem) == expected

@pytest.mark.parametrize("stem, folder, expected", [
    ("rappen auf perimeter", "perimeter 93bpm emin", (93, "emin")),
    ("raf x galactico 80", "raf x galactico 80 bpm", (80, None)),
    ("Clap 7", "pi'erre type beat 165bpm fmin", (None, None)),
    ("ja mann 102bpm emin_2", "ja mann 102bpm cmin", (102, "emin")),
])
def test_parse_beat(stem, folder, expected):
    assert parse_beat(stem, folder) == expected
```

- [ ] **Run the tests:** `python -m pytest tests/test_parser.py -v` → fails
- [ ] **Implement**
- [ ] **Run the tests** → all green
- [ ] **Commit:** `parse bpm and key from beat names`

## Task 3: Search the folders

**Files:** `core/scanner.py`, `tests/test_scanner.py`

**Uses:** `Config`, `normalize`, `parse_beat`
**Provides:**
- `@dataclass(frozen=True) Beat(path: Path, name: str, folder: str, bpm: int | None, key: str | None)`: `name` without extension, `folder` relative to the stick
- `@dataclass(frozen=True) ScanResult(beats: list[Beat], missing_folders: list[str])`
- `scan(root: Path, config: Config) -> ScanResult`
- `is_excluded(name: str, patterns: list[str]) -> bool`
- `is_short(stem: str) -> bool`
- `remove_duplicates(beats: list[Beat], extensions: list[str]) -> list[Beat]`

Use `os.walk` and remove excluded folders directly from `dirnames`, so they are never entered (`Backup` alone occurs hundreds of times). The search folders themselves are never excluded. Skip unreadable folders. Sort the result by name, ignoring case.

- [ ] **Write tests** (recreate folders with `tmp_path` and empty files)
  - `test_excludes_folder_at_any_depth`: `Beats/a/b/.SCRAPBOOK/x 90bpm emin.mp3` is missing from the result.
  - `test_fl_25_excluded_but_fl_25_2_found`: with `"FL25 Beats"` in the list, `Beats/FL 25 Beats/…` is missing and `Beats/FL 25.2 Beats/…` is there.
  - `test_only_audio_files`: `.flp` and `.txt` are missing, `.MP3` in capital letters is there.
  - `test_folder_named_like_audio_file_is_not_a_beat`: a **folder** called `bittersweet.wav` is not a result.
  - `test_missing_search_folder_is_reported`: `missing_folders == ["Collabs"]`, beats from the other folders are there.
  - `Stem*` skips `!STEMS LONG GONE`, `!STEM` and `stems`, but not `Vocal Stems`. `*` and `!!!` exclude nothing.
  - `Destiny_SHORT.mp3` is missing, `LIFE IS SHORT 140bpm gmin.mp3`, `short story 90bpm.mp3` and `SHORTY 90bpm.mp3` are there.
  - The same name as mp3 and wav from one export gives one result (mp3). If `wav` comes first in `extensions`, the wav wins. If one file is more than 10 minutes newer, it wins. `x_2` is kept next to `x`.
- [ ] **Run the tests:** `python -m pytest tests/test_scanner.py -v` → fails
- [ ] **Implement**
- [ ] **Run the tests** → all green
- [ ] **Commit:** `scan configured folders for beats`

## Task 4: Search and filter

**Files:** `core/search.py`, `tests/test_search.py`

**Uses:** `Beat`, `normalize`
**Provides:**
- `parse_bpm_input(text: str) -> tuple[int, int] | None`, raises `ValueError` for invalid input
- `@dataclass(frozen=True) Query(name: str, bpm: tuple[int, int] | None, key: str | None)` with `is_empty -> bool`
- `search(beats: list[Beat], query: Query) -> list[Beat]`

Name: split the input at spaces, normalize each word, drop empty words. Every remaining word must occur in the normalized file name. If no word remains (such as for `!!!`), the name counts as not filled in. Beats without BPM or key drop out as soon as that field is filtered.

- [ ] **Write tests**

```python
@pytest.mark.parametrize("text, expected", [
    ("", None), ("140", (140, 140)), ("130-150", (130, 150)),
    ("130 – 150", (130, 150)), ("150-130", (130, 150)),
])
def test_parse_bpm_input(text, expected):
    assert parse_bpm_input(text) == expected

@pytest.mark.parametrize("text", ["abc", "130-", "-", "1-2-3"])
def test_invalid_bpm_input(text):
    with pytest.raises(ValueError):
        parse_bpm_input(text)
```

  For `search`:
  - `was`, `WAS`, `wasgeht` and `geht was` each find `was geht 140bpm gmin`.
  - `pierre` finds `pi'erre type beat 165bpm fmin`.
  - BPM `(130, 150)` finds beats with exactly 130 and 150, not 129 or 151.
  - BPM and key together only return beats that match both.
  - A beat without BPM appears in a name search, but not in a BPM search.
  - An empty `Query` returns `[]`, `Query("!!!", None, None).is_empty` is `True`.
- [ ] **Run the tests:** `python -m pytest tests/test_search.py -v` → fails
- [ ] **Implement**
- [ ] **Run the tests** → all green
- [ ] **Commit:** `add beat search by name, bpm and key`

## Task 5: Preview and Explorer

**Files:** `core/preview.py`, `core/explorer.py`, `tests/test_explorer.py`

**Provides:**
- `class Preview` with `play(path: Path) -> None`, `stop() -> None`, `is_playing -> bool`, `set_volume(value: float) -> None`, `close() -> None`. `play` raises `PreviewError` if the file cannot be played or there is no audio device.
- `explorer_command(path: Path) -> str`, `show_in_explorer(path: Path) -> None`

`Preview` uses `pygame.mixer.music` and only starts the mixer on the first `play`. `stop()` and `close()` also call `pygame.mixer.music.unload()`, so the stick can still be ejected.

Explorer needs the command as **one string**: `explorer /select,"F:\Folder\File.mp3"`. If it is passed as a list, Python puts the quotes in the wrong place as soon as there are spaces. Ignore the return value, `explorer` reports `1` even on success.

- [ ] **Write the test**

```python
def test_explorer_command_quotes_only_the_path():
    path = PureWindowsPath(r"F:\Beats\pi'erre, type beat\märchenkönig 140bpm fmin.mp3")
    assert explorer_command(path) == (
        'explorer /select,"F:\\Beats\\pi\'erre, type beat\\märchenkönig 140bpm fmin.mp3"'
    )
```

- [ ] **Run the test** → fails, **implement**, run again → green
- [ ] **Check by hand:** play and stop one mp3 and one wav from the stick. Show a file with spaces and an umlaut in Explorer, it must be selected.
- [ ] **Commit:** `add audio preview and explorer integration`

## Task 6: Interface

**Files:** `core/app.py`, `main.py`

**Uses:** everything from tasks 1–5
**Provides:** `run(root: Path, config_path: Path) -> None`

```
┌ Beatfinder ──────────────────────────────────────────────┐
│ Name [ was            ]  BPM [ 130-150 ]  Key [ gmin ▾ ] │
│                                         [Clear] [Rescan] │
├──────────────────────────────────────────────────────────┤
│ Name                      BPM   Key    Folder            │
│ was geht 140bpm gmin      140   gmin   Beats/FL 25.2 …   │
│ was geht 140bpm gmin_2    140   gmin   Beats/FL 25.2 …   │
├──────────────────────────────────────────────────────────┤
│ [▶ Play] [■ Stop]  Volume ──●──       [Show in Explorer] │
│ 2 matches                                                │
└──────────────────────────────────────────────────────────┘
```

**Behaviour**
- The result list updates while typing, about 200 ms after the last input.
- Everything empty: empty list, hint `Enter a name, BPM or key.`
- Invalid BPM: hint `Enter the BPM as 140 or 130-150.`, no popup.
- No results: `No beat found.`
- **Keys in the list:** Space plays or stops, the arrow keys change the beat. If a preview is running, the newly selected beat plays immediately. Enter and double-click open Explorer.
- Space only applies in the list, so spaces can be typed normally in the name field.
- Explorer only opens on double-click, Enter or the button, not on a single click. The preview stops when it opens.
- The scan runs in a thread. The result comes back through a `queue.Queue`, polled with `root.after`. The thread does not touch any tkinter elements.
- Status line during the scan: `Looking for beats…`, then `<number> beats loaded`, for missing folders also `Not found: Collabs`.
- `Rescan` also reads `config.json` again.
- `ConfigError` and `PreviewError` appear as an understandable message, the window stays open.
- Call `Preview.close()` on close.

**Determine the stick folder (`main.py`):** `--root <path>` if given. Otherwise, as an `.exe` (`sys.frozen`), the folder of `sys.executable`, otherwise the project folder. `config.json` is always next to the program, `--root` does not change that.

- [ ] **Implement**
- [ ] **All tests:** `python -m pytest -v` → all green
- [ ] **Check with the real stick:** `python main.py --root F:\` (adjust the drive). `config.json` comes from the project folder, nothing is written to the stick.
  - Name `gameboy` → results from `FL 25.2 Beats`, none from `FL 25 Beats`
  - BPM `140-150`, key `f#min` → among others `Lay Down 143bpm f#min Premix` and `drillish 145bpm f#min`
  - No result from `Backup`, `Audio`, `Samples` or `!STEMS`
  - Switch beats with the arrow keys during the preview, then stop
- [ ] **Commit:** `add beatfinder window`

## Task 7: Build the `.exe` and put it on the stick

**Files:** `build_windows.bat`, `README.md`

- [ ] **Write `build_windows.bat`:** `python -m PyInstaller --onefile --windowed --name Beatfinder main.py`, then copy `config.json` to `dist\`
- [ ] **Build** → `dist\Beatfinder.exe` and `dist\config.json` exist
- [ ] **Ask before copying anything to the stick.** Then copy both files to the top level. Do not overwrite an existing `config.json`.
- [ ] **Start from the stick:** double-click `Beatfinder.exe`, search, listen, show in Explorer. Then close the program and eject the stick, this must work without a message.
- [ ] **Write `README.md`:** start, search, keys, explain `config.json`, rebuild
- [ ] **Commit:** `add windows build and readme`

---

## Done when

- A double-click on `Beatfinder.exe` on the stick is enough, without installation.
- Every combination of name, BPM and key works, and the hint appears when everything is empty.
- `FL 25 Beats` is skipped in every spelling, `FL 25.2 Beats` is not.
- Listening, switching and showing in Explorer work with mouse and keyboard.
- All tests are green and nothing about the beat files was changed.
