# Beatfinder – Umsetzungsplan

> **Für Claude Code:** Arbeite die Aufgaben der Reihe nach ab und hake die Schritte (`- [ ]`) ab. Falls die Superpowers-Skills installiert sind, nutze `superpowers:executing-plans`. Die meisten Dateinamen in den Tests stammen vom echten USB-Stick, die Muster wurden daran geprüft.

**Ziel:** Ein kleines Windows-Programm, das direkt oben auf dem USB-Stick liegt und Beats nach Dateiname, BPM und/oder Key findet, sie vorspielt und im Explorer zeigt.

**Aufbau:** Beim Start liest das Programm `config.json`, durchsucht die eingestellten Ordner einmal im Hintergrund und hält die Liste im Speicher. Gefiltert wird danach nur noch in dieser Liste, deshalb kommen die Treffer sofort. Suchlogik und Oberfläche sind getrennt, damit sich die Logik ohne Fenster testen lässt.

**Technik:** Python 3.11+, tkinter/ttk, `pygame-ce` (2.5.9, nur für die Vorschau), `pytest`, `pyinstaller` für die fertige `.exe`.

---

## 1. Was das Tool können soll

**Suchen**
- Drei Felder: **Name**, **BPM**, **Key**. Alle sind optional, aber mindestens eines muss ausgefüllt sein. Mehrere ausgefüllte Felder gelten gemeinsam (UND).
- **Name:** Ein Teil reicht. `was` findet `was geht 140bpm gmin.mp3`. Groß/klein, Leerzeichen und Sonderzeichen sind egal, `wasgeht` findet den Beat also auch. Mehrere Wörter müssen alle vorkommen, die Reihenfolge ist egal.
- **BPM:** ein Feld, entweder `140` (genau) oder `130-150` (Range, Grenzen zählen mit).
- **Key:** Auswahlliste mit den 24 Tonarten und einem leeren Eintrag.

**Auswählen**
- Trefferliste mit Name, BPM, Key und Ordner.
- Vorschau direkt im Programm: durchklicken, anhören, stoppen.
- Doppelklick, Enter oder Button öffnet den Explorer mit markierter Datei.

**Einstellen über `config.json`**
- In welchen Ordnern gesucht wird.
- Welche Unterordner übersprungen werden, egal wie tief sie liegen. Kleine Unterschiede in der Schreibweise sind egal. Ein `*` am Ende heißt „fängt so an“.

**Automatisch ausgeblendet**
- YouTube-Shorts: Dateien mit `SHORT` in Großbuchstaben als eigenem Wort (`Destiny_SHORT.mp3`). `short`, `Short` und `SHORTY` bleiben.
- Doppelte Dateinamen: Jeder Name erscheint nur einmal, verglichen ohne Endung und ohne Groß/klein, über alle Suchordner. Das Format, das in `extensions` zuerst steht, gewinnt, bei gleichem Format der alphabetisch erste Pfad.

**Nicht Teil davon:** BPM/Key aus dem Audio berechnen, Dateien umbenennen, verschieben oder löschen, FLP-Dateien durchsuchen, Musik erzeugen.

## 2. So sieht der Stick wirklich aus

Oben liegen `Analyse, Assets, Beat Battles, Beats, Collabs, Loops, Public, Rapping`. In `Beats` liegen `.SCRAPBOOK, .SPEEDRUN, Akai Beats, FL 25 Beats, FL 25.2 Beats, Type Beats`.

