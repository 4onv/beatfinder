import json
from datetime import date

import pytest

from core import update
from core.update import Release, UpdateState, find_update, load_state, may_check, save_state

TODAY = date(2027, 1, 2)
SHA256 = "0123456789abcdef" * 4
URL = "https://github.com/suspectedesp/beatfinder/releases/download/v1.3.0/Beatfinder.exe"
ASSET = {"name": "Beatfinder.exe", "state": "uploaded", "size": 11_000_000, "digest": f"sha256:{SHA256}", "browser_download_url": URL}


def answer(asset=(), **changes):
    release = {"tag_name": "v1.3.0", "draft": False, "prerelease": False, "assets": [ASSET | dict(asset)]}
    return json.dumps(release | changes).encode()


def tagged(tag):
    return answer({"browser_download_url": URL.replace("v1.3.0", tag)}, tag_name=tag)


def without(entry, key):
    return {name: value for name, value in entry.items() if name != key}


def test_a_newer_release_is_an_update():
    assert find_update(answer(), "1.2.1", "") == Release("1.3.0", URL, 11_000_000, SHA256)


def test_other_attached_files_do_not_matter():
    notes = {"name": "notes.txt"}
    assert find_update(answer(assets=[notes, ASSET]), "1.2.1", "")


@pytest.mark.parametrize("tag, current, newer", [
    ("v1.10.0", "1.9.0", True), ("v1.9.0", "1.10.0", False), ("v2.0.0", "1.99.99", True),
    ("v1.3.0", "1.3.0", False), ("v1.2.9", "1.3.0", False),
])
def test_versions_are_compared_as_numbers(tag, current, newer):
    assert bool(find_update(tagged(tag), current, "")) == newer


def test_a_release_that_was_already_installed_is_not_installed_again():
    """Its version number was forgotten, so the program still calls itself 1.2.1."""
    assert find_update(answer(), "1.2.1", "1.3.0") is None
    assert find_update(answer(), "1.2.1", "1.2.5")


@pytest.mark.parametrize("tag", [
    "1.3.0", "V1.3.0", "v1.3", "v1.3.0.1", "v1.3.0-beta", "v1.3.0\n", " v1.3.0", "v1.03.0", "v1.3.٣", "v1.-3.0", "", None, 13, ["v1.3.0"],
])
def test_other_tags_are_refused(tag):
    assert find_update(tagged(tag) if isinstance(tag, str) else answer(tag_name=tag), "1.2.1", "") is None


@pytest.mark.parametrize("changes", [
    {"draft": True}, {"prerelease": True}, {"draft": None}, {"prerelease": 0}, {"assets": []}, {"assets": None},
    {"assets": [ASSET, ASSET]}, {"assets": ["Beatfinder.exe"]},
])
def test_other_releases_are_refused(changes):
    assert find_update(answer(**changes), "1.2.1", "") is None


@pytest.mark.parametrize("asset", [
    {"name": "beatfinder.exe"}, {"name": "Beatfinder.zip"}, {"state": "starter"},
    {"size": 0}, {"size": -1}, {"size": 100 * 1024 * 1024 + 1}, {"size": "11000000"}, {"size": 1.5}, {"size": True},
    {"digest": None}, {"digest": SHA256}, {"digest": f"md5:{SHA256}"}, {"digest": f"sha256:{SHA256[1:]}"},
    {"digest": f"sha256:{SHA256}0"}, {"digest": f"sha256:{'g' * 64}"}, {"digest": f"sha256:{SHA256}\n"},
    {"browser_download_url": URL.replace("https", "http")}, {"browser_download_url": URL.replace("github.com", "github.com.evil.com")},
    {"browser_download_url": URL.replace("suspectedesp", "someone")}, {"browser_download_url": URL.replace("v1.3.0", "v1.2.0")},
    {"browser_download_url": f"{URL}?x"}, {"browser_download_url": None},
])
def test_other_files_are_refused(asset):
    assert find_update(answer(asset), "1.2.1", "") is None


def test_the_largest_allowed_file():
    assert find_update(answer({"size": 100 * 1024 * 1024}), "1.2.1", "")


@pytest.mark.parametrize("key", ["tag_name", "draft", "prerelease", "assets"])
def test_a_missing_field_of_the_release_is_refused(key):
    assert find_update(json.dumps(without(json.loads(answer()), key)), "1.2.1", "") is None


@pytest.mark.parametrize("key", list(ASSET))
def test_a_missing_field_of_the_file_is_refused(key):
    assert find_update(answer(assets=[without(ASSET, key)]), "1.2.1", "") is None


@pytest.mark.parametrize("text", [b"", b"{", b"[]", b"null", b"\xff\xfe", b"<html>", b"[" * 100_000])
def test_broken_answers_are_refused(text):
    assert find_update(text, "1.2.1", "") is None


@pytest.mark.parametrize("last_check, allowed", [("", True), ("2027-01-01", True), ("2027-01-02", False), ("2027-01-03", True)])
def test_one_check_per_day(tmp_path, last_check, allowed):
    path = tmp_path / "update.json"
    save_state(path, UpdateState(last_check, "1.2.1"))
    assert may_check(path, TODAY) == allowed
    assert load_state(path) == UpdateState("2027-01-02", "1.2.1")


@pytest.mark.parametrize("content", [None, "", "{", "[]", '{"last_check": 5}', '{"installed": null}', "\u00ff"])
def test_a_missing_or_broken_file_counts_as_never_checked(tmp_path, content):
    path = tmp_path / "update.json"
    if content is not None:
        path.write_text(content, encoding="latin-1")
    assert load_state(path) == UpdateState()
    assert may_check(path, TODAY)
    assert not may_check(path, TODAY)


def test_no_check_if_the_date_cannot_be_saved(tmp_path):
    assert not may_check(tmp_path / "missing" / "update.json", TODAY)


def test_an_unfinished_save_keeps_the_old_state(tmp_path, monkeypatch):
    path = tmp_path / "update.json"
    save_state(path, UpdateState("2027-01-01", "1.2.1"))

    def fail(*_):
        raise OSError

    monkeypatch.setattr(update.os, "replace", fail)
    assert not may_check(path, TODAY)
    assert load_state(path) == UpdateState("2027-01-01", "1.2.1")
