from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from typing import TypeVar

from task_4 import Submission

T = TypeVar("T")


@dataclass(frozen=True)
class CourseEvent(ABC):
    """Абстрактное базовое событие учебного курса."""

    created_at: datetime = field(default_factory=datetime.now, kw_only=True)

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Возвращает идентификатор студента, к которому относится событие."""

    @abstractmethod
    def describe(self) -> str:
        """Возвращает текстовое описание события."""


@dataclass(frozen=True)
class SubmissionEvent(CourseEvent):
    """Событие сдачи лабораторной работы студентом."""

    submission: Submission

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента из объекта сдачи."""
        return self.submission.student_id

    def describe(self) -> str:
        """Формирует описание сдачи лабораторной работы."""
        timestamp = self.created_at.strftime("%Y-%m-%d %H:%M")
        return (
            f"[{timestamp}] Студент {self.student_id} сдал {self.submission.laboratory_id} "
            f"(попытка {self.submission.attempt}, балл: {self.submission.score})"
        )


@dataclass(frozen=True)
class AttendanceEvent(CourseEvent):
    """Событие посещения занятия студентом."""

    _student_id: str
    lesson_topic: str
    present: bool = True

    def __post_init__(self) -> None:
        """Проверяет корректность идентификатора студента и темы занятия."""
        if not self._student_id.strip():
            raise ValueError("Идентификатор студента не может быть пустым.")
        if not self.lesson_topic.strip():
            raise ValueError("Тема занятия не может быть пустой.")

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    def describe(self) -> str:
        """Формирует описание посещения занятия."""
        timestamp = self.created_at.strftime("%Y-%m-%d %H:%M")
        status = "присутствовал" if self.present else "отсутствовал"
        return f"[{timestamp}] Студент {self.student_id} {status} на занятии '{self.lesson_topic}'"


@dataclass(frozen=True)
class CommentEvent(CourseEvent):
    """Событие текстовой обратной связи по работе студента."""

    _student_id: str
    author: str
    text: str

    def __post_init__(self) -> None:
        """Проверяет непустоту полей комментария."""
        if not self._student_id.strip():
            raise ValueError("Идентификатор студента не может быть пустым.")
        if not self.author.strip() or not self.text.strip():
            raise ValueError("Автор и текст комментария не могут быть пустыми.")

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    def describe(self) -> str:
        """Формирует описание комментария."""
        timestamp = self.created_at.strftime("%Y-%m-%d %H:%M")
        return f"[{timestamp}] Комментарий для {self.student_id} от {self.author}: {self.text}"


class CourseJournal:
    """Журнал событий учебного курса с поддержкой протоколов последовательности и итерации."""

    def __init__(self) -> None:
        """Инициализирует пустой журнал событий."""
        self._events: list[CourseEvent] = []

    def add_event(self, event: CourseEvent) -> None:
        """Добавляет событие в конец журнала."""
        if not isinstance(event, CourseEvent):
            raise TypeError("В журнал можно добавлять только объекты CourseEvent.")
        self._events.append(event)

    def __len__(self) -> int:
        """Возвращает общее количество событий в журнале."""
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        """Возвращает итератор по событиям в порядке добавления."""
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> "CourseEvent | CourseJournal":
        """Возвращает событие по индексу или новый журнал при передаче среза."""
        if isinstance(index, slice):
            sliced_journal = CourseJournal()
            for event in self._events[index]:
                sliced_journal.add_event(event)
            return sliced_journal
        return self._events[index]

    def __str__(self) -> str:
        """Возвращает человекочитаемое представление журнала."""
        return f"Журнал курса (событий: {len(self)})"

    def __repr__(self) -> str:
        """Возвращает однозначное отладочное представление журнала."""
        return f"CourseJournal(events_count={len(self)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Лениво возвращает события указанного студента."""
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[T]) -> Iterator[T]:
        """Лениво возвращает события заданного класса."""
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int]:
        """Возвращает сводку по количеству событий каждого типа без раскрытия списка."""
        counts: dict[str, int] = {"total": len(self._events)}
        for event in self._events:
            type_name = type(event).__name__
            counts[type_name] = counts.get(type_name, 0) + 1
        return counts


def render_timeline(events: Iterator[CourseEvent] | CourseJournal) -> str:
    """Формирует временную шкалу, полиморфно вызывая describe() у каждого события."""
    return "\n".join(event.describe() for event in events)