- Das Muster ist fast immer `<Name> <BPM>bpm <Key>[ _2][ v3][ Zusatz].mp3`, in einem Projektordner mit demselben Namen. Beispiel: `FL 25.2 Beats/Gameboy 160bpm bmin/Gameboy 160bpm bmin_4.mp3`.
- **`FL 25 Beats` und `FL 25.2 Beats` sind zwei verschiedene Ordner.** Nur der erste ist ausgeschlossen. Ein Ähnlichkeitsvergleich (z. B. `difflib`) würde beide treffen und die meisten aktuellen Beats verstecken. Deshalb gilt die Regel aus Aufgabe 1 und nichts Unschärferes.
- FL Studio legt in Projekten Ordner wie `Backup`, `Audio`, `Samples` und `!STEMS` an. Darin liegen Hunderte Aufnahmen und Einzelspuren, aber keine fertigen Beats. Sie stehen deshalb ab Werk mit in der Ausschlussliste.
- Stem-Ordner heißen oft `!STEMS LONG GONE` oder `!STEM`. Dafür gibt es den Eintrag `Stem*`. Einträge ohne `*` gelten weiter nur exakt.
- `Mixing` und `Recorded` in `Public` enthalten Vocals und Masterings, keine Beats, und sind deshalb ausgeschlossen.
- 12 Beats liegen als mp3 und wav im selben Ordner. Angezeigt wird nur die mp3.
- Abweichungen, die vorkommen: `orchestral try fmin 123bpm` (Reihenfolge), `a#m` statt `a#min`, `140bpmm`, `153bbpm`, `unknown key`, gar keine Angaben (`Euro Million.mp3`).

## 3. Verbindliche Vorgaben

- Das Tool **liest nur**. Es ändert, verschiebt und löscht nichts in den Beat-Ordnern.
- Alle Pfade sind relativ zum Ordner, in dem das Programm liegt. Der Laufwerksbuchstabe darf sich ändern.
- `config.json` liegt immer neben der `.exe` bzw. neben `main.py`, auch wenn `--root` angegeben ist.
- Auf dem Stick liegen am Ende nur `Beatfinder.exe` und `config.json`, beide ganz oben.
- Oberfläche auf Deutsch, Code und Bezeichner auf Englisch, keine unnötigen Kommentare.
- Audioformate: `mp3, wav, flac, ogg`.
- Keys werden immer als `f#min` / `cmaj` gespeichert und angezeigt, mit Kreuzen statt b (`bbmin` wird `a#min`).
- Während gescannt wird, bleibt das Fenster bedienbar.

## 4. Gewählter Weg

| Weg | Vorteil | Nachteil |
|---|---|---|
| **Python + tkinter, als `.exe` gebaut (gewählt)** | Doppelklick am Stick reicht, läuft auch auf PCs ohne Python | Startet vom Stick ein paar Sekunden langsamer, Virenscanner können bei neuen `.exe` nachfragen |
| Nur Python-Dateien am Stick | Kein Bauen nötig | Jeder PC braucht Python und `pygame-ce` |
| Lokale Webseite im Browser | Frei gestaltbar | Mehr Teile, Explorer-Öffnen nur über einen Server |

## 5. Dateien

```
beatfinder/                 (Projektordner am PC, nicht am Stick)
  main.py                   Start, --root, Fenster öffnen
  config.json               Standardeinstellungen
  core/
    text.py                 normalize()
    config.py               config.json laden und prüfen
    parser.py               BPM und Key aus Namen lesen
    scanner.py              Ordner durchsuchen
    search.py               Eingaben prüfen und filtern
    preview.py              Vorspielen
    explorer.py             Explorer öffnen
    app.py                  Oberfläche
  tests/                    test_text.py, test_config.py, test_parser.py,
                            test_scanner.py, test_search.py, test_explorer.py
  setup_windows.bat         Abhängigkeiten installieren
  build_windows.bat         Beatfinder.exe bauen
  README.md
```

`config.json` ab Werk:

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

## 6. Worauf beim Prüfen besonders zu achten ist

1. `config.json` wurde mit dem Windows-Editor gespeichert (BOM) oder hat einen Tippfehler: BOM wird akzeptiert, bei einem Fehler nennt eine Meldung die Zeile. Die Datei wird nie überschrieben. → Aufgabe 1
2. Ein Suchordner fehlt: Der Rest wird trotzdem durchsucht, die Statuszeile nennt den fehlenden Ordner. → Aufgabe 3
3. Deutsche Wörter sehen wie Keys aus (`am meer`): Sie zählen nicht als A-Moll. → Aufgabe 2
4. Die Vorschau hält eine Datei offen, sodass sich der Stick nicht auswerfen lässt: Beim Stoppen und Schließen wird die Datei freigegeben. → Aufgabe 5
5. Pfade mit Leerzeichen, Komma, Apostroph oder Umlaut (`pi'erre type beat`, `märchenkönig`): Explorer und Vorschau funktionieren trotzdem. → Aufgaben 5 und 6

