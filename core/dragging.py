import ctypes
import uuid
from ctypes import HRESULT, POINTER, WINFUNCTYPE, byref, c_void_p, wintypes
from pathlib import Path

DROPEFFECT_COPY = 1

DATA_OBJECT = "0000010e-0000-0000-c000-000000000046"
AS_DATA_OBJECT = "b8c0bd9f-ed24-455c-83e6-d5390c4fe8c4"

RELEASE = WINFUNCTYPE(wintypes.ULONG)(2, "Release")
BIND_TO_HANDLER = WINFUNCTYPE(HRESULT, c_void_p, c_void_p, c_void_p, POINTER(c_void_p))(3, "BindToHandler")


def drag_files(paths: list[Path], window: int) -> None:
    """Lets the user drop the files somewhere and returns after that. They can only be copied, never moved.

    The window stands still during that time: Tk runs nothing else until the handler that called this is done.
    """
    ole32, shell32 = ctypes.OleDLL("ole32"), ctypes.OleDLL("shell32")
    ole32.CoTaskMemFree.argtypes, ole32.CoTaskMemFree.restype = (c_void_p,), None
    shell32.SHParseDisplayName.argtypes = (
        wintypes.LPCWSTR, c_void_p, POINTER(c_void_p), wintypes.DWORD, POINTER(wintypes.DWORD))
    shell32.SHCreateShellItemArrayFromIDLists.argtypes = wintypes.UINT, POINTER(c_void_p), POINTER(c_void_p)
    ids = (c_void_p * len(paths))()  # the files can be in different folders, so each needs its full ID list
    items, data, effect = c_void_p(), c_void_p(), wintypes.DWORD()
    ole32.OleInitialize(None)
    try:
        for index, path in enumerate(paths):
            found = c_void_p()
            shell32.SHParseDisplayName(str(path.absolute()), None, byref(found), 0, None)
            ids[index] = found
        shell32.SHCreateShellItemArrayFromIDLists(len(paths), ids, byref(items))
        BIND_TO_HANDLER(items, None, _guid(AS_DATA_OBJECT), _guid(DATA_OBJECT), byref(data))
        _do_drag_drop(window, data, None, DROPEFFECT_COPY, byref(effect))
    finally:
        for created in (data, items):
            if created:
                RELEASE(created)
        for id_list in ids:
            ole32.CoTaskMemFree(id_list)  # does nothing for the empty ones
        ole32.OleUninitialize()


def _do_drag_drop(*arguments) -> None:
    shell32 = ctypes.OleDLL("shell32")
    shell32.SHDoDragDrop.argtypes = wintypes.HWND, c_void_p, c_void_p, wintypes.DWORD, POINTER(wintypes.DWORD)
    shell32.SHDoDragDrop(*arguments)


def _guid(text: str) -> ctypes.Array:
    return ctypes.create_string_buffer(uuid.UUID(text).bytes_le, 16)
