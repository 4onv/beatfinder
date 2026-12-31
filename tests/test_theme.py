import pytest

from core import theme


def contrast(one: str, other: str) -> float:
    """The WCAG contrast ratio, from 1 to 21."""
    def luminance(color: str) -> float:
        channels = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
        linear = (value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels)
        return sum(share * value for share, value in zip((0.2126, 0.7152, 0.0722), linear))

    dark, light = sorted((luminance(one), luminance(other)))
    return (light + 0.05) / (dark + 0.05)


def test_contrast():
    assert contrast("#000000", "#ffffff") == pytest.approx(21)
    assert contrast("#767676", "#ffffff") == pytest.approx(4.54, abs=0.01)


@pytest.mark.parametrize("text, backgrounds, least", [
    ("TEXT", ("BACKGROUND", "PANEL", "STRIPE", "FIELD", "HOVER", "SELECTED"), 4.5),
    ("MUTED", ("BACKGROUND", "PANEL", "STRIPE", "FIELD", "HOVER", "SELECTED"), 4.5),
    ("ACCENT_LIGHT", ("PANEL", "STRIPE", "HOVER", "SELECTED"), 4.5),
    ("DISABLED", ("BACKGROUND", "PANEL", "FIELD"), 3),
])
def test_text_is_readable_on_every_background(text, backgrounds, least):
    too_weak = {
        name: round(ratio, 2) for name in backgrounds
        if (ratio := contrast(getattr(theme, text), getattr(theme, name))) < least
    }
    assert too_weak == {}