---

## Aufgabe 1: Projekt, Schreibweisen-Regel und Config

**Dateien:** `core/text.py`, `core/config.py`, `config.json`, `setup_windows.bat`, `tests/test_text.py`, `tests/test_config.py`

**Stellt bereit:**
- `normalize(text: str) -> str`
- `@dataclass(frozen=True) Config(search_folders: list[str], exclude_folders: list[str], extensions: list[str])`
- `load_config(path: Path) -> Config`, wirft `ConfigError(str)` mit deutscher Meldung

`normalize`: Unicode NFC, `casefold()`, danach nur Zeichen mit `isalnum()` behalten. Zwei Ordnernamen gelten als gleich, wenn ihre normalisierten Formen **exakt gleich** sind. Einzige Ausnahme: Ein Ausschluss-Eintrag mit `*` am Ende trifft alle Ordner, deren normalisierter Name so anfängt. Einträge, von denen nach `normalize` nichts übrig bleibt (`*`, `!!!`), werden ignoriert.

- [ ] **Tests schreiben**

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

  Für `load_config` mit `tmp_path`:
  - `test_accepts_utf8_bom`: Datei mit `utf-8-sig` geschrieben, lädt normal.
  - `test_missing_file_creates_default`: Datei entsteht mit den Werten aus Abschnitt 5.
  - `test_broken_json_names_line_and_keeps_file`: `ConfigError` enthält `Zeile 3`, Dateiinhalt danach unverändert.
  - `test_missing_key_uses_default`: Nur `search_folders` angegeben, der Rest kommt aus den Standardwerten.
- [ ] **Tests laufen lassen:** `python -m pytest tests/test_text.py tests/test_config.py -v` → schlägt fehl
- [ ] **Umsetzen**, `setup_windows.bat` installiert `pygame-ce==2.5.9 pytest pyinstaller`
- [ ] **Tests laufen lassen** → alle grün
- [ ] **Commit:** `add config loading and folder name normalization`

## Aufgabe 2: BPM und Key aus dem Namen lesen

**Dateien:** `core/parser.py`, `tests/test_parser.py`

**Nutzt:** `normalize`
**Stellt bereit:**
- `KEYS: list[str]` (24 Einträge, `cmin … bmin`, `cmaj … bmaj`, nur mit `#`)
- `parse_name(stem: str) -> tuple[int | None, str | None]`
- `parse_beat(stem: str, folder_name: str) -> tuple[int | None, str | None]`

Diese Muster sind an den echten Dateinamen getestet, bitte so übernehmen (alle mit `re.IGNORECASE`):

```python
BPM = r"(?<![\d.,])(\d{2,3})(?:[.,]\d+)?\s*b+pm"
KEY = r"(?<![a-z0-9#])([a-g])(#|b)?\s?(minor|major|min|maj)(?![a-z])"
SHORT_MINOR = r"b+pm+[\s_]+([a-g])(#|b)?m(?![a-z])"   # nur falls KEY nichts findet
```

Danach b-Vorzeichen umrechnen: `db→c#, eb→d#, gb→f#, ab→g#, bb→a#, cb→b, fb→e, e#→f, b#→c`.

**Ordnername als Ersatz (`parse_beat`):** Fehlt BPM oder Key im Dateinamen, wird der fehlende Wert aus dem direkten Ordner genommen. Das gilt nur, wenn der Titel des Ordners (alles vor der ersten BPM- oder Key-Angabe, normalisiert, nicht leer) im normalisierten Dateinamen vorkommt. So bekommt `rappen auf perimeter.mp3` die 93 BPM seines Ordners, `Clap 7.wav` im Ordner eines Beats aber nicht. Werte im Dateinamen haben immer Vorrang.

