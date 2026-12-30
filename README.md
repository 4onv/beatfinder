# Beatfinder

Finds beats in a folder or on a USB stick by name, BPM and key, plays them and shows them in Explorer. You can mark beats with a star and tags. The program only reads your beats, it never changes them.

## Getting started

You need Windows 10 or 11.

**With `Beatfinder.exe`:** put it in any folder you like, for example on your USB stick, and double-click it. Nothing has to be installed. Windows may ask once whether you want to run a new `.exe`.

**With the project files:** download the project (on GitHub: `Code` → `Download ZIP`), extract the ZIP and double-click `start_windows.bat`. The first start sets everything up and needs the internet. If Python is missing, it offers to install it.

On the first start, Beatfinder asks where your beats are. Choose a folder or a whole USB stick, and that is all.

Beatfinder remembers the drive itself, not its letter. It finds your stick again even if Windows calls it `E:` today and `G:` tomorrow. If the stick is not plugged in, Beatfinder tells you. Plug it in and click `Rescan`.

To choose another folder later, click `Beat folder…` at the bottom right.

Beatfinder only runs once at a time. If you start it again, the open window comes to the front.

## Browsing

Without a search, Beatfinder shows all beats, the last changed one first. Click `NAME`, `BPM`, `KEY`, `FOLDER` or `DATE` to sort, click again to reverse the order.

**Versions** of a beat share one row, led by the newest. `+2` means there are two more: click it to open or close the group. Files belong together if title, BPM and key are the same, such as `night drive 140bpm f#min`, `night drive 140bpm f#min_2` and `night drive v3 140bpm f#min`. Files with neither BPM nor key are never grouped.

`Random beat` plays any beat from the current list.

With `Autoplay` next to the volume, the next beat in the list plays when one ends, in the order you see. It continues after a random beat too.

- Older versions are played only if their group is open.
- Files that cannot be played are skipped.
- The preview stops after the last beat, or if a search has hidden the playing beat.
- Autoplay is off each time Beatfinder starts.

## Searching

Fill in one or more fields. Several fields apply together.

| Field | Example | Meaning |
|---|---|---|
| Name | `night`, `nightdrive`, `drive night` | A part is enough. Upper/lower case, spaces, symbols, umlauts, accents and word order do not matter: `marchen` and `maerchen` both find `Märchen`. |
| BPM | `140` | Exactly this BPM, as long as `BPM TO` is empty. Decimals such as `92.5` or `92,5` are accepted, but only the whole number counts. |
| BPM TO | `130` and `150` | With both fields filled in: everything from 130 to 150, both ends included. Alone: everything up to this BPM. Decimals work as in `BPM`. |
| Key | `f#min` | Choose from the list. Flat keys are shown as sharps (`bbmin` is `a#min`). |

BPM and key come from the file name, such as `night drive 140bpm f#min.mp3`. `140 bpm`, `140-bpm`, `140_bpm`, `bpm140` and `BPM 140` work too, but a number without `bpm` does not count. If they are missing there, the folder name counts, as long as it matches the beat.

These spellings of the key are understood, in upper or lower case:

| Part | Spellings |
|---|---|
| Sharp and flat | `f#min` or `f♯min`, `bbmin` or `b♭min` |
| Minor | `f#min`, `f#minor`, `f#moll`, and `f#m` right before or after the BPM |
| Major | `cmaj`, `cmajor`, `cdur` |
| Between note and `min`, `moll`, `dur` … | nothing, a space, `-` or `_`, such as `C-Dur` |

German note names such as `cis moll`, `es dur` or `h moll` are not understood. `b moll` and `b dur` do not count as a key either, because the German B is another note than the English one.

The buttons below the fields narrow the list further: `★ Favourites`, `No BPM/key` (one of the two is missing) and `All tags`. `Clear` resets the fields and these filters.

## Stars and tags

Click `☆` to mark a favourite. Right-click a beat to choose its tags or add a new one. Stars and tags belong to the beat with all its versions, so the next version you export has them too.

They are stored in `marks.json`, next to `Beatfinder.exe` (or next to `main.py`):

