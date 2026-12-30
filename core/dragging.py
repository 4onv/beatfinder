import ctypes
import uuid
from ctypes import HRESULT, POINTER, WINFUNCTYPE, byref, c_void_p, wintypes
from pathlib import Path

DROPEFFECT_COPY = 1

SHELL_ITEM = "43826d1e-e718-42ee-bc55-a1e261c37bfe"
DATA_OBJECT = "0000010e-0000-0000-c000-000000000046"
AS_DATA_OBJECT = "b8c0bd9f-ed24-455c-83e6-d5390c4fe8c4"

RELEASE = WINFUNCTYPE(wintypes.ULONG)(2, "Release")
BIND_TO_HANDLER = WINFUNCTYPE(HRESULT, c_void_p, c_void_p, c_void_p, POINTER(c_void_p))(3, "BindToHandler")


def drag_file(path: Path, window: int) -> None:
    """Lets the user drop the file somewhere and returns after that. The file can only be copied, never moved.

    The window stands still during that time: Tk runs nothing else until the handler that called this is done.
    """
    ole32, shell32 = ctypes.OleDLL("ole32"), ctypes.OleDLL("shell32")
    shell32.SHCreateItemFromParsingName.argtypes = wintypes.LPCWSTR, c_void_p, c_void_p, POINTER(c_void_p)
    shell32.SHDoDragDrop.argtypes = wintypes.HWND, c_void_p, c_void_p, wintypes.DWORD, POINTER(wintypes.DWORD)
    item, data, effect = c_void_p(), c_void_p(), wintypes.DWORD()
    ole32.OleInitialize(None)
    try:
        shell32.SHCreateItemFromParsingName(str(path.absolute()), None, _guid(SHELL_ITEM), byref(item))
        BIND_TO_HANDLER(item, None, _guid(AS_DATA_OBJECT), _guid(DATA_OBJECT), byref(data))
        shell32.SHDoDragDrop(window, data, None, DROPEFFECT_COPY, byref(effect))
    finally:
        for created in (data, item):
            if created:
                RELEASE(created)
        ole32.OleUninitialize()


def _guid(text: str) -> ctypes.Array:
    return ctypes.create_string_buffer(uuid.UUID(text).bytes_le, 16)