- [ ] **Tests schreiben**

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

- [ ] **Tests laufen lassen:** `python -m pytest tests/test_parser.py -v` → schlägt fehl
- [ ] **Umsetzen**
- [ ] **Tests laufen lassen** → alle grün
- [ ] **Commit:** `parse bpm and key from beat names`

## Aufgabe 3: Ordner durchsuchen

**Dateien:** `core/scanner.py`, `tests/test_scanner.py`

**Nutzt:** `Config`, `normalize`, `parse_beat`
**Stellt bereit:**
- `@dataclass(frozen=True) Beat(path: Path, name: str, folder: str, bpm: int | None, key: str | None)`: `name` ohne Endung, `folder` relativ zum Stick
- `@dataclass(frozen=True) ScanResult(beats: list[Beat], missing_folders: list[str])`
- `scan(root: Path, config: Config) -> ScanResult`
- `is_excluded(name: str, patterns: list[str]) -> bool`
- `is_short(stem: str) -> bool`
- `remove_duplicates(beats: list[Beat], extensions: list[str]) -> list[Beat]`

Mit `os.walk` arbeiten und ausgeschlossene Ordner direkt aus `dirnames` entfernen, damit sie gar nicht erst betreten werden (allein `Backup` kommt hunderte Male vor). Die Suchordner selbst werden nie ausgeschlossen. Nicht lesbare Ordner überspringen. Ergebnis nach Name sortieren, ohne Groß/klein zu beachten.

- [ ] **Tests schreiben** (Ordner mit `tmp_path` und leeren Dateien nachbauen)
  - `test_excludes_folder_at_any_depth`: `Beats/a/b/.SCRAPBOOK/x 90bpm emin.mp3` fehlt im Ergebnis.
  - `test_fl_25_excluded_but_fl_25_2_found`: Mit `"FL25 Beats"` in der Liste fehlt `Beats/FL 25 Beats/…`, `Beats/FL 25.2 Beats/…` ist da.
  - `test_only_audio_files`: `.flp` und `.txt` fehlen, `.MP3` in Großbuchstaben ist da.
  - `test_folder_named_like_audio_file_is_not_a_beat`: Ein **Ordner** namens `bittersweet.wav` ist kein Treffer.
  - `test_missing_search_folder_is_reported`: `missing_folders == ["Collabs"]`, Beats aus den anderen Ordnern sind da.
  - `Stem*` überspringt `!STEMS LONG GONE`, `!STEM` und `stems`, aber nicht `Vocal Stems`. `*` und `!!!` schließen nichts aus.
  - `Destiny_SHORT.mp3` fehlt, `short story 90bpm.mp3` und `SHORTY 90bpm.mp3` sind da.
  - Gleicher Name als mp3 und wav ergibt einen Treffer (mp3). Steht `wav` in `extensions` vorne, gewinnt die wav. `x_2` bleibt neben `x` erhalten.
- [ ] **Tests laufen lassen:** `python -m pytest tests/test_scanner.py -v` → schlägt fehl
- [ ] **Umsetzen**
- [ ] **Tests laufen lassen** → alle grün
- [ ] **Commit:** `scan configured folders for beats`

## Aufgabe 4: Suchen und Filtern

**Dateien:** `core/search.py`, `tests/test_search.py`

**Nutzt:** `Beat`, `normalize`
**Stellt bereit:**
- `parse_bpm_input(text: str) -> tuple[int, int] | None`, wirft `ValueError` bei ungültiger Eingabe
- `@dataclass(frozen=True) Query(name: str, bpm: tuple[int, int] | None, key: str | None)` mit `is_empty -> bool`
- `search(beats: list[Beat], query: Query) -> list[Beat]`

Name: Eingabe an Leerzeichen trennen, jedes Wort normalisieren, leere Wörter weglassen. Jedes übrige Wort muss im normalisierten Dateinamen stehen. Bleibt kein Wort übrig (z. B. bei `!!!`), gilt der Name als nicht ausgefüllt. Beats ohne BPM oder Key fallen raus, sobald danach gefiltert wird.

