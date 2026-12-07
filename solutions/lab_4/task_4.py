from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Submission:
    """Модель одной попытки сдачи лабораторной работы."""

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверяет корректность полей при создании объекта сдачи."""
        if not isinstance(self.student_id, str) or not self.student_id.strip():
            raise ValueError("Идентификатор студента не может быть пустым.")
        if not isinstance(self.laboratory_id, str) or not self.laboratory_id.strip():
            raise ValueError("Идентификатор лабораторной работы не может быть пустым.")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным целым числом.")
        if not (0.0 <= self.score <= 100.0):
            raise ValueError("Результат должен находиться в диапазоне от 0 до 100.")


class Student:
    """Модель студента и его истории сдачи лабораторных работ."""

    def __init__(self, student_id: str, name: str) -> None:
        """Инициализирует студента с проверкой идентификатора и имени."""
        if not self.is_valid_id(student_id):
            raise ValueError("Некорректный идентификатор студента.")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Имя студента не может быть пустым.")

        self.student_id = student_id.strip()
        self.name = name.strip()
        self._submissions: list[Submission] = []

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        """Проверяет, что идентификатор является непустой строкой без пробелов."""
        return (
            isinstance(student_id, str)
            and bool(student_id.strip())
            and " " not in student_id.strip()
        )

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        """Создает экземпляр Student, нормализуя пробелы в полном имени."""
        normalized_name = " ".join(full_name.split())
        return cls(student_id=student_id, name=normalized_name)

    def add_submission(self, submission: Submission) -> None:
        """Добавляет попытку сдачи, проверяя принадлежность студенту."""
        if submission.student_id != self.student_id:
            raise ValueError("Идентификатор студента в работе не совпадает с текущим студентом.")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Возвращает неизменяемый кортеж сданных работ для защиты внутреннего списка."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Вычисляет средний балл по всем попыткам сдачи студента."""
        if not self._submissions:
            return 0.0
        return sum(sub.score for sub in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float | None:
        """Возвращает максимальный балл по указанной лабораторной или None, если сдач не было."""
        scores = [sub.score for sub in self._submissions if sub.laboratory_id == laboratory_id]
        return max(scores) if scores else None

    def sorted_submissions(self) -> list[Submission]:
        """Возвращает новый список работ, отсортированный по номеру попытки и результату."""
        return sorted(self._submissions, key=lambda sub: (sub.attempt, sub.score))

    def __len__(self) -> int:
        """Возвращает общее количество попыток сдачи студента."""
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        """Возвращает итератор по попыткам сдачи студента."""
        return iter(self._submissions)

    def __str__(self) -> str:
        """Возвращает человекочитаемое описание студента."""
        return f"Студент {self.name} (ID: {self.student_id}), сдач: {len(self)}, средний балл: {self.average_score:.2f}"

    def __repr__(self) -> str:
        """Возвращает однозначное отладочное представление объекта Student."""
        return f"Student(student_id={self.student_id!r}, name={self.name!r})"


class Course:
    """Модель учебного курса, управляющая студентами и приемом работ."""

    def __init__(self, title: str) -> None:
        """Инициализирует учебный курс."""
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Название курса не может быть пустым.")
        self.title = title.strip()
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Регистрирует студента на курсе, запрещая дублирование ID."""
        if student.student_id in self._students:
            raise ValueError(f"Студент с ID {student.student_id!r} уже зарегистрирован на курсе.")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Возвращает студента по его идентификатору."""
        if student_id not in self._students:
            raise KeyError(f"Студент с ID {student_id!r} не найден на курсе.")
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        """Регистрирует сдачу лабораторной работы соответствующему студенту курса."""
        student = self.get_student(submission.student_id)
        student.add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        """Возвращает список лучших студентов курса по среднему баллу."""
        if limit < 0:
            raise ValueError("Лимит не может быть отрицательным.")
        ranked = sorted(self._students.values(), key=lambda st: st.average_score, reverse=True)
        return ranked[:limit]

    def __contains__(self, student_id: object) -> bool:
        """Проверяет, зарегистрирован ли студент с указанным ID на курсе."""
        if not isinstance(student_id, str):
            return False
        return student_id in self._students

    def __len__(self) -> int:
        """Возвращает количество студентов на курсе."""
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        """Возвращает итератор по всем студентам курса."""
        return iter(self._students.values())


if __name__ == "__main__":
    print("--- Основной исполняемый блок ---")
    course = Course("Основы программирования на Python")

    s1 = Student("ST-001", "Анна Смирнова")
    s2 = Student.from_full_name("ST-002", "  Иван   Петров  ")
    s3 = Student("ST-003", "Мария Иванова")

    for student in (s1, s2, s3):
        course.add_student(student)

    print("Количество студентов на курсе (len):", len(course))
    print("'ST-001' in course:", "ST-001" in course)
    print("'ST-999' in course:", "ST-999" in course)

    sub1 = Submission("ST-001", "lab_01", attempt=2, score=92.0, comment="Исправлены замечания")
    sub2 = Submission("ST-001", "lab_01", attempt=1, score=75.0, comment="Первая попытка")
    sub3 = Submission("ST-001", "lab_02", attempt=1, score=88.0)
    sub4 = Submission("ST-002", "lab_01", attempt=1, score=95.0)
    sub5 = Submission("ST-003", "lab_01", attempt=1, score=80.0)

    for sub in (sub1, sub2, sub3, sub4, sub5):
        course.submit(sub)

    print("\n--- Информация о студентах и сортировка работ ---")
    for student in course:
        print(student)

    print("Лучший балл ST-001 по lab_01:", s1.best_score("lab_01"))
    print("Исходный порядок попыток ST-001:", [s.attempt for s in s1])
    print("Отсортированный порядок (попытка, балл):", [(s.attempt, s.score) for s in s1.sorted_submissions()])

    print("\n--- Сравнение объектов Submission ---")
    sub_copy = Submission("ST-001", "lab_01", attempt=1, score=75.0, comment="Первая попытка")
    print("sub2 == sub_copy:", sub2 == sub_copy)
    print("sub2 < sub1:", sub2 < sub1)

    print("\n--- Топ-2 студента курса ---")
    for rank, st in enumerate(course.top_students(limit=2), start=1):
        print(f"{rank}. {st.name} — {st.average_score:.2f}")

    print("\n--- Проверка защиты инвариантов ---")
    try:
        Submission("", "lab_01", attempt=1, score=50.0)
    except ValueError as err:
        print("Ошибка пустого ID:", err)

    try:
        Submission("ST-001", "lab_01", attempt=1, score=120.0)
    except ValueError as err:
        print("Ошибка некорректного балла:", err)

