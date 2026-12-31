# Auto-Update – Design and Plan

**Status:** decided on 2026-12-31, built on `feature/auto-update`. The tests with a USB stick and a public test repository are still open (tasks 1 and 6).
**Based on:** `main` at commit `7ec4f21`, version 1.2.1.

> **For Claude Code:** Read sections 1 to 6 first, then work through the tasks in section 7 in order and tick off the steps (`- [ ]`). Write the tests of a task before its code. Commit after each task. Work on a new branch `feature/auto-update`.

**Goal:** When you start Beatfinder, it looks for a new official release on GitHub, at most once a day. If there is one, an `Updating…` window appears, and Beatfinder restarts in the new version. Stars, tags and settings stay.

---

## 1. What it does

1. You start Beatfinder. The window opens and scans as usual, the update check never delays it.
2. If updates are allowed and there was no check today, Beatfinder asks GitHub for the latest release in the background.
3. No newer version, no internet or any error: nothing happens and nothing is shown.
4. Newer version: the `Updating…` window appears, downloads, checks the file and restarts Beatfinder.

```
┌ Updating… ──────────────────────────┐
│ Beatfinder 1.2.1 → 1.3.0            │
│ ███████████████░░░░░░░░░░  60 %     │
│ Your stars, tags and settings stay. │
│                          [Not now]  │
└─────────────────────────────────────┘
```

The text changes from `Downloading…` to `Checking the file…` to `Restarting…`. `Not now` stops the download and deletes it. The next try is on the next day.

**When you are already busy:** if a beat is playing, a ZIP is being saved or another dialog is open, the window does not appear. Instead, the header shows a button `Update to 1.3.0`, which starts the same thing on a click. While a ZIP is being saved, the button is greyed out.

### Once a day, and only when you start it

- The check happens only at the start of Beatfinder. There is no autostart, no Windows service, no scheduled task and no process that stays behind.
- A Beatfinder that is left open over midnight does not check again.
- "Once a day" means one calendar day on the clock of the PC. The date is saved **before** the request, so a failed check also counts and there is never more than one a day.
- If the date cannot be saved, for example on a write-protected stick, there is no check at all.

### Details

- `Yes` to the question in section 3 checks right away. Ticking the checkbox later counts from the next start.
- Closing the question without an answer counts as `No`, so it is asked only once.
- The question is not shown while a beat plays or a dialog is open. It is tried again after the next scan or start.
- An open `Shortcuts` window does not count as a dialog, it is made to stay open beside the list.
- If the download fails after the `Updating…` window appeared, the window says so in one sentence, and Beatfinder stays as it is.

### Not included

Beta versions, going back to an older version, updating without showing it, showing the release notes inside Beatfinder.

---

## 2. Decision: `.exe` or source code?

**Recommendation: only `Beatfinder.exe` updates itself.** The version with the project files never contacts GitHub for updates.

| | `Beatfinder.exe` | Source code |
|---|---|---|
| What gets replaced | One file | About 30 files, and old ones have to be removed |
| Python and packages | Already inside | `.venv` may have to be installed again |
| Checksum from GitHub | Yes, for every attached file | No, not for the automatic `Source code` archives |
| Risk | The old file stays as a backup until the new one runs | Could overwrite changes you are working on |
| Who uses it | Everyone else | You, and people who can use `git pull` |

- [x] **Confirmed on 2026-12-31:** only the `.exe`

If the source version should get something later, a line such as `1.3.0 is available` with a link is enough. It should not replace files.

> **Needed for this:** the releases v1.0.0 to v1.2.0 do not seem to have a `Beatfinder.exe` attached, only the source code that GitHub adds by itself. From the first version with the updater on, every release needs the `.exe` (section 6). Without it, Beatfinder finds nothing to install.

---

## 3. Privacy

- **Beatfinder asks once.** Until you say yes, nothing is sent. The question appears after the beat folder is set, not in the middle of the first start:

  > **Look for updates once a day?**
  > Beatfinder then asks GitHub for the newest version when you start it. GitHub sees your IP address, as with any website. Nothing about you or your beats is sent.
  > `[Yes]` `[No]`

