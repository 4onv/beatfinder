# Loop

**Goal:** keep one beat running while writing, or repeat just the hook. Before, a beat stopped at its end or Autoplay moved on.

**Approaches**
- **Cut the hook out in memory and repeat that piece (chosen):** exact to the sample. Loading a 3-minute MP3 takes about 0.15 s, and about 30 MB while the hook repeats.
- Watch the position and jump back: the player reports its position only in steps of 0.09 s, so every repeat would stumble. In WAV files it also jumps only to full seconds.
- Marking with "Start" and "End" buttons: easier to discover, but the player has little space and the result depends on timing. Dragging with the left button would clash with jumping.

**Design**
- A `Loop` switch next to `Autoplay`. Like Autoplay it is off at every start, and space still plays and stops after a click on it. If both are on, Loop wins.
- Without a section, the whole beat repeats.
- Dragging over the progress bar with the right button marks a section, turns Loop on and repeats the section from its start. The section is highlighted.
- The length snaps to whole bars (4 beats) with the BPM of the beat, at least one bar. The start stays where it was marked. Without a BPM the section stays as dragged.
- A right click on the bar, or a left click outside the section, returns to the whole beat. A left click inside jumps within the section.
- Turning Loop off lets the beat play on from there to its end, and clears the section.
- Another beat clears the section, Loop stays on. Stopping and playing the same beat again also starts with the whole beat. Sections are not saved.

**Added later: waveform and marking without playing**
- The waveform of the beat in the player replaces the thin progress bar: the playing beat, or the selected one if nothing plays. The window is taller by its height, but never taller than the screen.
- It is measured in the background, 0.15 s after a beat is selected, so moving through the list stays fast. If a beat cannot be read, the bars are flat and there is no message.
- The loudest part of each beat reaches the top, so quiet beats are readable too.
- Dragging with the right button also works on a selected beat that does not play. The section starts at once, without the start of the beat being heard.
- A left click on a beat that does not play starts it from there, also without its start being heard.

**Fixed along the way:** clicking the progress bar of a playing WAV file jumped to the full second before. WAV files now play from memory after a jump.
