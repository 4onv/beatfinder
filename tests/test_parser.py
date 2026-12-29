import pytest

from core.parser import KEYS, parse_beat, parse_name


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
    ("x 140bpm - f#m", (140, "f#min")),
    ("x (140bpm, f#m)", (140, "f#min")),
    ("x 140bpm f#_min", (140, "f#min")),
    ("fm 140bpm", (140, "fmin")),
    ("x (Bbm - 92.5 BPM)", (92, "a#min")),
    ("night in a major city 140bpm fmin", (140, "fmin")),
    ("night in a major city fmin 140bpm", (140, "fmin")),
    ("night in a major city 140bpm f#m", (140, "f#min")),
    ("night in a major city 140bpm", (140, None)),
    ("wait a min 140bpm fmin", (140, "fmin")),
    ("x 140bpm a minor premix", (140, "amin")),
    ("x a minor 140bpm", (140, "amin")),
    ("x a minor_2", (None, "amin")),
    ("raf am 140bpm f#m", (140, "f#min")),
    ("here i am 140bpm", (140, None)),
    ("I_am_140bpm", (140, None)),
    ("part i em 140bpm", (140, "emin")),
    ("x am 140bpm", (140, "amin")),
    ("dream 140bpm", (140, None)),
])
def test_parse_name(stem, expected):
    assert parse_name(stem) == expected


@pytest.mark.parametrize("stem, folder, expected", [
    ("rappen auf perimeter", "perimeter 93bpm emin", (93, "emin")),
    ("raf x galactico 80", "raf x galactico 80 bpm", (80, None)),
    ("Clap 7", "pi'erre type beat 165bpm fmin", (None, None)),
    ("ja mann 102bpm emin_2", "ja mann 102bpm cmin", (102, "emin")),
    ("Clap 7", "165bpm fmin", (None, None)),
])
def test_parse_beat(stem, folder, expected):
    assert parse_beat(stem, folder) == expected


def test_keys_are_24_sharp_only_names():
    assert len(set(KEYS)) == 24
    assert KEYS[0] == "cmin" and KEYS[11] == "bmin" and KEYS[12] == "cmaj" and KEYS[23] == "bmaj"


@pytest.mark.parametrize("note", ["db", "eb", "gb", "ab", "bb", "cb", "fb", "e#", "b#", "c", "f#"])
def test_every_parsed_key_is_in_keys(note):
    assert parse_name(f"x 90bpm {note}min")[1] in KEYS
