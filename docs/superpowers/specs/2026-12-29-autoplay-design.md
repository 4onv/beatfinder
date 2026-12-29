# Autoplay

**Goal:** listen through the list without a hand on the keyboard. When a beat ends by itself, the next one is selected and played.

**Approaches**
- **Continue in `_watch_preview` (chosen):** the only place that notices a natural end. Space, the button and Explorer call `stop()` directly, so they can never start another beat.
- End event from the player: needs threading or events, for no benefit.
- Playlist built in advance: goes stale with every search or sort.

**Design**
- An `Autoplay` switch next to the volume. Like the volume it is not remembered, so it is off at every start. After a click on it, space still plays and stops.
- "Next" is the row below the playing one, as the list is shown. Older versions count only while their group is open.
- If a search has hidden the playing beat, the preview stops. It also stops after the last beat.
- Files that cannot be played are skipped, without a message and without being selected. If none of the rest can be played, the preview stops and the selection stays.
- After `Random beat`, autoplay continues down the list.
- Space or the button in the moment a beat ends (up to 0.1 s) stops. Before, it started the same beat again.
