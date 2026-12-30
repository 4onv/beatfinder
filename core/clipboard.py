import ctypes
import struct
import time
from ctypes import wintypes
from pathlib import Path

CF_HDROP = 15  # a list of files, the same as Explorer uses
GMEM_MOVEABLE = 2
HEADER = struct.Struct("<IiiII")
ATTEMPTS = 10
RETRY_SECONDS = 0.02


def file_list(*paths: Path) -> bytes:
    header = HEADER.pack(HEADER.size, 0, 0, 0, 1)  # where the paths start, no drop position, paths in Unicode
    ended = "".join(f"{path.absolute()}\0" for path in paths)
    return header + f"{ended}\0".encode("utf-16-le")


def copy_files(paths: list[Path], window: int) -> None:
    """Copies the files themselves, so that they can be pasted into Explorer, Discord or a mail."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32.GlobalAlloc.argtypes = wintypes.UINT, ctypes.c_size_t
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = kernel32.GlobalUnlock.argtypes = kernel32.GlobalFree.argtypes = (wintypes.HGLOBAL,)
    kernel32.GlobalLock.restype = wintypes.LPVOID
    user32.OpenClipboard.argtypes = (wintypes.HWND,)
    user32.SetClipboardData.argtypes = wintypes.UINT, wintypes.HANDLE
    user32.SetClipboardData.restype = wintypes.HANDLE

    data = file_list(*paths)
    memory = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
    if not memory:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        ctypes.memmove(kernel32.GlobalLock(memory), data, len(data))
        kernel32.GlobalUnlock(memory)
        _open(user32, window)
        try:
            if not user32.EmptyClipboard() or not user32.SetClipboardData(CF_HDROP, memory):
                raise ctypes.WinError(ctypes.get_last_error())
            memory = None  # now it belongs to Windows
        finally:
            user32.CloseClipboard()
    finally:
        if memory:
            kernel32.GlobalFree(memory)


def _open(user32: ctypes.WinDLL, window: int) -> None:
    """Only one program can use the clipboard at a time, usually just for a moment."""
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(RETRY_SECONDS)
        if user32.OpenClipboard(window):
            return
    raise ctypes.WinError(ctypes.get_last_error())
