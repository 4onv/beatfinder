import array
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

import pytest

from core.preview import Preview, PreviewError


@pytest.fixture
def preview(monkeypatch):
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    preview = Preview()
    yield preview
    preview.close()


@pytest.fixture
def beat(tmp_path):
    path = tmp_path / "pi'erre, märchenkönig 140bpm.wav"
    with wave.open(str(path), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(44100)
        file.writeframes(bytes(44100 * 2 * 5))
    return path


class Decoder:
    """Notes which files are decoded, and can hold one up as if it was long."""

    def __init__(self, sound):
        self._sound = sound
        self.files = []
        self.started = threading.Event()
        self.go_on = threading.Event()
        self.go_on.set()

    def __call__(self, *file, **options):
        if file:
            self.files.append(file[0])
            self.started.set()
            self.go_on.wait(5)
        return self._sound(*file, **options)


@pytest.fixture
def decoder(preview, monkeypatch):
    import pygame

    decoder = Decoder(pygame.mixer.Sound)
    monkeypatch.setattr(pygame.mixer, "Sound", decoder)
    yield decoder
    decoder.go_on.set()  # the preview waits for it when it is closed


def test_plays_and_stops(preview, beat):
    assert preview.is_playing is False
    preview.play(beat)
    assert preview.is_playing is True
    preview.stop()
    assert preview.is_playing is False


def test_stop_releases_the_file(preview, beat):
    preview.play(beat)
    preview.stop()
    beat.unlink()


def test_close_releases_the_file(preview, beat):
    preview.play(beat)
    preview.close()
    beat.unlink()


def test_volume_can_be_set_before_first_play(preview, beat):
    preview.set_volume(0.25)
    preview.play(beat)
    assert preview.is_playing is True


def test_unplayable_file_raises_and_is_released(preview, tmp_path):
    path = tmp_path / "broken.mp3"
    path.write_bytes(b"not audio")
    with pytest.raises(PreviewError):
        preview.play(path)
    path.unlink()


def test_missing_file_raises(preview, tmp_path):
    with pytest.raises(PreviewError):
        preview.play(tmp_path / "gone.mp3")


def test_missing_audio_device_raises(monkeypatch, beat):
    monkeypatch.setenv("SDL_AUDIODRIVER", "does-not-exist")
    preview = Preview()
    with pytest.raises(PreviewError):
        preview.play(beat)
    preview.close()


def test_starting_the_app_does_not_load_pygame():
    code = "import sys, core.app; sys.exit('pygame' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).parent.parent).returncode == 0


def test_preload_loads_pygame_in_the_background():
    code = """
import sys, time
from core.preview import Preview
Preview().preload()
end = time.monotonic() + 10
while "pygame.mixer_music" not in sys.modules and time.monotonic() < end:
    time.sleep(0.01)
sys.exit("pygame.mixer_music" not in sys.modules)
"""
    assert subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).parent.parent).returncode == 0


def test_unused_preview_does_nothing():
    preview = Preview()
    preview.set_volume(0.5)
    preview.stop()
    preview.seek(3)
    assert preview.is_playing is False
    assert (preview.position, preview.duration) == (0, 0)
    preview.close()


def test_reports_the_length_while_playing(preview, beat):
    preview.play(beat)
    assert preview.duration == pytest.approx(5, abs=0.05)
    preview.stop()
    assert (preview.position, preview.duration) == (0, 0)


def test_seek_jumps_forwards_and_backwards(preview, beat):
    preview.play(beat)
    preview.seek(3)
    assert preview.position == pytest.approx(3, abs=0.4)
    preview.seek(1)
    assert preview.position == pytest.approx(1, abs=0.4)
    assert preview.is_playing is True


