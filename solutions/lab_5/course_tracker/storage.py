import csv
import json
import os
from contextlib import contextmanager
from dataclasses import asdict, replace
from datetime import date, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from .exceptions import CourseError, StorageError
from .models import Lab, Student, check
from .services import Course

STATE = Path("data/course.json")


@contextmanager
def atomic(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                             dir=path.parent, delete=False)
    try:
        with tmp:
            yield tmp
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def save(course, path=STATE):
    data = {
        "students": [asdict(s) for s in course],
        "labs": [dict(asdict(lab), tags=sorted(lab.tags)) for lab in course.labs.values()],
        "submissions": [asdict(a) for a in course.history()],
    }
    with atomic(path) as f:
        json.dump(data, f, default=str, ensure_ascii=False, indent=2, allow_nan=False)


def load(path=STATE):
    course = Course()
    path = Path(path)
    if not path.exists():
        return course
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        inactive = []
        for row in data["students"]:
            row["registered"] = date.fromisoformat(row["registered"])
            student = Student(**row)
            if not student.active:
                inactive.append(student.student_id)
            course.add_student(replace(student, active=True))
        for row in data["labs"]:
            row["deadline"] = date.fromisoformat(row["deadline"])
            course.add_lab(Lab(**row))
        for row in data["submissions"]:
            row["created"] = datetime.fromisoformat(row["created"])
            n = row.pop("attempt")
            a = course.submit(row.pop("student_id"), row.pop("laboratory_id"), **row)
            check(a.attempt == n, "Нарушена нумерация.")
        for sid in inactive:
            course.activate(sid, False)
        return course
    except (ValueError, KeyError, TypeError, AttributeError, CourseError, OverflowError) as e:
        raise StorageError(f"Ошибка загрузки {path}: {e}") from e


def export_csv(course, path):
    with atomic(path) as f:
        writer = csv.DictWriter(f, fieldnames=[
            "student_id", "laboratory_id", "attempt", "score", "comment", "status", "created"
        ])
        writer.writeheader()
        for a in course.history():
            writer.writerow(asdict(a))


def import_csv(course, kind, path):
    check(kind in ("students", "submissions"), "Ожидается students или submissions.")
    ok, errors = 0, []
    with open(path, encoding="utf-8-sig", newline="") as f:
        fields = next(csv.reader(f, strict=True), [])
        required = ({"student_id", "full_name", "group"} if kind == "students"
                    else {"student_id", "laboratory_id", "score"})
        check(required <= set(fields) and len(fields) == len(set(fields)),
              "Проверьте заголовок CSV.")
        for line_num, line in enumerate(f, 2):
            try:
                values = next(csv.reader([line], strict=True))
                check(len(values) == len(fields), "Неверное число полей.")
                row = dict(zip(fields, values))
                sid = row["student_id"]
                if kind == "students":
                    course.add_student(Student(sid, row["full_name"], row["group"]))
                else:
                    created = row.get("created")
                    course.submit(sid, row["laboratory_id"], float(row["score"]),
                                  row.get("comment", ""), row.get("status", "submitted"),
                                  datetime.fromisoformat(created) if created else None)
                ok += 1
            except (CourseError, KeyError, ValueError, OverflowError, csv.Error) as e:
                errors.append(f"Строка {line_num}: {e}")
    return "\n".join([f"Принято: {ok}. Отклонено: {len(errors)}.", *errors])

