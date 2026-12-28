import json
from dataclasses import asdict, dataclass
from pathlib import Path


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    search_folders: list[str]
    exclude_folders: list[str]
    extensions: list[str]


DEFAULT_CONFIG = Config(
    search_folders=["Beats", "Collabs", "Public"],
    exclude_folders=[
        ".scrapbook", ".speedrun", "Akai Beats", "FL25 Beats", "Type Beats",
        "Backup", "Audio", "Samples", "Stem*", "Vocal Stems", "Mixing", "Recorded",
    ],
    extensions=["mp3", "wav", "flac", "ogg"],
)


def load_config(path: Path) -> Config:
    defaults = asdict(DEFAULT_CONFIG)
    try:
        if not path.exists():
            path.write_text(json.dumps(defaults, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return DEFAULT_CONFIG
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        raise ConfigError(f"config.json hat einen Fehler in Zeile {error.lineno}, Spalte {error.colno}.") from error
    except UnicodeDecodeError as error:
        raise ConfigError("config.json muss als UTF-8 gespeichert sein.") from error
    except OSError as error:
        raise ConfigError(f"config.json kann nicht gelesen oder angelegt werden: {error.strerror}") from error

    if not isinstance(data, dict):
        raise ConfigError("config.json muss mit { beginnen und mit } enden.")
    values = {}
    for key, default in defaults.items():
        value = data.get(key, default)
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise ConfigError(f'"{key}" in config.json muss eine Liste von Texten sein.')
        values[key] = value
    values["extensions"] = [extension.strip().lstrip(".").lower() for extension in values["extensions"]]
    return Config(**values)
