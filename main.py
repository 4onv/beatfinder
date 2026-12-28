import argparse
import sys
from pathlib import Path

from core.app import run


def resolve_paths(arguments: list[str]) -> tuple[Path | None, Path]:
    program = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    parser = argparse.ArgumentParser(prog="Beatfinder")
    parser.add_argument("--root", type=Path, help="search this folder instead of the one in config.json")
    return parser.parse_args(arguments).root, program / "config.json"


if __name__ == "__main__":
    run(*resolve_paths(sys.argv[1:]))
