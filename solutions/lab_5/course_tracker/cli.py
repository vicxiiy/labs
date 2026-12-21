import csv
import logging
import shlex
import tracemalloc
from datetime import date
from functools import wraps
from pathlib import Path

from . import reports
from .exceptions import CourseError, ValidationError
from .models import Lab, Student, check
from .services import find
from .state import Session
from .storage import STATE, export_csv, import_csv, load, save

HELP = """help | exit | save
student add s001 "Анна Смирнова" P3120
student list [name|group|id] | student show s001 | student search смир
student deactivate s001 | student activate s001
lab add lab_01 "Базовые типы" 100 2026-10-15 python,types ["Описание"]
lab list | lab show lab_01 | lab search python
submit s001 lab_01 87.5 "Первая попытка"
submission accept s001 lab_01 1
submission reject s001 lab_01 1 "Не пройдены проверки"
history s001 | top 5
report student s001 | report group | report lab lab_01 | report missing
import students data/students.csv | import submissions data/submissions.csv
export json exports/report.json | export csv exports/report.csv
snapshot create | snapshot restore | undo | memory | memory profile"""


def logged(func):
    @wraps(func)
    def wrapper(session, args):
        command = " ".join(args[:2])
        logging.info("Команда %s", command)
        try:
            return func(session, args)
        except Exception:
            logging.exception("Ошибка команды %s", command)
            raise
    return wrapper


def change(c, args):
    match args:
        case ["student", "add", sid, name, group]:
            c.add_student(Student(sid, name, group))
            return f"Студент {sid} добавлен."
        case ["student", ("activate" | "deactivate") as action, sid]:
            c.activate(sid, action == "activate")
            return "Активность изменена."
        case ["lab", "add", lid, title, maximum, deadline, tags, *desc]:
            c.add_lab(Lab(lid, title, float(maximum), date.fromisoformat(deadline),
                          tags.split(",") if tags != "-" else [], " ".join(desc)))
            return f"Лабораторная работа {lid} добавлена."
        case ["submit", sid, lid, score, *comment]:
            a = c.submit(sid, lid, float(score), " ".join(comment))
            return f"Сохранена попытка № {a.attempt}."
        case ["submission", "accept", sid, lid, number]:
            c.review(sid, lid, int(number), "accepted")
            return "Попытка принята."
        case ["submission", "reject", sid, lid, number, *reason]:
            c.review(sid, lid, int(number), "rejected", " ".join(reason))
            return "Попытка отклонена."
        case ["import", kind, path]:
            return import_csv(c, kind, path)
        case _:
            raise ValidationError("Неизвестная команда или неверные аргументы. Введите help.")


def student_line(s):
    state = "активен" if s.active else "неактивен"
    return f"{s.student_id} | {s.full_name} | {s.group} | {s.registered} | {state}"


def lab_line(lab):
    return (f"{lab.laboratory_id} | {lab.title} | {lab.max_score:g} | {lab.deadline} | "
            f"{', '.join(sorted(lab.tags))} | {lab.description}")


def lines(rows):
    return "\n".join(rows) or "Нет записей."


@logged
def execute(session, args):
    c = session.course
    match args:
        case ["help"]:
            return HELP
        case ["student", "list"] | ["student", "list", _]:
            order = args[2] if len(args) == 3 else "name"
            return lines(student_line(s) for s in c.search_students(sort=order))
        case ["student", "show", sid]:
            return student_line(find(c.students, sid))
        case ["student", "search", query]:
            return lines(student_line(s) for s in c.search_students(query))
        case ["lab", "list"]:
            return lines(lab_line(lab) for lab in c.labs.values())
        case ["lab", "show", lid]:
            return lab_line(find(c.labs, lid))
        case ["lab", "search", query]:
            return lines(lab_line(lab) for lab in c.search_labs(query))
        case ["history", sid]:
            return lines(f"{a.created:%Y-%m-%d %H:%M:%S} | {a.laboratory_id} | "
                         f"№ {a.attempt} | {a.score:g} | {a.status} | {a.comment}"
                         for a in c.history(sid))
        case ["report", "student", sid]:
            return lines(reports.student_report(c, sid))
        case ["report", "group"]:
            return lines(reports.general_report(c))
        case ["report", "lab", lid]:
            return lines(reports.general_report(c, lid))
        case ["report", "missing"]:
            return lines(reports.missing_report(c))
        case ["top", n]:
            return lines(reports.ranking(c, c.top(int(n))))
        case ["save"] | ["exit"]:
            save(c)
            return "Работа завершена." if args == ["exit"] else "Данные сохранены."
        case ["export", ("csv" | "json") as kind, path]:
            check(Path(path).resolve() != STATE.resolve(), "Выберите другой путь.")
            (export_csv if kind == "csv" else save)(c, path)
            return "Данные экспортированы."
        case ["snapshot", "create"]:
            session.create()
            return "Снимок создан."
        case ["snapshot", "restore"]:
            session.restore()
            return "Снимок восстановлен."
        case ["undo"]:
            session.undo()
            return "Изменение отменено."
        case ["memory"] | ["memory", "profile"]:
            return lines(reports.memory(c, len(args) == 2))
        case _:
            with session.transaction():
                return change(c, args)


def main():
    tracemalloc.start()
    try:
        logging.basicConfig(filename="course.log", encoding="utf-8", level=logging.INFO,
                            format="%(asctime)s %(levelname)s %(message)s")
        session = Session(load())
    except (OSError, CourseError) as e:
        print("Ошибка запуска:", e)
        return
    print("CourseTracker 1.0\nВведите help для просмотра команд.")
    while True:
        try:
            try:
                args = shlex.split(input("course-tracker> "))
            except EOFError:
                try:
                    print(execute(session, ["exit"]))
                except (OSError, ValueError) as error:
                    print("Не удалось сохранить данные:", error)
                return
            if args:
                print(execute(session, args))
                if args == ["exit"]:
                    return
        except KeyboardInterrupt:
            print("\nКоманда прервана.")
        except (CourseError, ValueError, OSError, csv.Error, OverflowError) as e:
            print("Ошибка:", e)

