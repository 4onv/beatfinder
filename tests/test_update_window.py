import tkinter as tk

import pytest

from core.update_window import UpdateWindow, ask_for_updates


@pytest.fixture
def root():
    root = tk.Tk()
    yield root
    root.destroy()


def children(widget, kind):
    own = [widget] if widget.winfo_class() == kind else []
    return own + [found for child in widget.winfo_children() for found in children(child, kind)]


def button(window, text):
    return next(button for button in children(window, "TButton") if button["text"] == text)


def shown(window):
    return " ".join(str(label["text"]) for label in children(window, "TLabel") if label.winfo_ismapped())


@pytest.mark.parametrize("answer, expected", [("Yes", True), ("No", False), ("<Escape>", False), ("close", False)])
def test_question(root, answer, expected):
    seen = []

    def reply():
        window = next(child for child in root.winfo_children() if isinstance(child, tk.Toplevel))
        window.update()  # the first window takes a moment to appear
        seen.append(shown(window))
        if answer == "close":
            window.tk.call(*window.tk.splitlist(window.protocol("WM_DELETE_WINDOW") or f"destroy {window}"))
        elif answer.startswith("<"):
            window.focus_force()
            window.update()
            window.event_generate(answer)
        else:
            button(window, answer).invoke()

    root.after(100, reply)
    assert ask_for_updates(root) is expected
    assert "Look for updates once a day?" in seen[0] and "IP address" in seen[0]


@pytest.fixture
def stopped():
    return []


@pytest.fixture
def window(root, stopped):
    root.update()
    window = UpdateWindow(root, "1.2.1", "1.3.0", lambda: stopped.append(True))
    root.update()
    return window


def test_progress(root, window):
    assert "Beatfinder 1.2.1 → 1.3.0" in shown(window.window)
    assert "Your stars, tags and settings stay." in shown(window.window)
    window.show_progress(60, 100)
    root.update()
    assert "Downloading… 60 %" in shown(window.window)
    assert float(children(window.window, "TProgressbar")[0]["value"]) == 60
    window.show_progress(100, 100)
    root.update()
    assert "Checking the file…" in shown(window.window)
    window.show_restart()
    assert "Restarting…" in shown(window.window)


def test_it_blocks_the_main_window(root, window):
    assert root.grab_current() == window.window


@pytest.mark.parametrize("how", ["button", "<Escape>"])
def test_not_now(root, window, stopped, how):
    if how == "button":
        button(window.window, "Not now").invoke()
    else:
        window.window.focus_force()
        root.update()
        window.window.event_generate(how)
    assert stopped == [True]
    assert not window.window.winfo_exists()


def test_a_failure_stays_until_it_is_closed(root, window, stopped):
    window.show_failure("It did not work.")
    root.update()
    assert "It did not work." in shown(window.window)
    assert not any(bar.winfo_ismapped() for bar in children(window.window, "TProgressbar"))
    assert [button["text"] for button in children(window.window, "TButton") if button.winfo_ismapped()] == ["Close"]
    button(window.window, "Close").invoke()
    assert not window.window.winfo_exists()


def test_a_failure_with_a_link(root, window):
    opened = []
    window.show_failure("Write-protected.", lambda: opened.append(True))
    root.update()
    button(window.window, "Open download page").invoke()
    assert opened == [True]
