BEATS_PER_BAR = 4
SHORTEST = 0.5  # seconds, without a BPM. A shorter section would only buzz.


def fit_section(start: float, end: float, duration: float, bpm: int | None) -> tuple[float, float]:
    """The part of a beat to repeat, in seconds. Whole bars stay in time wherever the section starts."""
    start, end = max(0.0, min(start, end)), min(duration, max(start, end))
    bar = BEATS_PER_BAR * 60 / bpm if bpm else 0
    shortest = bar or SHORTEST
    if shortest >= duration:
        return 0, duration
    start = min(start, duration - shortest)
    if not bar:
        return start, max(end, start + shortest)
    bars = max(1, round((end - start) / bar))
    while bars > 1 and start + bars * bar > duration:
        bars -= 1
    return start, start + bars * bar
