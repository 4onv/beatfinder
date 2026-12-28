import unicodedata

import pytest

from core.text import normalize


@pytest.mark.parametrize("name", ["FL25 Beats", "FL 25 Beats", "fl25beats", "FL_25-BEATS", "Fl 25  beats"])
def test_spelling_variants_are_equal(name):
    assert normalize(name) == "fl25beats"


def test_fl_25_2_is_a_different_folder():
    assert normalize("FL 25.2 Beats") != normalize("FL25 Beats")


def test_leading_symbols_are_ignored():
    assert normalize(".SCRAPBOOK") == normalize("scrapbook")
    assert normalize("!STEMS") == normalize("Stems")


def test_decomposed_umlaut_equals_composed():
    assert normalize(unicodedata.normalize("NFD", "märchen")) == "märchen"
