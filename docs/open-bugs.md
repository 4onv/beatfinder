# Open Bugs

**As of:** 2026-12-30, commit `4b192d9`. No bug is open. All issues on GitHub are closed.

The last four are fixed, but not yet checked in a new `Beatfinder.exe`:

| Issue | Bug | Commit |
|---|---|---|
| [#15](https://github.com/suspectedesp/beatfinder/issues/15) | Mouse wheel over a closed dropdown changes the key or tag filter | `e06cfba` |
| [#16](https://github.com/suspectedesp/beatfinder/issues/16) | Three quick clicks on a beat open Explorer twice | `5c77865` |
| [#17](https://github.com/suspectedesp/beatfinder/issues/17) | BPM search rejects `92.5` and `92,5` | `4e86535` |
| [#19](https://github.com/suspectedesp/beatfinder/issues/19) | `marchen` does not find `Märchen` | `b557f77` |

## Still to check on Windows

- [ ] `build_windows.bat` works

Then in the new `dist\Beatfinder.exe`:

- [ ] #15: the wheel over both closed dropdowns does nothing, and an opened key list still scrolls
- [ ] #16: a triple-click opens one Explorer window
- [ ] #17: `92.5` and `92,5` find beats with 92 BPM
- [ ] #19: `marchen` and `maerchen` find `Märchen`

## Good to know for later changes

- **Never change `normalize` or what `parse_name` returns** without carrying over the old entries. Both are part of the entries in `marks.json` (`märchen|140|gmin`, `x|92|gmin`), so stars and tags would be lost. `normalize` also decides which folders `exclude_folders` skips.
- **Known test problem:** `test_autoplay_skips_the_versions_of_a_closed_group` can fail, depending on whether the test window gets the keyboard focus. With the focus, a beat is selected. If a rescan then makes it an older version, its group opens so that the selection stays visible.
