Loop the hook while you write, work on several beats at once, open the FL Studio project of a beat and read the list more easily.

## New
- **Loop:** repeat the playing beat, or drag over the waveform with the right mouse button to repeat only a part, such as the hook. The part is rounded to whole bars.
- **Waveform:** the player shows the waveform of the playing or selected beat. Click it to play from there.
- **Autoplay:** when a beat ends, the next one in the list plays.
- **Several beats at once:** select them with Ctrl+click, Shift+click or Ctrl+A, then add stars and tags to all of them.
- **Copy, drag and ZIP:** copy beats with Ctrl+C, drag them into Explorer or Discord, or save the selected ones with `Save as ZIP…`.
- **Open FL project:** opens the newest `.flp` in the folder of the beat.
- **Hide tags:** remove beats with certain tags from the list, such as `used` or `sold`. `Random beat` skips them too.
- **All shortcuts in one window:** press `F1` or click `Shortcuts`.

## Changed
- Bigger text, clearer colours and more beats in the smallest window
- BPM and key are shown only in their own columns, no longer in the name as well. The player still shows the full name.
- Text that does not fit ends with `…`. Rest the mouse on it to see all of it.
- If nothing is found, Beatfinder lists which filters are on, and `Clear search` resets them.
- Stars and tags stay when you rename a beat. Click `Rescan` afterwards.
- If several files have the same name, the newest one is listed.
- `SHORT` hides a file only at the end of its name, so `LIFE IS SHORT 140bpm gmin.mp3` is listed now.
- `R` plays a random beat without selecting one first.

## Fixed
- More BPM and key spellings are recognized, such as `140 bpm`, `bpm140`, `C-Dur`, `f# moll` and `f♯min`
- `marchen` and `maerchen` find `Märchen`
- The BPM search accepts `92.5` and `92,5`
- Jumping in WAV files goes to the exact spot
- A failed scan ends with a message instead of hanging, and folders that could not be read are listed
- A triple-click opens Explorer only once
- The mouse wheel no longer changes a closed dropdown
- `F`, `T` and `R` do nothing while Ctrl or Alt is held

## Updating
Replace the old `Beatfinder.exe` and keep `config.json` and `marks.json` next to it. Let Beatfinder scan your beats once before you rename any that are already marked, so it can recognize them afterwards.
