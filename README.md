# Beatfinder

Findet Beats auf dem USB-Stick nach Name, BPM und Key, spielt sie vor und zeigt sie im Explorer. Das Programm liest nur, an den Beats wird nichts verändert.

## Starten

`Beatfinder.exe` und `config.json` liegen zusammen ganz oben auf dem Stick. Doppelklick auf `Beatfinder.exe` genügt. Der erste Start vom Stick dauert ein paar Sekunden, Windows kann bei einer neuen `.exe` einmal nachfragen.

## Suchen

Mindestens ein Feld ausfüllen. Mehrere Felder gelten gemeinsam.

| Feld | Beispiel | Bedeutung |
|---|---|---|
| Name | `was`, `wasgeht`, `geht was` | Ein Teil reicht. Groß/klein, Leerzeichen, Sonderzeichen und Reihenfolge sind egal. |
| BPM | `140` oder `130-150` | Genau oder von–bis, Grenzen zählen mit. |
| Key | `f#min` | Aus der Liste wählen. b-Tonarten stehen als Kreuz da (`bbmin` ist `a#min`). |

BPM und Key kommen aus dem Dateinamen. Fehlen sie dort, zählt der Name des Ordners, wenn er zum Beat passt.

## Tasten in der Trefferliste

| Taste | Wirkung |
|---|---|
| Leertaste | Anhören / Stopp |
| Pfeiltasten | Beat wechseln, eine laufende Vorschau springt mit |
| Enter oder Doppelklick | Im Explorer zeigen |

Der Balken unten zeigt, wie weit der Beat ist. Ein Klick darauf springt an die Stelle, Ziehen geht auch.

## Was nicht angezeigt wird

- Ordner aus `exclude_folders`
- YouTube-Shorts, also Dateien mit `SHORT` in Großbuchstaben (`Destiny_SHORT.mp3`)
- Doppelte Dateinamen: Gibt es einen Beat als mp3 und wav, erscheint nur die mp3. Die wav liegt im selben Ordner daneben. Derselbe Name in zwei Ordnern erscheint ebenfalls nur einmal.

## `config.json`

Liegt immer neben `Beatfinder.exe` (oder neben `main.py`). Fehlt sie, wird sie neu angelegt. Nach einer Änderung im Programm auf `Neu scannen` klicken.

- `search_folders`: Ordner, in denen gesucht wird, vom Stick aus gesehen.
- `exclude_folders`: Unterordner, die übersprungen werden, egal wie tief. Groß/klein, Leer- und Sonderzeichen sind egal: `FL25 Beats` trifft `FL 25 Beats`, aber nicht `FL 25.2 Beats`. Mit `*` am Ende zählt der Anfang: `Stem*` trifft auch `!STEMS LONG GONE`.
- `extensions`: Dateitypen. Der erste in der Liste gewinnt bei doppelten Namen.

## Entwickeln

Braucht Python 3.11 oder neuer.

```
setup_windows.bat                  Abhängigkeiten installieren
python -m pytest                   Tests
python main.py --root F:\          Mit dem Stick starten, ohne etwas darauf zu kopieren
build_windows.bat                  dist\Beatfinder.exe bauen
```