- **As easy to turn off as on:** a checkbox `Look for updates once a day` in the `Shortcuts` window, next to the version. If you untick it during a check, the check stops. The `Updating…` window blocks the main window, so a download is stopped with `Not now`.
- **What GitHub receives:** the IP address and the program name `Beatfinder`. GitHub also counts how often a file was downloaded.
- **What is never sent:** user name, PC name, an ID, the installed version, file names, folders, tags, beats, error reports.
- **Where it connects:** only `api.github.com`, `github.com` and `*.githubusercontent.com`, where GitHub stores the files. No server of our own, no analytics.
- **What is saved:** the answer in `config.json`, and the date of the last check and the last installed version in `update.json`. Both stay next to the program.
- No GitHub account and no token are needed, and none may ever be built into the `.exe`.
- The README gets a short `Updates and privacy` section with these points and a link to GitHub's privacy statement.

This follows the usual idea of data protection rules such as the GDPR: ask first, send as little as possible, say what is sent. It is not legal advice.

---

## 4. Security

### Only the latest official release

The address is fixed in the code and cannot be changed in `config.json`:

```
https://api.github.com/repos/suspectedesp/beatfinder/releases/latest
```

GitHub leaves out drafts and pre-releases there. Beatfinder checks it again anyway and installs only if **all** of this is true:

- `draft` and `prerelease` are `false`
- The tag looks exactly like `v1.3.0`
- The version is higher than the installed one, compared as numbers (`1.10.0` is newer than `1.9.0`). It never goes back to an older one.
- It is not the version that `update.json` names as already installed. Otherwise a release with a forgotten version number would install itself again every day.
- Exactly one attached file is called `Beatfinder.exe`, its `state` is `uploaded` and it is at most 100 MB
- Its download address is exactly `https://github.com/suspectedesp/beatfinder/releases/download/<tag>/Beatfinder.exe`
- It has a `digest` that starts with `sha256:`, followed by 64 hex digits

If one of these is missing, there is no update. There is no "install anyway".

### Download

- HTTPS only, with normal certificate checks. They are never turned off, not even after an error.
- `curl` hands the download to Beatfinder, which writes it to `Beatfinder.exe.part` in the program folder, so that nobody can start half a file by accident.
- One redirect is allowed, and only to `*.githubusercontent.com`.
- Time limits: 10 seconds for the check, 10 minutes for the download. It stops as soon as the file is larger than announced.
- Size and SHA-256 must match what GitHub reports. The finished file is read again from the drive for this, so a bad stick is noticed too. If not, the file is deleted and never started.
- Text from GitHub is never shown or run. Only the checked version number appears in the window.
- No administrator rights are requested. If the folder is write-protected, a message links to the release page.

### What this protects against

| Danger | Protected? |
|---|---|
| Broken or incomplete download | Yes, size and SHA-256 |
| Someone changes the download on the way, such as in a public Wi-Fi | Yes, HTTPS and SHA-256 |
| A beta or an older version is installed | Yes, see the rules above |
| Someone replaces the file of a published release later | Yes, if immutable releases are turned on (section 6) |
| **Someone takes over the GitHub account** | **No.** They could publish a real release. Two-factor login is the most important protection here. |
| Malware that is already on the PC | No, it could change `Beatfinder.exe` directly |

A signature with a key that is kept outside of GitHub would also cover the account takeover. It is left out for now, because the key has to be stored safely forever, and a lost key would end all updates.

---

## 5. How it is built

### The connection: use the `curl.exe` of Windows

`Beatfinder.spec` leaves out `ssl`, `_ssl`, `_socket` and `libssl` so that the `.exe` starts faster. **`urllib` and `requests` therefore do not work in the finished `.exe`**, although they do when started with `main.py`.

| Approach | Advantage | Disadvantage |
|---|---|---|
| **`curl.exe` from Windows (recommended)** | Already part of Windows 10 (from version 1803) and 11, uses the certificates of Windows, the `.exe` stays small | Another program is started for a moment |
| Put `ssl` back into the `.exe` | Normal Python code | Larger `.exe`, slower start every time |
| Windows functions (WinHTTP) through `ctypes` | No other program | Much more code that is easy to get wrong |

