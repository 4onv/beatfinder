import ctypes

ERROR_ALREADY_EXISTS = 183
GW_ENABLEDPOPUP = 6
SW_RESTORE = 9
MOUSEEVENTF_MOVE = 1
WINDOW_CLASS = "TkTopLevel"  # an Explorer window can have the same title


def claim(name: str) -> bool:
    """False if another running program has the name. Windows frees it when that program ends, even after a crash."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW(None, False, name)  # never closed, the name is only taken while the mutex is open
    return ctypes.get_last_error() != ERROR_ALREADY_EXISTS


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