class ScoreView:
    """Ленивое многоразовое представление оценок из событий сдачи в журнале."""

    def __init__(self, journal: CourseJournal) -> None:
        """Связывает представление с журналом курса."""
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        """Лениво выдает баллы из всех событий SubmissionEvent."""
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.submission.score


# ------------- Практическое расширение -----------------------


@dataclass(frozen=True)
class DeadlineEvent(CourseEvent):
    """Событие предупреждения о приближении дедлайна лабораторной работы."""

    _student_id: str
    laboratory_id: str
    due_date: str

    def __post_init__(self) -> None:
        """Проверяет заполненность атрибутов дедлайна."""
        if not self._student_id.strip() or not self.laboratory_id.strip():
            raise ValueError("Идентификаторы студента и работы не могут быть пустыми.")
        if not self.due_date.strip():
            raise ValueError("Срок сдачи не может быть пустым.")

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    def describe(self) -> str:
        """Формирует описание события дедлайна."""
        timestamp = self.created_at.strftime("%Y-%m-%d %H:%M")
        return f"[{timestamp}] Напоминание для {self.student_id}: сдать {self.laboratory_id} до {self.due_date}"


class FilteredJournalView:
    """Ленивое многоразовое представление журнала с фильтрацией по предикату."""

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]) -> None:
        """Сохраняет ссылку на журнал и функцию-предикат."""
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """Лениво возвращает события, удовлетворяющие предикату."""
        for event in self._journal:
            if self._predicate(event):
                yield event


def is_high_score_submission(event: CourseEvent) -> bool:
    """Именованный предикат для отбора сдач с баллом не ниже 90."""
    return isinstance(event, SubmissionEvent) and event.submission.score >= 90.0


# ---------------- Получение результатов --------------------

if __name__ == "__main__":
    print("--- Основной исполняемый блок ---")
    journal = CourseJournal()
    base_time = datetime(2026, 5, 10, 10, 0)

    events_to_add: list[CourseEvent] = [
        AttendanceEvent("ST-001", "Итераторы в Python", present=True, created_at=base_time),
        AttendanceEvent("ST-002", "Итераторы в Python", present=True, created_at=base_time),
        AttendanceEvent("ST-003", "Итераторы в Python", present=False, created_at=base_time),
        SubmissionEvent(Submission("ST-001", "lab_01", attempt=1, score=72.0), created_at=base_time),
        CommentEvent("ST-001", "Преподаватель", "Нужно обработать StopIteration", created_at=base_time),
        SubmissionEvent(Submission("ST-001", "lab_01", attempt=2, score=94.0), created_at=base_time),
        SubmissionEvent(Submission("ST-002", "lab_01", attempt=1, score=88.0), created_at=base_time),
        SubmissionEvent(Submission("ST-003", "lab_01", attempt=1, score=91.0), created_at=base_time),
        CommentEvent("ST-002", "Преподаватель", "Хорошая структура кода", created_at=base_time),
        DeadlineEvent("ST-003", "lab_02", "2026-05-20", created_at=base_time),
    ]

    for item in events_to_add:
        journal.add_event(item)

    print("Сводка журнала:", journal.summary())

    print("\n--- События студента ST-001 ---")
    for ev in journal.events_for_student("ST-001"):
        print(ev.describe())

    print("\n--- Только события сдачи работ (SubmissionEvent) ---")
    for ev in journal.events_by_type(SubmissionEvent):
        print(ev.describe())

    print("\n--- Срез журнала journal[3:6] ---")
    sliced = journal[3:6]
    print(render_timeline(sliced))

    print("\n--- Полная временная шкала (включая DeadlineEvent) ---")
    print(render_timeline(journal))

    print("\n--- Статистика по ScoreView (многоразовый обход) ---")
    scores_view = ScoreView(journal)
    first_pass = list(scores_view)
    second_pass = list(scores_view)
    print("Первый обход оценок:", first_pass)
    print("Повторный обход оценок:", second_pass)
    print(f"Средний балл по всем сдачам: {sum(second_pass) / len(second_pass):.2f}")

    print("\n--- Фильтрация через FilteredJournalView ---")
    high_scores_view = FilteredJournalView(journal, is_high_score_submission)
    print("Именованный предикат (1-й обход):", [e.student_id for e in high_scores_view])
    print("Именованный предикат (2-й обход):", [e.student_id for e in high_scores_view])

    st003_view = FilteredJournalView(journal, lambda e: e.student_id == "ST-003")
    print("Lambda-предикат (события ST-003):")
    print(render_timeline(st003_view))

