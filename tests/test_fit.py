import pytest

from core.fit import Fitter


@pytest.mark.parametrize("text, width, expected", [
    ("abcdef", 60, "abcdef"),
    ("abcdef", 40, "abc…"),
    ("ab cd", 40, "ab…"),
    ("abc", 5, "…"),
    ("", 40, ""),
    ("", -8, ""),
])
def test_text_that_does_not_fit_ends_with_dots(text, width, expected):
    assert Fitter(lambda char: 10).fit(text, width) == expected


def test_wide_characters_need_more_room():
    fitter = Fitter({"i": 5, "m": 15, "…": 10}.get)
    assert fitter.fit("iiii", 20) == "iiii"
    assert fitter.fit("mmmm", 40) == "mm…"


def test_every_character_is_measured_only_once():
    measured = []
    fitter = Fitter(lambda char: measured.append(char) or 10)
    for _ in range(2):
        assert fitter.fit("aabb", 40) == "aabb"
    assert measured == ["a", "b"]