- [ ] **Tests schreiben**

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

  Für `search`:
  - `was`, `WAS`, `wasgeht` und `geht was` finden jeweils `was geht 140bpm gmin`.
  - `pierre` findet `pi'erre type beat 165bpm fmin`.
  - BPM `(130, 150)` findet Beats mit genau 130 und 150, nicht 129 oder 151.
  - BPM und Key zusammen liefern nur Beats, auf die beides passt.
  - Ein Beat ohne BPM erscheint bei Namenssuche, aber nicht bei BPM-Suche.
  - Eine leere `Query` liefert `[]`, `Query("!!!", None, None).is_empty` ist `True`.
- [ ] **Tests laufen lassen:** `python -m pytest tests/test_search.py -v` → schlägt fehl
- [ ] **Umsetzen**
- [ ] **Tests laufen lassen** → alle grün
- [ ] **Commit:** `add beat search by name, bpm and key`

## Aufgabe 5: Vorschau und Explorer

**Dateien:** `core/preview.py`, `core/explorer.py`, `tests/test_explorer.py`

**Stellt bereit:**
- `class Preview` mit `play(path: Path) -> None`, `stop() -> None`, `is_playing -> bool`, `set_volume(value: float) -> None`, `close() -> None`. `play` wirft `PreviewError`, wenn die Datei nicht abspielbar ist oder kein Audiogerät da ist.
- `explorer_command(path: Path) -> str`, `show_in_explorer(path: Path) -> None`

`Preview` nutzt `pygame.mixer.music` und startet den Mixer erst beim ersten `play`. `stop()` und `close()` rufen auch `pygame.mixer.music.unload()` auf, damit der Stick auswerfbar bleibt.

Der Explorer braucht den Befehl als **einen String**: `explorer /select,"F:\Ordner\Datei.mp3"`. Als Liste übergeben setzt Python die Anführungszeichen falsch, sobald Leerzeichen vorkommen. Den Rückgabewert ignorieren, `explorer` meldet auch bei Erfolg `1`.

- [ ] **Test schreiben**

```python
def test_explorer_command_quotes_only_the_path():
    path = PureWindowsPath(r"F:\Beats\pi'erre, type beat\märchenkönig 140bpm fmin.mp3")
    assert explorer_command(path) == (
        'explorer /select,"F:\\Beats\\pi\'erre, type beat\\märchenkönig 140bpm fmin.mp3"'
    )
```

- [ ] **Test laufen lassen** → schlägt fehl, **umsetzen**, erneut laufen lassen → grün
- [ ] **Von Hand prüfen:** je eine mp3 und wav vom Stick abspielen und stoppen. Eine Datei mit Leerzeichen und Umlaut im Explorer zeigen, sie muss markiert sein.
- [ ] **Commit:** `add audio preview and explorer integration`

## Aufgabe 6: Oberfläche

**Dateien:** `core/app.py`, `main.py`

**Nutzt:** alles aus den Aufgaben 1–5
**Stellt bereit:** `run(root: Path, config_path: Path) -> None`

```
┌ Beatfinder ──────────────────────────────────────────────┐
│ Name [ was            ]  BPM [ 130-150 ]  Key [ gmin ▾ ] │
│                                     [Leeren] [Neu scannen]│
├──────────────────────────────────────────────────────────┤
│ Name                      BPM   Key    Ordner             │
│ was geht 140bpm gmin      140   gmin   Beats/FL 25.2 …    │
│ was geht 140bpm gmin_2    140   gmin   Beats/FL 25.2 …    │
├──────────────────────────────────────────────────────────┤
│ [▶ Anhören] [■ Stopp]  Lautstärke ──●──  [Im Explorer zeigen] │
│ 2 Treffer                                                 │
└──────────────────────────────────────────────────────────┘
```

