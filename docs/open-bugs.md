# Open Bugs – Fix Plan

> **For Claude Code:** Work through the bugs in order, one commit per bug, and tick off the steps (`- [ ]`). REQUIRED SUB-SKILLS: `superpowers:executing-plans` and `superpowers:test-driven-development`.

**Goal:** Fix every open issue labelled `bug`. Nothing else.

**As of:** 2026-12-29, commit `dfd2943`. Line numbers refer to this commit and move once you start editing, so go by the function names.

| Order | Issue | Bug | Files | Size |
|---|---|---|---|---|
| 1 | [#15](https://github.com/suspectedesp/beatfinder/issues/15) | Mouse wheel over a closed dropdown changes the key or tag filter | `core/app.py` | small |
| 2 | [#16](https://github.com/suspectedesp/beatfinder/issues/16) | Three quick clicks on a beat open Explorer twice | `core/app.py` | small |
| 3 | [#17](https://github.com/suspectedesp/beatfinder/issues/17) | BPM search rejects `92.5` and `92,5` | `core/search.py` | small |
| 4 | [#19](https://github.com/suspectedesp/beatfinder/issues/19) | `marchen` does not find `Märchen` | `core/text.py`, `core/search.py` | medium |

The bugs do not depend on each other. #15 and #16 come first because they happen by accident during normal use.

**Not part of this plan:** #21 (copy and drag a beat) is open too, but it is an enhancement.

**Checked beforehand:** All four bugs were reproduced, and the fixes below were tried in a throwaway copy on Linux with Tk 8.6. The new tests failed before and passed after, and no other test in the affected files broke. Not checked there: Windows and the built `.exe`.

---

## Rules for all four

- **Never change `normalize` or what `parse_name` returns.** Both are part of the entries in `marks.json` (`märchen|140|gmin`, `x|92|gmin`). Changing them loses stars and tags. `normalize` also decides which folders `exclude_folders` skips.
- Write the tests first and see them fail for the expected reason.
- No new dependency, no refactoring on the side.
- Run the tests with `.venv\Scripts\python -m pytest`.

**Known test problem, not one of these bugs:** `test_autoplay_skips_the_versions_of_a_closed_group` can fail, depending on whether the test window gets the keyboard focus. With the focus, a beat is selected. If a rescan then makes it an older version, its group opens so that the selection stays visible. If this test already fails before your first change, leave it and mention it.

---

## 1. Mouse wheel changes the filters (#15)

**Reproduce:** Empty search, pointer over the closed `KEY` dropdown, one wheel step down. The key becomes `cmin` and the list is filtered. The tag dropdown does the same.

**Cause:** Tk binds the mouse wheel to every `ttk.Combobox` and moves to the next entry. Beatfinder does not switch this off. The dropdowns are created in `_build_fields` (`core/app.py:184`) and `_build_filters` (`core/app.py:197`).

**Preparation:** The key dropdown has no name yet. Store it as `self.key_filter` before you write the test, otherwise the test fails because of the missing name and not because of the bug:

```python
self.key_filter = ttk.Combobox(
    fields, textvariable=self.key, values=["", *KEYS], width=8, state="readonly", font=text_font)
self.key_filter.grid(row=1, column=3, sticky="ns", padx=(gap, 0))
```

**Fix:** Stop the event on both dropdowns, in `_build_fields` after `_build_filters` was called:

```python
for dropdown in (self.key_filter, self.tag_filter):
    dropdown.bind("<MouseWheel>", lambda _: "break")  # Tk would choose the next entry
```

**Watch out:** Bind to the two dropdowns, not to the whole window. The opened list is a widget of its own and has to keep scrolling.

**Tests** for `tests/test_app.py`:

```python
def test_mouse_wheel_over_a_closed_dropdown_changes_nothing(app):
    app.marks.add_tag(app.beats[0], "sad")
    app._update_tag_filter()
    for dropdown in (app.key_filter, app.tag_filter):
        dropdown.event_generate("<MouseWheel>", delta=-120)
    settle(app)
    assert (app.key.get(), app.tag.get(), len(rows(app))) == ("", "All tags", 3)
```

- [x] `self.key_filter` added, all tests still pass
- [x] Test added and seen failing because the key is `cmin`
- [x] Fix added, all tests pass
- [ ] By hand on Windows: the wheel over both closed dropdowns does nothing, and an opened key list still scrolls
- [x] Commit: `ignore the mouse wheel over closed dropdowns (#15)`

---

## 2. Explorer opens more than once (#16)

**Reproduce:** Click a beat name three times quickly. Two Explorer windows open. Every further quick click opens one more: 4 clicks open 3, 5 clicks open 4.

**Cause:** Tk runs the `<Double-1>` binding again for the third and every later quick click, unless there is a binding for `<Triple-1>`. The binding is in `_build_table` (`core/app.py:251`), the handler is `_on_double_click` (`core/app.py:779`).

**Fix:** Add a `<Triple-1>` binding. It also catches the fourth and later clicks.

```python
self.tree.bind("<Triple-1>", self._on_more_clicks)
```

```python
def _on_more_clicks(self, event: tk.Event) -> str | None:
    """Tk runs <Double-1> again for every further quick click, unless there is a binding for <Triple-1>."""
    if self._on_click(event) or self._cell(event)[0]:
        return "break"
    return None  # on a heading, Tk sorts again
```

**Watch out:** A handler that only returns `"break"` is not enough. It swallows the third click on a star or on `+2`, and these have to count one by one. That is why `_on_click` runs first.

**Tests** for `tests/test_app.py`:

```python
@pytest.mark.parametrize("times", [2, 3, 4, 5])
def test_quick_clicks_on_a_name_open_explorer_once(app, opened, times):
    for _ in range(times):
        click(app, app.tree.get_children()[0], "name")
    assert opened == ["Gameboy 160bpm bmin"]


def test_quick_clicks_on_a_star_count_one_by_one(app, opened):
    for _ in range(3):
        click(app, app.tree.get_children()[1], "star")
    assert stars(app) == ["☆", "★", "☆"]
    assert opened == []


def test_quick_clicks_on_the_version_count_count_one_by_one(app, versions, opened):
    for _ in range(3):
        click(app, versions, "versions")
    assert app.tree.item(versions, "open")
    assert opened == []


def test_three_quick_clicks_on_a_heading_sort_three_times(app, opened):
    app.window.update()
    x, y, width, _ = app.tree.bbox(app.tree.get_children()[0], "bpm")
    for _ in range(3):
        click_at(app, x + width // 2, y // 2)
    assert headings(app)[1] == "BPM ▲"
    assert opened == []
```

Only the cases with 3, 4 and 5 clicks on a name fail before the fix. The others protect what already works.

- [x] Tests added, the three cases seen failing
- [x] Fix added, all tests pass
- [ ] By hand on Windows: a triple-click opens one Explorer window
- [x] Commit: `open explorer only once on a triple-click (#16)`

---

## 3. BPM search rejects decimals (#17)

**Reproduce:** Type `92.5` or `92,5` into `BPM` or `BPM TO`. The list is empty and says `Enter the BPM as a number, such as 140.`

**Cause:** `BPM_INPUT` (`core/search.py:8`) only allows whole numbers. File names may contain decimals (`NUMBER` in `core/parser.py:19`), but only the part before the point is stored, so `x 92.5bpm gmin` is 92.

**Decision:** As suggested in the issue, decimals are accepted and ignored. The list keeps showing `92`, and the entries in `marks.json` stay the same. The price: `92.5` also finds beats with exactly 92 BPM.

**Fix** in `core/search.py`, nothing else has to change:

```python
DECIMALS = r"(?:[.,]\d+)?"  # beats are stored without them, so they do not count here either
BPM_INPUT = re.compile(rf"(\d+){DECIMALS}(?:\s*[-–—]\s*(\d+){DECIMALS})?")
```

**Tests** for `tests/test_search.py`:

```python
@pytest.mark.parametrize("first, last, expected", [
    ("92.5", "", (92, 92)), ("92,5", "", (92, 92)), ("", "92.5", (0, 92)), ("", "92,5", (0, 92)),
    ("92.5", "100", (92, 100)), ("90", "92,5", (90, 92)), ("92.5-100", "", (92, 100)),
])
def test_decimals_are_accepted(first, last, expected):
    assert parse_bpm_range(first, last) == expected


@pytest.mark.parametrize("text", ["92.", ".5", "92.5.1", "92,", ","])
def test_incomplete_decimals_are_invalid(text):
    with pytest.raises(ValueError):
        parse_bpm_input(text)


def test_beat_with_decimal_bpm_is_found_with_and_without_decimals():
    beats = make_beats("x 92.5bpm gmin", "y 93bpm gmin")
    for text in ("92", "92.5", "92,5"):
        assert found(beats, bpm=parse_bpm_input(text)) == ["x 92.5bpm gmin"]
```

**Tests** for `tests/test_marks.py` (passes before and after, it protects existing stars and tags):

```python
def test_marks_of_a_beat_with_a_decimal_bpm_keep_their_entry(marks):
    beat = make("x 92.5bpm gmin")
    store(marks, {"x|92|gmin": SAD})
    marks.carry_over([beat])
    assert marks.get(beat) == Mark(True, ("sad",))
    assert list(json.loads(marks.path.read_text(encoding="utf-8"))) == ["x|92|gmin"]
```

- [x] Tests added, the decimal cases seen failing
- [x] Fix added, all tests pass
- [x] README, table in "Searching": the `BPM` and `BPM TO` rows say that decimals such as `92.5` or `92,5` are accepted, but only the whole number counts
- [x] Commit: `accept decimal numbers in the bpm search (#17)`

---

## 4. Umlauts and accents have to be typed exactly (#19)

**Reproduce:** With `Märchen 140bpm gmin` in the list, `märchen` finds it, `marchen` and `maerchen` do not. `cafe` does not find `Café` either.

**Cause:** `normalize` (`core/text.py:4`) makes letters lower case and removes symbols, but `ä` and `a` stay different. `Query.words` and `_matches` in `core/search.py` compare with it.

**Decision:** `maerchen` finds `Märchen` too, as suggested in the issue. It works in both directions, so `märchen` also finds a file called `Marchen` or `Maerchen`.

**Fix:** Add a function only for the search and leave `normalize` alone. In `core/text.py`:

```python
UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue"})


def search_forms(text: str) -> tuple[str, str]:
    """How a name can be typed: "Märchen" as "marchen" or "maerchen". Only for the search, marks.json needs normalize."""
    name = normalize(text)
    return _without_accents(name), _without_accents(name.translate(UMLAUTS))


def _without_accents(text: str) -> str:
    return "".join(char for char in unicodedata.normalize("NFD", text) if char.isalnum())
```

In `core/search.py`, import `search_forms` as well. `Query.words` stays as it is. In `search`:

```python
words = [search_forms(word) for word in query.words]
```

In `_matches`, `words` is now a `list[tuple[str, str]]`, and the last two lines become:

```python
plain, spelled_out = search_forms(beat.name)
return all(word in plain or long_word in spelled_out for word, long_word in words)
```

**Watch out:**

- `ß` already works (`strasse` finds `Straße`) and has to stay that way.
- Letters such as `ø` and `ł` are not an `o` or `l` with an accent for Unicode, so `son` still does not find `Søn`. The issue does not ask for it.
- With 10,000 beats, one search took about 75 ms instead of 20 ms. That is fine.

**Tests** for `tests/test_search.py` (add `import unicodedata` at the top):

```python
@pytest.mark.parametrize("name, words", [
    ("Märchen 140bpm gmin", ["märchen", "marchen", "maerchen", "MÄRCHEN"]),
    ("Schöne Übung 90bpm", ["schone ubung", "schoene uebung", "schöne", "schoneubung"]),
    ("Café 100bpm", ["cafe", "café"]),
    ("Straße 90bpm", ["strasse", "straße"]),
    (unicodedata.normalize("NFD", "Märchen 140bpm"), ["marchen", "maerchen", "märchen"]),
])
def test_names_are_found_without_umlauts_and_accents(name, words):
    for word in words:
        assert found(make_beats(name, "Gameboy 160bpm bmin"), word) == [name]
```

**Tests** for `tests/test_marks.py` (passes before and after):

```python
def test_marks_of_a_beat_with_an_umlaut_keep_their_entry(marks):
    beat = make("Märchen 140bpm gmin")
    store(marks, {"märchen|140|gmin": SAD})
    marks.carry_over([beat])
    assert marks.get(beat) == Mark(True, ("sad",))
    assert list(json.loads(marks.path.read_text(encoding="utf-8"))) == ["märchen|140|gmin"]
```

**Tests** for `tests/test_scanner.py` (passes before and after):

```python
def test_excluded_folders_still_tell_umlauts_apart():
    assert is_excluded("Märchen", ["märchen"])
    assert not is_excluded("Märchen", ["Marchen"])
```

- [x] Tests added, the search cases seen failing
- [x] Fix added, all tests pass
- [x] README, table in "Searching": the `Name` row says that umlauts and accents do not matter, so `marchen` and `maerchen` both find `Märchen`
- [x] Commit: `find names with umlauts and accents when typed without them (#19)`

---

## Finally

- [x] The whole test suite passes on Windows
- [ ] `build_windows.bat` works, and all four bugs are gone in `dist\Beatfinder.exe`
- [ ] Each issue has its checklist ticked and a comment with its commit, as in #18, and is closed
