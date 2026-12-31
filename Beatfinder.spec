# -*- mode: python ; coding: utf-8 -*-
# The one-file exe unpacks itself on every start, so everything unused is left out.
from fnmatch import fnmatch
from pathlib import PureWindowsPath

from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo, VarStruct, VSVersionInfo)

from core.version import VERSION

UNUSED_MODULES = [
    "ssl", "_ssl", "_hashlib", "_bz2", "_lzma", "_zstd", "_decimal", "_socket", "_wmi", "numpy",
    # Every .pyd costs up to 0.1 s when it is loaded, probably because of the virus scanner.
    # Audio needs base, bufferproxy, color, constants, event, joystick, math, mixer, rect and rwobject.
    *(f"pygame.{name}" for name in (
        "_freetype", "_sdl2", "cursors", "display", "draw", "font", "freetype", "image", "imageext", "key", "mask",
        "midi", "mouse", "pixelarray", "pixelcopy", "pypm", "scrap", "sprite", "surface", "surflock", "sysfont",
        "system", "time", "transform", "window",
    )),
]
UNUSED_FILES = [
    "libssl-*", "libcrypto-*",
    "sdl2_image.dll", "sdl2_ttf.dll", "freetype.dll", "libjpeg-*", "libpng*", "libtiff-*", "libwebp*", "portmidi.dll",
    "freesansbold.ttf", "pygame_icon.bmp",
    "ucrtbase.dll", "api-ms-win-*",  # part of Windows since Windows 10
]


def without_unused(entries):
    paths = [PureWindowsPath(entry[0]) for entry in entries]
    in_pygame = {path.name.lower() for path in paths if path.parts[0] == "pygame"}
    return [
        entry for entry, path in zip(entries, paths)
        if not any(fnmatch(path.name.lower(), pattern) for pattern in UNUSED_FILES)
        and not (len(path.parts) == 1 and path.name.lower() in in_pygame)
    ]


def windows_details(version):
    """What Windows shows under Properties, Details."""
    numbers = (*map(int, version.split(".")), 0)
    texts = {"FileDescription": "Beatfinder", "ProductName": "Beatfinder", "FileVersion": version, "ProductVersion": version}
    english, unicode = 0x0409, 1200
    table = StringTable(f"{english:04x}{unicode:04x}", [StringStruct(name, text) for name, text in texts.items()])
    return VSVersionInfo(
        FixedFileInfo(filevers=numbers, prodvers=numbers),
        [StringFileInfo([table]), VarFileInfo([VarStruct("Translation", [english, unicode])])])


a = Analysis(["main.py"], excludes=UNUSED_MODULES)
a.binaries = without_unused(a.binaries)
a.datas = without_unused(a.datas)

exe = EXE(
    PYZ(a.pure), a.scripts, a.binaries, a.datas, name="Beatfinder", console=False, version=windows_details(VERSION))