@pytest.mark.parametrize("name", ["beat.wav", "beat.WAV"])
def test_seek_in_a_wav_is_not_rounded_to_seconds(preview, counting, name):
    path = counting.rename(counting.with_name(name))
    preview.play(path)
    preview.seek(3.7)
    assert preview.position == pytest.approx(3.7, abs=0.1)
    assert heard(preview) == list(range(round(RATE * 3.7), RATE * 5))
    assert preview.is_playing is True and preview.section is None


def test_seek_in_a_wav_that_is_gone_keeps_playing(preview, beat, monkeypatch):
    preview.play(beat)
    monkeypatch.setattr(preview, "_path", beat.with_name("gone.wav"))
    preview.seek(3.7)
    assert preview.is_playing is True
    assert preview.position == pytest.approx(3, abs=0.4)


@pytest.mark.parametrize("seconds", [-5, 5, 99])
def test_seek_outside_the_beat_does_not_fail(preview, beat, seconds):
    preview.play(beat)
    preview.seek(seconds)
    preview.stop()
    beat.unlink()


RATE = 44100


@pytest.fixture
def counting(tmp_path):
    """5 seconds in which the samples count up, so that every part of the beat can be recognized."""
    path = tmp_path / "counting 120bpm.wav"
    samples = array.array("h", (value for frame in range(RATE * 5) for value in (frame % 30000, frame // 30000)))
    with wave.open(str(path), "wb") as file:
        file.setnchannels(2)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(samples.tobytes())
    return path


def heard(preview):
    """The frames that are played, as numbers from the start of the beat."""
    samples = array.array("h", preview._mixer.Channel(0).get_sound().get_raw())
    return [low + high * 30000 for low, high in zip(samples[::2], samples[1::2])]


def test_section_repeats(preview, beat):
    preview.play(beat)
    preview.loop(beat, 1, 1.5)
    assert preview.position == pytest.approx(1, abs=0.1)
    time.sleep(0.8)
    assert preview.is_playing is True
    assert preview.section == (1, 1.5)
    assert 1 <= preview.position <= 1.5
    assert preview.duration == pytest.approx(5, abs=0.05)


def test_section_is_cut_exactly(preview, counting):
    preview.play(counting)
    preview.loop(counting, 1, 1.5)
    assert heard(preview) == list(range(RATE, RATE * 3 // 2))


def test_jump_inside_the_section_stays_in_it(preview, counting):
    preview.play(counting)
    preview.loop(counting, 1, 1.5)
    preview.seek(1.2)
    assert preview.section == (1, 1.5)
    assert preview.position == pytest.approx(1.2, abs=0.1)
    middle = round(RATE * 1.2)
    assert heard(preview) == [*range(middle, RATE * 3 // 2), *range(RATE, middle)]


def test_jump_outside_the_section_ends_it(preview, counting):
    preview.play(counting)
    preview.loop(counting, 1, 1.5)
    preview.seek(3.25)
    assert preview.section is None
    assert preview.position == pytest.approx(3.25, abs=0.1)
    assert heard(preview) == list(range(round(RATE * 3.25), RATE * 5))


def test_beat_plays_on_to_its_end_after_a_section(preview, beat):
    preview.play(beat)
    preview.loop(beat, 4.3, 4.8)
    preview.unloop()
    assert preview.section is None
    assert preview.is_playing is True
    assert preview.position == pytest.approx(4.3, abs=0.1)
    time.sleep(1.2)
    assert preview.is_playing is False
    assert (preview.position, preview.duration) == (0, 0)


def test_another_section_replaces_the_first(preview, counting):
    preview.play(counting)
    preview.loop(counting, 1, 1.5)
    preview.loop(counting, 2, 3)
    assert preview.section == (2, 3)
    assert heard(preview) == list(range(RATE * 2, RATE * 3))


@pytest.mark.parametrize("seconds", [-5, 5, 99])
def test_seek_outside_the_beat_after_a_section_does_not_fail(preview, beat, seconds):
    preview.play(beat)
    preview.loop(beat, 1, 1.5)
    preview.seek(seconds)
    assert preview.section is None
    preview.stop()


def test_stop_ends_the_section_and_releases_the_file(preview, beat):
    preview.play(beat)
    preview.loop(beat, 1, 1.5)
    preview.stop()
    assert preview.section is None
    assert preview.is_playing is False
    beat.unlink()


def test_playing_again_starts_without_a_section(preview, beat):
    preview.play(beat)
    preview.loop(beat, 1, 1.5)
    preview.play(beat)
    assert preview.section is None
    assert preview.position == pytest.approx(0, abs=0.2)
    assert preview._mixer.Channel(0).get_busy() is False


def test_section_that_cannot_be_loaded_leaves_the_beat_playing(preview, beat):
    preview.play(beat)
    with pytest.raises(PreviewError):
        preview.loop(beat.with_name("gone.wav"), 1, 1.5)
    assert preview.section is None
    assert preview.is_playing is True


def test_volume_applies_to_a_section(preview, beat):
    preview.set_volume(0.5)
    preview.play(beat)
    preview.loop(beat, 1, 1.5)
    channel = preview._mixer.Channel(0)
    assert channel.get_volume() == pytest.approx(0.5, abs=0.01)
    preview.set_volume(0.25)
    assert channel.get_volume() == pytest.approx(0.25, abs=0.01)
    preview.seek(3)
    assert channel.get_volume() == pytest.approx(0.25, abs=0.01)


def test_section_starts_a_beat_that_is_not_playing(preview, counting):
    preview.loop(counting, 1, 1.5)
    assert preview.is_playing is True
    assert preview.section == (1, 1.5)
    assert heard(preview) == list(range(RATE, RATE * 3 // 2))


def test_beat_can_start_in_the_middle(preview, counting):
    preview.play(counting, 3.25)
    assert preview.is_playing is True and preview.section is None
    assert preview.position == pytest.approx(3.25, abs=0.1)
    assert heard(preview) == list(range(round(RATE * 3.25), RATE * 5))


def test_beat_that_cannot_start_in_the_middle_raises(preview, tmp_path):
    with pytest.raises(PreviewError):
        preview.play(tmp_path / "gone.mp3", 3)
    assert preview.is_playing is False


def test_section_of_another_beat_replaces_the_playing_one(preview, beat, counting):
    preview.play(beat)
    preview.loop(beat, 1, 1.5)
    preview.loop(counting, 1, 1.5)
    assert heard(preview) == list(range(RATE, RATE * 3 // 2))


def test_leaving_a_section_without_one_does_nothing():
    preview = Preview()
    preview.unloop()
    assert preview.section is None
    assert preview.is_playing is False


@pytest.mark.parametrize("playing", [False, True])
def test_waveform_of_a_beat(preview, counting, playing):
    if playing:
        preview.play(counting)
    waveform = preview.waveform(counting)
    assert waveform.duration == pytest.approx(5, abs=0.05)
    assert max(waveform.peaks) == 1
    assert preview.is_playing is playing
    preview.stop()
    counting.unlink()


def test_unreadable_beat_has_no_waveform(preview, tmp_path):
    broken = tmp_path / "broken.mp3"
    broken.write_bytes(b"not audio")
    assert preview.waveform(broken) is None
    assert preview.waveform(tmp_path / "gone.mp3") is None


def test_no_waveform_without_an_audio_device(monkeypatch, beat):
    monkeypatch.setenv("SDL_AUDIODRIVER", "does-not-exist")
    preview = Preview()
    assert preview.waveform(beat) is None
    preview.close()


def test_waveform_that_nobody_wants_any_more_is_not_decoded(preview, beat, decoder):
    assert preview.waveform(beat, lambda: False) is None
    assert decoder.files == []


def test_closing_does_not_decode_the_beats_that_still_wait(preview, beat, decoder):
    decoder.go_on.clear()
    threads = [threading.Thread(target=preview.waveform, args=(beat,)) for _ in range(4)]
    for thread in threads:
        thread.start()
    assert decoder.started.wait(5)
    closing = threading.Thread(target=preview.close)
    closing.start()
    time.sleep(0.1)  # until it waits as well
    decoder.go_on.set()
    for thread in [*threads, closing]:
        thread.join(5)
        assert not thread.is_alive()
    assert decoder.files == [beat]


def test_closing_waits_for_a_waveform(preview, beat):
    thread = threading.Thread(target=preview.waveform, args=(beat,))
    thread.start()
    preview.close()
    thread.join(5)
    assert not thread.is_alive()


def finish_preparing(preview, decoder):
    assert decoder.started.wait(5)
    with preview._measuring:  # the preview holds it until the beat is in memory
        pass


def test_prepared_beat_is_decoded_only_once(preview, counting, decoder):
    preview.prepare(counting)
    preview.prepare(counting)
    finish_preparing(preview, decoder)
    preview.loop(counting, 1, 1.5)
    assert heard(preview) == list(range(RATE, RATE * 3 // 2))
    preview.prepare(counting)  # already loaded
    time.sleep(0.1)
    assert decoder.files == [counting]


def test_section_waits_for_a_beat_that_is_still_being_prepared(preview, counting, decoder):
    decoder.go_on.clear()
    preview.prepare(counting)
    assert decoder.started.wait(5)
    threading.Timer(0.2, decoder.go_on.set).start()
    preview.loop(counting, 1, 1.5)
    assert preview.section == (1, 1.5) and preview.is_playing is True
    assert decoder.files == [counting]


def test_section_does_not_wait_for_a_waveform(preview, counting, decoder):
    with preview._measuring:  # as if a waveform was measured
        preview.prepare(counting)
        looping = threading.Thread(target=preview.loop, args=(counting, 1, 1.5), daemon=True)
        looping.start()
        looping.join(3)
        assert not looping.is_alive()
        assert preview.section == (1, 1.5)
    time.sleep(0.1)
    assert decoder.files == [counting]


def test_preparing_a_beat_that_is_gone_leaves_the_other_one_playing(preview, beat, tmp_path, decoder):
    preview.play(beat)
    preview.prepare(tmp_path / "gone.mp3")
    finish_preparing(preview, decoder)
    with pytest.raises(PreviewError, match="This file cannot be played:\ngone.mp3"):
        preview.loop(tmp_path / "gone.mp3", 1, 1.5)
    assert preview.is_playing is True and preview.duration == pytest.approx(5, abs=0.1)


def test_preparing_does_not_touch_what_is_playing(preview, beat, counting, decoder):
    preview.play(beat)
    before = preview.position
    preview.prepare(counting)
    finish_preparing(preview, decoder)
    time.sleep(0.2)
    assert preview.is_playing is True and preview.section is None
    assert before < preview.position < 3


def test_another_beat_than_the_prepared_one_can_be_repeated(preview, beat, counting, decoder):
    preview.prepare(beat)
    finish_preparing(preview, decoder)
    preview.loop(counting, 1, 1.5)
    assert heard(preview) == list(range(RATE, RATE * 3 // 2))


def test_stopping_forgets_the_prepared_beat(preview, counting, decoder):
    preview.prepare(counting)
    finish_preparing(preview, decoder)
    preview.stop()
    preview.loop(counting, 1, 1.5)
    assert decoder.files == [counting, counting]


def test_stopped_before_its_turn_nothing_is_prepared(preview, counting, decoder):
    with preview._measuring:
        preview.prepare(counting)
        preview.stop()
    time.sleep(0.1)
    assert decoder.files == []


def test_preparing_without_an_audio_device_raises_nothing(monkeypatch, beat):
    monkeypatch.setenv("SDL_AUDIODRIVER", "does-not-exist")
    preview = Preview()
    preview.prepare(beat)
    with pytest.raises(PreviewError, match="No audio device found."):
        preview.loop(beat, 1, 1.5)
    preview.close()