Rules for calling it:

- Use the full path in the system folder from `GetSystemDirectoryW`, never just `curl`. Otherwise a wrong `curl.exe` on the stick could be started.
- Pass the arguments as a list, without `shell=True`, and with `CREATE_NO_WINDOW`.
- `--disable` comes first, so that a `.curlrc` on the PC changes nothing. Then `--silent --fail --proto =https --tlsv1.2 --user-agent Beatfinder`, plus time and size limits.
- No `--location`. Read the redirect with `--write-out "%{http_code} %{redirect_url}"`, check its host, then load it with a second call.
- Never use `--insecure` or `--ssl-no-revoke`.
- If `curl.exe` is missing, there is no update and no error message.

`hashlib.sha256` works without the left-out `_hashlib`, but check it once in the finished `.exe`.

### Replacing the program

Windows does not let a running `.exe` be overwritten, but it can be renamed:

1. `Beatfinder.exe` → `Beatfinder.old.exe`
2. `Beatfinder.exe.part` → `Beatfinder.exe`
3. If step 2 fails: rename the old file back and show a message. The old version goes on running.
4. Release the single-instance lock, start the new `Beatfinder.exe` with the same arguments (such as `--root`), then close the preview and the window and end. If the new one cannot be started, such as when Defender blocks it, rename both files back, take the lock again and show a message.
5. At its next start, Beatfinder deletes `Beatfinder.old.exe` and any leftover `.part`. If the old one is still closing, it tries again for a few seconds, then at the next start.

Three things that go wrong easily:

- **The lock:** `claim()` in `core/single.py` keeps its lock until the program ends. The new version would think that Beatfinder is already open and close again. It needs a `release()`.
- **No new imports after step 1:** the running program loads its modules from the file under its own name, and that is now another file. Import everything that is needed before, then restart at once.
- **The restart:** set the environment variable `PYINSTALLER_RESET_ENVIRONMENT=1` for the new process. Otherwise it may use the temporary folder of the old one, which is about to be deleted.

Use the real name from `sys.executable`, because someone may have renamed the file to `Beatfinder (1).exe`.

### Files

| File | Change |
|---|---|
| `core/update.py` | New: rules, check, download, SHA-256, replacing. Without tkinter, so it can be tested without a window. |
| `core/update_window.py` | New: the question and the `Updating…` window, with `new_window` and `show_centered` |
| `core/config.py` | New setting `check_for_updates`: `""` (not asked yet), `"yes"` or `"no"`. As text it fits the existing check of `load_config`. Any other value counts as `"no"`. |
| `core/single.py` | `release()` |
| `core/app.py` | Start the check in a thread, collect the result with `queue` and `after` like the scan, header button, restart in `run` |
| `core/shortcuts.py` | The checkbox |
| `.gitignore` | `update.json`, `*.exe.part`, `*.old.exe` |
| `README.md` | `Updates and privacy`, and the new files next to the program |

`update.json` is written like `marks.json` in `core/marks.py`: first to a `.tmp` file, then replaced.

```json
{ "last_check": "2027-01-02", "installed": "1.3.0" }
```

If it is missing or broken, it counts as "never checked". It is safe to delete.

---

## 6. For every release on GitHub

Once:

- [ ] Turn on two-factor login for the GitHub account
- [ ] Repository → `Settings` → `Releases` → `Enable release immutability`. Published files can then no longer be exchanged. It only applies to new releases.
- [ ] Do not rename the account or the repository afterwards. Older versions would keep asking at the old address.

Every time:

- [ ] Raise `VERSION` in `core/version.py`
- [ ] Wait for the green tests, then run `build_windows.bat`
- [ ] Start `dist\Beatfinder.exe` once and compare the version in the `Shortcuts` window
- [ ] Create the release as a **draft** with the tag `v` + `VERSION`, such as `v1.3.0`
- [ ] Attach `dist\Beatfinder.exe` under exactly this name
- [ ] Check it again, then publish it as the latest release. With immutability on, files cannot be added later.

