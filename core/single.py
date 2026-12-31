import ctypes

ERROR_ALREADY_EXISTS = 183
GW_ENABLEDPOPUP = 6
SW_RESTORE = 9
MOUSEEVENTF_MOVE = 1
WINDOW_CLASS = "TkTopLevel"  # an Explorer window can have the same title

_names: dict[str, int] = {}  # the open mutex of each name that this program has


def claim(name: str) -> bool:
    """False if another running program has the name. Windows frees it when that program ends, even after a crash."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = ctypes.c_void_p
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    mutex = kernel32.CreateMutexW(None, False, name)  # the name is only taken while the mutex is open
    if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        kernel32.CloseHandle(mutex)
        return False
    _names[name] = mutex
    return True


def release(name: str) -> None:
    """For a program that is started while this one is still closing."""
    if name in _names:
        ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(_names.pop(name)))


def show_window(title: str) -> None:
    user32 = ctypes.windll.user32
    window = user32.FindWindowW(WINDOW_CLASS, title)
    if user32.IsIconic(window):
        user32.ShowWindow(window, SW_RESTORE)
    # An open dialog blocks the window behind it. It is hidden while minimized, so this comes after restoring.
    front = user32.GetWindow(window, GW_ENABLEDPOPUP) or window
    if not user32.IsWindowVisible(front):
        return  # still starting, it appears on its own
    # Windows only lets the program with the latest input change the front window. This moves the mouse by nothing.
    user32.mouse_event(MOUSEEVENTF_MOVE, 0, 0, 0, 0)
    user32.SetForegroundWindow(front)
