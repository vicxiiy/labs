import sys
import tracemalloc


def summary(course, sid=None, lid=None):
    n, best, avg = course.stats(sid, lid)
    if not n:
        return "Попыток: 0. Баллов пока нет."
    return f"Попыток: {n}. Лучший балл: {best:.2f}. Средний балл: {avg:.2f}."


def student_report(course, sid):
    missing = course.missing(sid)
    count = len(course.labs)
    yield course.students[sid].full_name
    yield f"Выполнено работ: {count - len(missing)}/{count}"
    yield summary(course, sid)
    for lid, lab in course.labs.items():
        score = course.accepted(sid, lid)
        result = "нет зачёта" if score is None else f"{score:.2f}/{lab.max_score:g}"
        yield f"{lid} · {lab.title} — {result}"
    yield "Не сданы: " + (", ".join(missing) or "нет")


def ranking(course, rows):
    for i, (s, done, percent) in enumerate(rows, 1):
        flag = "" if s.active else " (неактивен)"
        yield (f"{i}. {s.student_id} {s.full_name}{flag} | {s.group} | "
               f"{done}/{len(course.labs)} | {percent:.2f}%")


def general_report(course, lid=None):
    yield summary(course, lid=lid)
    labels = ["[0,25)", "[25,50)", "[50,75)", "[75,100]"]
    yield "Распределение в % от максимума"
    for label, count in zip(labels, course.distribution(lid)):
        yield f"{label} — {count}"
    if lid is None:
        yield from ranking(course, sorted(course.progress(), key=lambda r: -r[2]))
    else:
        for s in course:
            yield f"{s.full_name} — {summary(course, s.student_id, lid)}"


def missing_report(course):
    for s in course:
        yield f"{s.student_id} {s.full_name} — " + (", ".join(course.missing(s.student_id)) or "нет")


def peak(course, as_list):
    tracemalloc.reset_peak()
    start = tracemalloc.get_traced_memory()[0]
    rows = course.progress()
    if as_list:
        rows = list(rows)
    sum(1 for _ in rows)
    return tracemalloc.get_traced_memory()[1] - start


def memory(course, profile=False):
    current, maximum = tracemalloc.get_traced_memory()
    for title, items in [("Студенты", course.students), ("Работы", course.labs),
                         ("Попытки", course.attempts)]:
        n = sum(map(len, items.values())) if items is course.attempts else len(items)
        yield f"{title}: {n}. Размер словаря: {sys.getsizeof(items)} Б."
    yield f"Текущая память: {current} Б. Пиковая память: {maximum} Б."
    if profile:
        yield f"Список: +{peak(course, True)} Б."
        yield f"Генератор: +{peak(course, False)} Б."