People with 1.2.1 or older have to download the first version with the updater by hand. After that it works by itself.

---

## 7. Tasks

### Task 1: Try the risky part first

A throwaway test, because everything else depends on it. **Ask before anything is copied to the stick.**

- [x] Build a small test `.exe` with the settings of `Beatfinder.spec` that calls `curl.exe`, calculates a SHA-256, renames itself, starts the new file and ends
- [x] It works on the PC (NTFS, 2026-12-31)
- [ ] It works on a USB stick with FAT32 or exFAT. Use an **empty** stick, never the one with the beats.
- [x] Windows Defender does not block it
- [ ] If renaming does not work on the stick: stop and talk about another way, such as a small helper program

### Task 2: The rules

**Files:** `core/update.py`, `core/config.py`, `tests/test_update.py`, `tests/test_config.py`

- [x] Tests for the date: never checked, today, yesterday, a date in the future (counts as not today), broken `update.json`, folder that cannot be written to
- [x] Tests for the release: one per rule in section 4, plus `1.10.0` against `1.9.0`, the same version, an older one, broken JSON, missing fields, two files called `Beatfinder.exe`
- [x] Tests for the setting: not asked, yes, no, unknown value, a `config.json` from 1.2.1 without the setting
- [x] Implement
- [x] Commit: `decide whether a release is a valid update`

### Task 3: Check and download

**Files:** `core/update.py`, `tests/test_update.py`

- [x] Tests with a fake `curl`, never with the real internet: full path is used, no `shell=True`, redirect to another host is refused, wrong size, wrong SHA-256, cancel, timeout, no `curl.exe`
- [x] After every failure, no `.part` is left
- [x] The date is saved before the request
- [x] Implement
- [x] Commit: `download a release and check it`

### Task 4: Replace and restart

**Files:** `core/update.py`, `core/single.py`, `core/app.py`, `tests/test_update.py`, `tests/test_single.py`

- [x] Tests: both files are renamed, step 2 fails and the old file is back, `Beatfinder (1).exe`, arguments are passed on, leftovers are deleted, a locked leftover is not an error
- [x] `config.json` and `marks.json` are the same byte for byte before and after
- [x] Implement
- [x] Commit: `replace the exe and restart`

### Task 5: Windows and buttons

**Files:** `core/update_window.py`, `core/app.py`, `core/shortcuts.py`, `tests/test_app.py`, `tests/test_shortcuts.py`

- [x] Tests: no request before the question is answered, none after `No`, none with `main.py`, question appears only once and only after the beat folder is set, header button while a beat plays, no restart while a ZIP is being saved, `Not now`, checkbox in both directions
- [x] Closing Beatfinder during a download stops `curl` and deletes the `.part`
- [x] Implement
- [x] Commit: `show updates in the window`

### Task 6: README and a real update

- [x] README and `.gitignore`
- [x] All tests are green
- [x] Test the whole way on the PC with two real `.exe` files and a folder instead of GitHub: already checked today, wrong SHA-256, real update (2026-12-31)
- [ ] Test the whole way with a public test repository and two real `.exe` files, from the stick, with stars and tags. The address of the test repository must not end up in `main`.
- [ ] Pull out the stick during the download: afterwards the old version still starts
- [x] Commit: `document updates and privacy`

---

## Done when

- A double-click on an old `Beatfinder.exe` leads to the new version without any other step.
- Stars, tags and settings are unchanged.
- Nothing is sent before `Yes`, and at most one check per day after it.
- A file with a wrong SHA-256 is never started.
- Without internet, Beatfinder behaves exactly as today.

## Sources

- [GitHub: latest release, drafts and pre-releases](https://docs.github.com/en/rest/releases/releases?apiVersion=latest)
- [GitHub: SHA-256 for release files](https://github.blog/changelog/2025-06-03-releases-now-expose-digests-for-release-assets/)
- [GitHub: immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)
- [curl in Windows](https://curl.se/windows/microsoft.html)
- [PyInstaller: `PYINSTALLER_RESET_ENVIRONMENT`](https://pyinstaller.org/en/latest/advanced-topics.html)