- Keep this file when you move or update Beatfinder.
- `Beatfinder.exe` and `main.py` each use the file next to them. Stars set in one do not appear in the other.
- You can rename, move or convert marked beats. After a new title, BPM or key, click `Rescan` or restart, and the star and tags are there again. If you rename only one of several versions, both beats have them.
- Beatfinder recognizes a renamed beat by its content. This does not work if you also export it again, edit it (including its MP3 tags) or move it to another drive before the next scan, or if several new files have the same content.
- A copy with another name gets no star or tags while the original is still there. If a beat is missing, for example because the stick is not plugged in, Beatfinder keeps its star and tags.
- Beats marked with an older version of Beatfinder have to be found by one scan before you rename them.

## Keys in the result list

| Key | Effect |
|---|---|
| Space | Play / stop |
| Up / down | Change the beat, a running preview follows |
| Right / left | Open / close the versions |
| `F` | Set or remove the star |
| `T` | Choose tags |
| `R` | Play a random beat |
| Enter or double-click | Show in Explorer |
| Ctrl+C | Copy the file, to paste it with Ctrl+V into Explorer, Discord or a mail |

Up and down also work after you click a button or type in a search field, without clicking the list again. `Ctrl+C` copies the selected beat, for a closed group that is the newest version. In a search field it copies the selected text instead. `R` works without selecting a beat first, except while the cursor is in a search field, where it types the letter.

You can also drag a beat out of the list with the mouse and drop it into Explorer, Discord or another program. This always copies the file, your beat stays where it is.

The bar at the bottom shows how far the beat has played. Click it to jump to a position, or drag it.

## What is not shown

- Folders from `exclude_folders`
- YouTube Shorts, which are files with `SHORT` in capital letters at the end of the name (`Destiny_SHORT.mp3`). A version number may follow (`Destiny_SHORT_2.mp3`). Anywhere else `SHORT` is part of the title, so `LIFE IS SHORT 140bpm gmin.mp3` is listed.
- Duplicate file names: each name is listed only once, with its newest file, no matter which folder it is in. If a beat exists as mp3 and wav, the mp3 is listed, unless it is more than 10 minutes older than the wav.

If Windows cannot read a folder, for example because the USB stick is damaged or access is denied, Beatfinder still lists all other beats. The top right then says how many folders could not be read, and `Show folders` lists them. If the whole stick disappears during the search, Beatfinder tells you instead of showing half a list.

## Settings in `config.json`

You do not have to change anything here. Beatfinder creates the file on the first start, next to `Beatfinder.exe` (or next to `main.py`). To go back to the default settings, delete it. After a change, click `Rescan`.

| Setting | Default | Meaning |
|---|---|---|
| `beats_folder`, `beats_drive` | empty | Where your beats are. The `Beat folder…` button sets both. If you change `beats_folder` by hand, set `beats_drive` to `""` and write the path with `/`, such as `D:/Music`. |
| `search_folders` | `[]` | Search only these folders inside the beat folder, such as `["Beats", "Collabs"]`. Empty means everything. |
| `exclude_folders` | `Backup`, `Samples`, `Stem*`, `Vocal Stems`, `Recorded` | Subfolders to skip, no matter how deep. Case, spaces and symbols do not matter: `FL25 Beats` matches `FL 25 Beats`, but not `FL 25.2 Beats`. With `*` at the end, the beginning counts: `Stem*` also matches `!STEMS OLD`. |
| `extensions` | `mp3`, `wav`, `flac`, `ogg` | File types. If files with the same name were changed at most 10 minutes apart, the first type in the list wins. Otherwise the newest file wins. |

If `Beatfinder.exe` lies right next to one of the `search_folders`, it searches there without asking.

## Development

Needs Python 3.11 or newer.

```
setup_windows.bat                                             Create .venv and install what Beatfinder needs
.venv\Scripts\python -m pip install -r requirements-dev.txt   Also install the test and build tools
.venv\Scripts\python -m pytest                                Run the tests
.venv\Scripts\python main.py --root E:\Beats                  Search another folder without changing config.json
build_windows.bat                                             Build dist\Beatfinder.exe
```
