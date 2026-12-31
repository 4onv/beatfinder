import pytest

from core.section import fit_section


@pytest.mark.parametrize("start, end, expected", [
    (10, 17, (10, 18)),
    (10, 16.9, (10, 16)),
    (17, 10, (10, 18)),
    (10, 10.3, (10, 12)),
    (95, 100, (95, 99)),
    (99, 100, (98, 100)),
], ids=["up", "down", "swapped", "at least one bar", "only bars that fit", "moved back"])
def test_section_has_whole_bars(start, end, expected):
    assert fit_section(start, end, 100, 120) == pytest.approx(expected)  # one bar is 2 seconds


@pytest.mark.parametrize("bpm", [None, 0])
@pytest.mark.parametrize("start, end, expected", [
    (10, 17.3, (10, 17.3)),
    (10, 10.1, (10, 10.5)),
    (99.9, 100, (99.5, 100)),
], ids=["as marked", "not too short", "not too short at the end"])
def test_section_without_bpm_stays_as_marked(start, end, expected, bpm):
    assert fit_section(start, end, 100, bpm) == pytest.approx(expected)


def test_beat_shorter_than_one_bar_repeats_as_a_whole():
    assert fit_section(0.2, 1, 1.5, 120) == (0, 1.5)
