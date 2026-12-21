from contextlib import contextmanager
from copy import deepcopy
from .models import check


class Session:
    def __init__(self, course):
        self.course = course
        self.previous = None
        self.snapshot = None

    @contextmanager
    def transaction(self):
        before = deepcopy(self.course)
        try:
            yield
        except BaseException:
            self.course = before
            raise
        else:
            if vars(self.course) != vars(before):
                self.previous = before

    def create(self):
        self.snapshot = deepcopy(self.course)

    def restore(self):
        check(self.snapshot is not None, "Снимок не создан.")
        with self.transaction():
            self.course = deepcopy(self.snapshot)

    def undo(self):
        check(self.previous is not None, "Нечего отменять.")
        self.course, self.previous = self.previous, None