**Verhalten**
- Die Trefferliste aktualisiert sich beim Tippen, etwa 200 ms nach der letzten Eingabe.
- Alles leer: Liste leer, Hinweis `Gib einen Namen, BPM oder Key ein.`
- BPM ungültig: Hinweis `BPM bitte als 140 oder 130-150 eingeben.`, kein Popup.
- Keine Treffer: `Kein Beat gefunden.`
- **Tasten in der Liste:** Leertaste spielt ab oder stoppt, Pfeiltasten wechseln den Beat. Läuft gerade eine Vorschau, spielt sofort der neu gewählte Beat. Enter und Doppelklick öffnen den Explorer.
- Die Leertaste gilt nur in der Liste, damit man im Namensfeld normal Leerzeichen tippen kann.
- Der Explorer öffnet sich nur auf Doppelklick, Enter oder Button, nicht schon beim Anklicken. Dabei stoppt die Vorschau.
- Scan läuft in einem Thread. Das Ergebnis kommt über eine `queue.Queue` zurück, abgefragt mit `root.after`. Der Thread fasst keine tkinter-Elemente an.
- Statuszeile während des Scans: `Suche Beats …`, danach `<Anzahl> Beats geladen`, bei fehlenden Ordnern zusätzlich `Nicht gefunden: Collabs`.
- `Neu scannen` liest auch `config.json` neu ein.
- `ConfigError` und `PreviewError` erscheinen als verständliche Meldung, das Fenster bleibt offen.
- Beim Schließen `Preview.close()` aufrufen.

**Stick-Ordner bestimmen (`main.py`):** `--root <Pfad>`, falls angegeben. Sonst als `.exe` (`sys.frozen`) der Ordner von `sys.executable`, sonst der Projektordner. `config.json` liegt immer neben dem Programm, `--root` ändert daran nichts.

- [ ] **Umsetzen**
- [ ] **Alle Tests:** `python -m pytest -v` → alle grün
- [ ] **Am echten Stick prüfen:** `python main.py --root F:\` (Laufwerk anpassen). Die `config.json` kommt dabei aus dem Projektordner, auf den Stick wird nichts geschrieben.
  - Name `gameboy` → Treffer aus `FL 25.2 Beats`, keiner aus `FL 25 Beats`
  - BPM `140-150`, Key `f#min` → unter anderem `Lay Down 143bpm f#min Premix` und `drillish 145bpm f#min`
  - Kein Treffer aus `Backup`, `Audio`, `Samples` oder `!STEMS`
  - Während der Vorschau mit den Pfeiltasten durchwechseln, danach stoppen
- [ ] **Commit:** `add beatfinder window`

## Aufgabe 7: `.exe` bauen und auf den Stick legen

**Dateien:** `build_windows.bat`, `README.md`

- [ ] **`build_windows.bat` schreiben:** `python -m PyInstaller --onefile --windowed --name Beatfinder main.py`, danach `config.json` nach `dist\` kopieren
- [ ] **Bauen** → `dist\Beatfinder.exe` und `dist\config.json` sind da
- [ ] **Nachfragen, bevor etwas auf den Stick kopiert wird.** Dann beide Dateien nach ganz oben kopieren. Eine vorhandene `config.json` nicht überschreiben.
- [ ] **Vom Stick starten:** Doppelklick auf `Beatfinder.exe`, suchen, anhören, im Explorer zeigen. Danach Programm schließen und den Stick auswerfen, das muss ohne Meldung klappen.
- [ ] **`README.md` schreiben:** Start, Suche, Tasten, `config.json` erklärt, neu bauen
- [ ] **Commit:** `add windows build and readme`

---

## Fertig, wenn

- Doppelklick auf `Beatfinder.exe` am Stick genügt, ohne Installation.
- Jede Kombination aus Name, BPM und Key funktioniert, ganz leer kommt der Hinweis.
- `FL 25 Beats` wird in jeder Schreibweise übersprungen, `FL 25.2 Beats` nicht.
- Anhören, Durchwechseln und Im-Explorer-Zeigen funktionieren mit Maus und Tastatur.
- Alle Tests sind grün und an den Beat-Dateien wurde nichts verändert.
