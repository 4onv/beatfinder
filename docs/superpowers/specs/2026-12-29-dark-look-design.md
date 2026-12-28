# Dark look for Beatfinder

**Why:** the window looked like a grey file dialog, and nothing showed which beat was playing.

**Goal:** a dark window with a violet accent. Search, shortcuts, German labels and `config.json` stay the same.

**Approaches**
- **Own ttk theme (chosen):** no new dependency, so the `.exe` stays small and starts as fast as before.
- UI library such as CustomTkinter: rounded widgets for free, but a bigger `.exe`, a slower start and no table widget.
- Web view: free design, but a much bigger rewrite.

**Design**
- `core/theme.py` holds colours, fonts and widget styles. Rounded shapes are drawn at startup, so there are no image files and Tk 8.6 is enough.
- Search fields have a border that turns violet on focus.
- The list has striped rows, a hover colour, and a `▶` plus accent colour on the playing beat.
- A player bar at the bottom shows the playing beat, otherwise the selected one. One round button plays and stops, like the space bar.
- The hint text sits in the middle of the list while there are no results.
- Title bar and window icon match the theme.
