class StepRangeIterator:
    """Итератор для последовательного обхода диапазона StepRange."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Инициализирует состояние итератора."""
        self.current = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> "StepRangeIterator":
        """Возвращает сам объект итератора согласно протоколу итерации."""
        return self

    def __next__(self) -> int:
        """Возвращает следующее число последовательности или возбуждает StopIteration."""
        if (self.step > 0 and self.current >= self.stop) or (
            self.step < 0 and self.current <= self.stop
        ):
            raise StopIteration

        value = self.current
        self.current += self.step
        return value


class StepRange:
    """Итерируемый диапазон целых чисел с произвольным ненулевым шагом."""
    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        """Создает диапазон с проверкой, что шаг не равен нулю."""
        if step == 0:
            raise ValueError("Шаг не может быть равен нулю.")
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Создает и возвращает новый независимый итератор для этого диапазона."""
        return StepRangeIterator(self.start, self.stop, self.step)


if __name__ == "__main__":
    # 1. Проверка базового примера из задания
    numbers = StepRange(2, 11, 3)
    print("StepRange(2, 11, 3):", list(numbers))
    print("Повторный обход:", list(numbers))

    # 2. Проверка обязательных случаев из условия
    print("StepRange(0, 5, 1):", list(StepRange(0, 5, 1)))
    print("StepRange(5, 0, -1):", list(StepRange(5, 0, -1)))
    print("StepRange(0, 0, 1):", list(StepRange(0, 0, 1)))
    print("StepRange(0, 5, -1):", list(StepRange(0, 5, -1)))

    # 3. Проверка поочередного вызова двух независимых итераторов
    print("\n--- Независимые итераторы ---")
    r = StepRange(10, 40, 10)
    it1 = iter(r)
    it2 = iter(r)

    print("Шаг 1 -> it1:", next(it1)) 
    print("Шаг 2 -> it1:", next(it1)) 
    print("Шаг 3 -> it2:", next(it2)) 
    print("Шаг 4 -> it1:", next(it1))
    print("Шаг 5 -> it2:", next(it2)) 

