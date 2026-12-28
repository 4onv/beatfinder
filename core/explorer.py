import subprocess
from pathlib import PurePath


def explorer_command(path: PurePath) -> str:
    return f'explorer /select,"{path}"'


def show_in_explorer(path: PurePath) -> None:
    subprocess.Popen(explorer_command(path))
