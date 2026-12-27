import pytest

from students import StudentDatabase, StudentError, run


@pytest.fixture
def path(tmp_path):
    return tmp_path / "students.json"


@pytest.fixture
def database(path):
    database = StudentDatabase(path)
    database.add("S101", "Demo One", "CSE")
    database.add("S102", "রহিম", "EEE")
    return database


def test_students_are_still_there_after_a_restart(database, path):
    database.set_enrolled("S101", True)
    again = StudentDatabase(path)
    assert [(s.name, s.enrolled) for s in again.find()] == [("Demo One", True), ("রহিম", False)]


def test_an_id_is_used_once_whatever_the_case(database):
    with pytest.raises(StudentError, match="already used"):
        database.add("s101", "Other", "CSE")
    with pytest.raises(StudentError, match="needed"):
        database.add("S103", "  ", "CSE")
    assert len(database.find()) == 2


def test_enroll_and_drop_only_when_it_makes_sense(database):
    with pytest.raises(StudentError, match="not enrolled"):
        database.set_enrolled("S101", False)
    assert database.set_enrolled("s101", True).enrolled
    with pytest.raises(StudentError, match="already enrolled"):
        database.set_enrolled("S101", True)


def test_search_and_remove(database):
    assert [s.student_id for s in database.find("eee")] == ["S102"]
    assert [s.student_id for s in database.find("রহ")] == ["S102"]
    database.remove("S102")
    with pytest.raises(StudentError, match="No student"):
        database.get("S102")


def test_a_failed_save_changes_nothing(database, monkeypatch):
    def broken(*args):
        raise OSError("disk full")

    monkeypatch.setattr("students.os.replace", broken)
    with pytest.raises(OSError):
        database.add("S103", "New", "BBA")
    assert len(database.find()) == 2


@pytest.mark.parametrize("content", ["[{", "{}x", '[{"name": "no id"}]', "[1]"])
def test_a_damaged_file_is_not_overwritten(path, content):
    path.write_text(content, encoding="utf-8")
    with pytest.raises(StudentError, match="damaged"):
        StudentDatabase(path)
    assert path.read_text(encoding="utf-8") == content


def test_export_never_overwrites(database, tmp_path):
    target = tmp_path / "out.csv"
    assert database.export_csv(target) == 2
    assert "S102,রহিম,EEE,no" in target.read_text(encoding="utf-8-sig")
    with pytest.raises(StudentError, match="already exists"):
        database.export_csv(target)


def test_the_menu(database, monkeypatch, capsys):
    answers = iter(["3", "S101", "2", "demo", "9", "5", "S102", "n", "7"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    run(database)
    output = capsys.readouterr().out
    assert "S101  Demo One  CSE  enrolled" in output and "from 1 to 7" in output
    assert len(database.find()) == 2
