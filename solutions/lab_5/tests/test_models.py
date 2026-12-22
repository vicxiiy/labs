from datetime import date

import pytest

from course_tracker.exceptions import ValidationError
from course_tracker.models import Lab, Student, Submission


def test_student_is_created():
    s = Student("s001", "Анна Смирнова", "P3120")
    assert s.student_id == "s001"
    assert s.full_name == "Анна Смирнова"
    assert s.active
    assert s.registered == date.today()


def test_invalid_student():
    for sid, name in [("", "Анна"), ("s 1", "Анна"), ("s1", "   ")]:
        with pytest.raises(ValidationError):
            Student(sid, name, "P3120")


def test_lab_is_created():
    lab = Lab("l1", "Типы", 100, date.today(), [" Python ", "python", "types"])
    assert lab.max_score == 100
    assert lab.tags == {"python", "types"}


def test_invalid_lab():
    with pytest.raises(ValidationError):
        Lab("l1", "Типы", 0, date.today())
    with pytest.raises(ValidationError):
        Lab("l1", "Типы", 10, date.today(), ["  "])


def test_invalid_submission():
    with pytest.raises(ValidationError):
        Submission("s", "l", 0, 40)
    with pytest.raises(ValidationError):
        Submission("s", "l", 1, 40, status="wrong")
