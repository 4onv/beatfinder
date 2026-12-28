import argparse
import sys
from pathlib import Path

from core.app import run


def resolve_paths(arguments: list[str]) -> tuple[Path, Path]:
    program = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    parser = argparse.ArgumentParser(prog="Beatfinder")
    parser.add_argument("--root", type=Path, default=program)
    return parser.parse_args(arguments).root, program / "config.json"


if __name__ == "__main__":
    run(*resolve_paths(sys.argv[1:]))
