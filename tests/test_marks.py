import json

import pytest

from core.marks import Mark, Marks, MarksError
from tests.test_groups import make

BEAT = make("x 90bpm emin")


@pytest.fixture
def marks(tmp_path):
    return Marks(tmp_path / "marks.json")


def reload(marks):
    fresh = Marks(marks.path)
    fresh.load()
    return fresh


def test_missing_file_means_no_marks_and_creates_nothing(marks):
    marks.load()
    assert marks.get(BEAT) == Mark(False, ())
    assert not marks.path.exists()


def test_marks_survive_a_restart_and_belong_to_every_version(marks):
    marks.toggle_favourite(BEAT)
    marks.toggle_tag(BEAT, "für Juli")
    assert reload(marks).get(make("x 90bpm emin_2", folder="Other")) == Mark(True, ("für Juli",))
    assert "für Juli" in marks.path.read_text(encoding="utf-8")


def test_removing_everything_removes_the_entry(marks):
    for _ in range(2):
        marks.toggle_favourite(BEAT)
        marks.toggle_tag(BEAT, "sad")
    assert json.loads(marks.path.read_text(encoding="utf-8")) == {}
    assert marks.tags() == []


def test_tags_keep_their_first_spelling(marks):
    marks.toggle_tag(BEAT, "Sad")
    marks.toggle_tag(make("y 90bpm emin"), "  sad ")
    marks.toggle_tag(BEAT, "   ")
    assert marks.tags() == ["Sad"]
    assert marks.get(BEAT).tags == marks.get(make("y 90bpm emin")).tags == ("Sad",)


@pytest.mark.parametrize("content, message", [
    ("{", "marks.json has a mistake in line 1, column 2."),
    ("[]", "marks.json is not in the expected format."),
    ('{"x|90|emin": 5}', "marks.json is not in the expected format."),
    ('{"x|90|emin": {"tags": 5}}', "marks.json is not in the expected format."),
    ('{"x|90|emin": {"favourite": "no"}}', "marks.json is not in the expected format."),
])
def test_broken_file_is_never_overwritten(marks, content, message):
    marks.path.write_text(content, encoding="utf-8")
    with pytest.raises(MarksError) as error:
        marks.load()
    assert str(error.value) == message
    with pytest.raises(MarksError):
        marks.toggle_favourite(BEAT)
    assert marks.path.read_text(encoding="utf-8") == content


def test_repaired_file_can_be_used_again(marks):
    marks.path.write_text("{", encoding="utf-8")
    with pytest.raises(MarksError):
        marks.load()
    marks.path.write_text("{}", encoding="utf-8-sig")
    marks.load()
    marks.toggle_favourite(BEAT)
    assert reload(marks).get(BEAT).favourite is True


def test_failed_save_changes_nothing(marks, monkeypatch):
    marks.toggle_favourite(BEAT)
    monkeypatch.setattr("core.marks.os.replace", lambda *_: (_ for _ in ()).throw(PermissionError("locked")))
    with pytest.raises(MarksError, match="cannot be saved"):
        marks.toggle_tag(BEAT, "sad")
    assert marks.get(BEAT) == Mark(True, ())
    assert reload(marks).get(BEAT) == Mark(True, ())


def test_adding_a_tag_twice_keeps_it(marks):
    marks.add_tag(BEAT, "sad")
    marks.add_tag(BEAT, " SAD ")
    marks.add_tag(BEAT, " ")
    assert marks.get(BEAT).tags == ("sad",)
