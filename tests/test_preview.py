import wave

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
