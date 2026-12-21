from dataclasses import replace
from statistics import mean

from .exceptions import NotFoundError
from .models import Submission, check


def find(items, key):
    if key not in items:
        raise NotFoundError(f"Не найдено: {key}")
    return items[key]


class Course:
    def __init__(self):
        self.students = {}
        self.labs = {}
        self.attempts = {}

    def __len__(self):
        return len(self.students)

    def __iter__(self):
        return iter(self.students.values())

    def add_student(self, student):
        check(student.student_id not in self.students, "Такой студент уже есть.")
        self.students[student.student_id] = student

    def add_lab(self, lab):
        check(lab.laboratory_id not in self.labs, "Такая работа уже есть.")
        self.labs[lab.laboratory_id] = lab

    def activate(self, sid, active):
        old = find(self.students, sid)
        check(old.active != active, "Студент уже в этом состоянии.")
        self.students[sid] = replace(old, active=active)

    def search_students(self, query="", sort="name"):
        keys = {"name": "full_name", "group": "group", "id": "student_id"}
        check(sort in keys, "Сортировка: name, group или id.")
        rows = (s for s in self if any(query.casefold() in t.casefold()
                for t in (s.full_name, s.student_id, s.group)))
        return sorted(rows, key=lambda s: getattr(s, keys[sort]).casefold())

    def search_labs(self, query=""):
        for lab in self.labs.values():
            if any(query.casefold() in t.casefold()
                   for t in (lab.title, lab.description, *lab.tags)):
                yield lab

    def submit(self, sid, lid, score, comment="", status="submitted", created=None):
        check(find(self.students, sid).active, "Студент неактивен.")
        lab = find(self.labs, lid)
        key = (sid, lid)
        n = len(self.attempts.get(key, ())) + 1
        item = Submission(sid, lid, n, score, comment, status)
        if created is not None:
            item = replace(item, created=created)
        check(item.score <= lab.max_score, f"Максимум: {lab.max_score:g}.")
        self.attempts.setdefault(key, []).append(item)
        return item

    def review(self, sid, lid, n, status, reason=""):
        rows = find(self.attempts, (sid, lid))
        check(1 <= n <= len(rows), "Нет такой попытки.")
        check(status in ("accepted", "rejected"), "Неверное решение.")
        old = rows[n - 1]
        comment = old.comment + (f" | {reason}" if reason else "")
        rows[n - 1] = replace(old, status=status, comment=comment)

    def history(self, sid=None, lid=None):
        if sid is not None:
            find(self.students, sid)
        if lid is not None:
            find(self.labs, lid)
        if sid is not None and lid is not None:
            yield from self.attempts.get((sid, lid), ())
            return
        for (s, l), rows in self.attempts.items():
            if (sid is None or s == sid) and (lid is None or l == lid):
                yield from rows

    def results(self, sid):
        find(self.students, sid)
        for lid in self.labs:
            yield from self.attempts.get((sid, lid), ())

    def stats(self, sid=None, lid=None):
        rows = list(self.results(sid) if sid is not None and lid is None
                    else self.history(sid, lid))
        scores = [a.score for a in rows]
        return len(rows), max(scores, default=None), mean(scores) if scores else None

    def accepted(self, sid, lid):
        rows = self.attempts.get((sid, lid), ())
        return max((a.score for a in rows if a.status == "accepted"), default=None)

    def missing(self, sid):
        find(self.students, sid)
        return [lid for lid in self.labs if self.accepted(sid, lid) is None]

    def progress(self):
        for student in self:
            sid = student.student_id
            done = 0
            total = 0.0
            for lid, lab in self.labs.items():
                score = self.accepted(sid, lid)
                if score is not None:
                    done += 1
                    total += score / lab.max_score
            yield student, done, round(100 * total / max(1, len(self.labs)), 2)

    def top(self, n):
        check(n > 0, "Количество должно быть положительным.")
        rows = sorted((r for r in self.progress() if r[0].active),
                      key=lambda r: -r[2])
        if len(rows) <= n:
            return rows
        return [r for r in rows if r[2] >= rows[n - 1][2]]

    def distribution(self, lid=None):
        counts = [0, 0, 0, 0]
        for a in self.history(lid=lid):
            ratio = a.score / self.labs[a.laboratory_id].max_score
            counts[min(3, int(4 * ratio))] += 1
        return counts

