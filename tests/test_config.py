import json
from pathlib import Path

import pytest

from core.config import ConfigError, load_config

DEFAULTS = {
    "search_folders": ["Beats", "Collabs", "Public"],
    "exclude_folders": [
        ".scrapbook", ".speedrun", "Akai Beats", "FL25 Beats", "Type Beats",
        "Backup", "Audio", "Samples", "Stem*", "Vocal Stems", "Mixing", "Recorded",
    ],
    "extensions": ["mp3", "wav", "flac", "ogg"],
}


def test_accepts_utf8_bom(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"search_folders": ["Größe"]}), encoding="utf-8-sig")
    assert load_config(path).search_folders == ["Größe"]


def test_missing_file_creates_default(tmp_path):
    path = tmp_path / "config.json"
    config = load_config(path)
    assert json.loads(path.read_text(encoding="utf-8")) == DEFAULTS
    assert config.exclude_folders == DEFAULTS["exclude_folders"]


def test_shipped_config_matches_defaults():
    shipped = Path(__file__).parent.parent / "config.json"
    assert json.loads(shipped.read_text(encoding="utf-8")) == DEFAULTS


def test_broken_json_names_line_and_keeps_file(tmp_path):
    path = tmp_path / "config.json"
    broken = '{\n  "search_folders": ["Beats"],\n  "extensions" ["mp3"]\n}\n'
    path.write_text(broken, encoding="utf-8")
    with pytest.raises(ConfigError, match="Zeile 3"):
        load_config(path)
    assert path.read_text(encoding="utf-8") == broken


def test_missing_key_uses_default(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"search_folders": ["Loops"]}', encoding="utf-8")
    config = load_config(path)
    assert config.search_folders == ["Loops"]
    assert config.exclude_folders == DEFAULTS["exclude_folders"]
    assert config.extensions == DEFAULTS["extensions"]


@pytest.mark.parametrize("content", ['["Beats"]', '{"search_folders": "Beats"}', '{"extensions": [1]}'])
def test_wrong_structure_is_a_config_error(tmp_path, content):
    path = tmp_path / "config.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(path)


def test_non_utf8_file_is_a_config_error(tmp_path):
    path = tmp_path / "config.json"
    path.write_bytes('{"search_folders": ["Größe"]}'.encode("latin-1"))
    with pytest.raises(ConfigError):
        load_config(path)


def test_extensions_accept_dot_and_uppercase(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"extensions": [".MP3", "wav"]}', encoding="utf-8")
    assert load_config(path).extensions == ["mp3", "wav"]
