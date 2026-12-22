from datetime import date

import pytest

from course_tracker.exceptions import NotFoundError, ValidationError
from course_tracker.models import Lab, Student
from course_tracker.services import Course
from course_tracker.state import Session


def example():
    c = Course()
    c.add_student(Student("s1", "Анна Смирнова", "P3120"))
    c.add_lab(Lab("l1", "Типы", 100, date.today(), ["python"]))
    return c


def test_duplicate_student():
    with pytest.raises(ValidationError):
        example().add_student(Student("s1", "Иван", "P3121"))


def test_score_range():
    c = example()
    for score in (-1, 101, float("nan"), float("inf")):
        with pytest.raises(ValidationError):
            c.submit("s1", "l1", score)
    assert c.submit("s1", "l1", 100).attempt == 1


def test_attempts_and_best():
    c = example()
    for score in (80, 95, 70):
        c.submit("s1", "l1", score)
    assert [a.attempt for a in c.history("s1")] == [1, 2, 3]
    assert c.stats("s1")[:2] == (3, 95)


def test_average():
    c = example()
    c.submit("s1", "l1", 70)
    c.submit("s1", "l1", 87.5)
    assert c.stats("s1")[2] == pytest.approx(78.75)


def test_missing():
    c = example()
    c.add_lab(Lab("l2", "Функции", 50, date.today()))
    c.submit("s1", "l1", 0)
    assert c.missing("s1") == ["l1", "l2"]
    c.review("s1", "l1", 1, "accepted")
    assert c.missing("s1") == ["l2"]


def test_ties():
    c = example()
    c.add_student(Student("s2", "Иван", "P3120"))
    for s in c:
        c.submit(s.student_id, "l1", 80, status="accepted")
    assert len(c.top(1)) == 2


def test_snapshot_and_undo():
    session = Session(example())
    session.create()
    session.course.submit("s1", "l1", 50)
    session.restore()
    assert session.course.stats("s1")[0] == 0
    session.undo()
    assert session.course.stats("s1")[0] == 1
    assert session.snapshot.stats("s1")[0] == 0


def test_rollback():
    session = Session(example())
    with pytest.raises(NotFoundError):
        with session.transaction():
            session.course.submit("s1", "l1", 50)
            session.course.submit("s1", "missing", 50)
    assert session.course.stats("s1")[0] == 0


def test_iterators_and_search():
    c = example()
    first, second = iter(c), iter(c)
    assert next(first) == next(second)
    assert list(c) == c.search_students("СМИР")
    assert list(c.search_labs("PyThOn")) == [c.labs["l1"]]


def test_empty_transaction_preserves_undo():
    session = Session(example())
    with session.transaction():
        session.course.submit("s1", "l1", 10)
    with session.transaction():
        pass
    session.undo()
    assert not session.course.attempts
