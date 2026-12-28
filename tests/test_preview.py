import subprocess
import sys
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


@pytest.mark.parametrize("seconds", [-5, 5, 99])
def test_seek_outside_the_beat_does_not_fail(preview, beat, seconds):
    preview.play(beat)
    preview.seek(seconds)
    preview.stop()
    beat.unlink()
