import array

import pytest

from core.waveform import PEAKS, fit_bars, measure


def test_loudest_part_reaches_the_top():
    samples = array.array("h", [100, -100] * PEAKS * 5 + [1000, -2000] * PEAKS * 5)
    peaks = measure(memoryview(samples))
    assert len(peaks) == PEAKS
    assert peaks[0] == pytest.approx(0.05) and peaks[-1] == 1


@pytest.mark.parametrize("samples", [[], [0], [5, -5], [0] * 5000, [-32768] * 5000])
def test_unusual_beats_are_measured_without_an_error(samples):
    assert all(0 <= peak <= 1 for peak in measure(memoryview(array.array("h", samples))))


def test_bars_keep_the_loudest_peak():
    assert fit_bars([0.1, 0.5, 0.2, 0.3], 2) == [0.5, 0.3]


def test_more_bars_than_peaks():
    assert fit_bars([0.1, 0.5], 4) == [0.1, 0.1, 0.5, 0.5]


def test_without_peaks_the_bars_are_flat():
    assert fit_bars([], 3) == [0, 0, 0]
