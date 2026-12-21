from dataclasses import dataclass, field
from datetime import date, datetime
from math import isfinite

from .exceptions import ValidationError


def check(condition, message):
    if not condition:
        raise ValidationError(message)


def check_id(value):
    check(isinstance(value, str) and value and not any(c.isspace() for c in value),
          "Идентификатор должен быть непустым и без пробелов.")


def number(value):
    return type(value) in (float, int) and isfinite(value)


@dataclass(frozen=True)
class Student:
    student_id: str
    full_name: str
    group: str
    registered: date = field(default_factory=date.today)
    active: bool = True

    def __post_init__(self):
        check_id(self.student_id)
        check(isinstance(self.full_name, str) and self.full_name.strip(), "Введите имя.")
        check(isinstance(self.group, str) and self.group.strip(), "Введите группу.")
        check(type(self.registered) is date and type(self.active) is bool,
              "Неверная дата или признак активности.")


@dataclass(frozen=True)
class Lab:
    laboratory_id: str
    title: str
    max_score: float
    deadline: date
    tags: frozenset[str] = field(default_factory=frozenset)
    description: str = ""

    def __post_init__(self):
        check_id(self.laboratory_id)
        check(isinstance(self.title, str) and self.title.strip(), "Введите название работы.")
        check(number(self.max_score) and self.max_score > 0, "Неверный максимум.")
        check(type(self.deadline) is date, "Введите дату в формате ГГГГ-ММ-ДД.")
        check(isinstance(self.description, str), "Неверное описание.")
        check(isinstance(self.tags, (list, tuple, set, frozenset)), "Неверные теги.")
        tags = frozenset(t.strip().casefold() for t in self.tags)
        check("" not in tags, "Обнаружен пустой тег.")
        object.__setattr__(self, "tags", tags)


@dataclass(frozen=True)
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""
    status: str = "submitted"
    created: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        check_id(self.student_id)
        check_id(self.laboratory_id)
        check(type(self.attempt) is int and self.attempt > 0, "Неверный номер.")
        check(number(self.score) and self.score >= 0, "Неверный балл.")
        check(self.status in ("submitted", "accepted", "rejected"), "Неверный статус.")
        check(isinstance(self.comment, str) and "\n" not in self.comment and "\r" not in self.comment,
              "Ожидается однострочный комментарий.")
        check(isinstance(self.created, datetime), "Неверное время сдачи.")

