import os
from contextlib import suppress
from pathlib import Path


def save_package(target: Path, files: list[Path]) -> None:
    """Writes the files into a ZIP without their folders. An existing one is only replaced once the new one is complete."""
    import zipfile  # not at the top, it would delay the window on every program start

    unfinished = target.with_name(target.name + ".tmp")
    try:
        # Audio hardly gets smaller, so it is only stored. A broken stick can report dates that a ZIP cannot store.
        with zipfile.ZipFile(unfinished, "w", zipfile.ZIP_STORED, strict_timestamps=False) as package:
            for file in files:
                package.write(file, file.name)
        os.replace(unfinished, target)
    except BaseException:
        with suppress(OSError):  # the stick may be gone, and the first error says more
            unfinished.unlink(missing_ok=True)
        raise
