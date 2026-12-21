from collections import deque
from collections.abc import Iterable, Iterator
import tracemalloc
from typing import TypeVar

T = TypeVar("T")


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        stripped = line.strip()
        if stripped:
            yield float(stripped)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    """Пропускает только значения из закрытого диапазона [minimum, maximum]."""
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Выдает скользящее среднее для заданного размера окна."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным целым числом.")

    window: deque[float] = deque(maxlen=window_size)
    window_sum = 0.0

    for value in values:
        if len(window) == window_size:
            window_sum -= window[0]
        window.append(value)
        window_sum += value
        if len(window) == window_size:
            yield window_sum / window_size


# ------------- Практическое расширение -----------------------

def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Лениво возвращает первые n элементов из iterable."""
    if n < 0:
        raise ValueError("Количество элементов не может быть отрицательным.")
    if n == 0:
        return

    iterator = iter(iterable)
    for _ in range(n):
        try:
            yield next(iterator)
        except StopIteration:
            break


def drop(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Лениво пропускает первые n элементов и выдает остальные."""
    if n < 0:
        raise ValueError("Количество пропускаемых элементов не может быть отрицательным.")

    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return

    for item in iterator:
        yield item


def batch(iterable: Iterable[T], size: int) -> Iterator[list[T]]:
    """Лениво группирует элементы iterable в пакеты заданного размера."""
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным целым числом.")

    current_batch: list[T] = []
    for item in iterable:
        current_batch.append(item)
        if len(current_batch) == size:
            yield current_batch
            current_batch = []

    if current_batch:
        yield current_batch


def compare_memory(count: int = 100_000) -> tuple[int, int]:
    """Сравнивает пиковое потребление памяти ленивого конвейера и списочного подхода."""
    tracemalloc.start()
    raw_lazy = (str(float(i % 25)) for i in range(count))
    lazy_pipeline = moving_average(
        filter_range(read_measurements(raw_lazy), 5.0, 20.0),
        window_size=5,
    )
    lazy_sum = 0.0
    for avg in lazy_pipeline:
        lazy_sum += avg
    _, lazy_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    raw_list = [str(float(i % 25)) for i in range(count)]
    parsed_list = [float(line.strip()) for line in raw_list if line.strip()]
    filtered_list = [val for val in parsed_list if 5.0 <= val <= 20.0]
    averaged_list = [
        sum(filtered_list[i : i + 5]) / 5
        for i in range(len(filtered_list) - 4)
    ]
    eager_sum = sum(averaged_list)
    _, eager_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    assert round(lazy_sum, 4) == round(eager_sum, 4)
    return lazy_peak, eager_peak


# ---------------- Получение результатов --------------------

if __name__ == "__main__":
    print("--- Основной исполняемый блок ---")
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    pipeline = moving_average(
        filter_range(read_measurements(raw_lines), 0.0, 50.0),
        window_size=3,
    )

    print("Первое значение (next):", next(pipeline))
    print("Второе значение (next):", next(pipeline))
    print("Оставшиеся значения (list):", list(pipeline))
    print("Повторный обход исчерпанного генератора:", list(pipeline))

    new_pipeline = moving_average(
        filter_range(read_measurements(raw_lines), 0.0, 50.0),
        window_size=3,
    )
    print("Новый конвейер:", list(new_pipeline))
    print("Исходные данные не изменились:", raw_lines)

    try:
        list(moving_average([1.0, 2.0], window_size=0))
    except ValueError as err:
        print("Проверка некорректного окна (ValueError):", err)

    print("\n--- Включения (comprehensions) и генераторное выражение ---")
    even_squares = [x * x for x in range(1, 21) if x % 2 == 0]
    word_lengths = {len(s) for s in ["", "python", "code", "python", "ai"] if s}
    squares_dict = {x: x * x for x in range(1, 11)}
    large_sum = sum(x * x for x in range(1, 1_000_001))

    print("Список квадратов четных чисел (1..20):", even_squares)
    print("Множество длин непустых строк:", word_lengths)
    print("Словарь квадратов (1..10):", squares_dict)
    print("Сумма квадратов от 1 до 1 000 000:", large_sum)

    print("\n--- Практическое расширение: take, drop, batch и tracemalloc ---")
    stream_lines = ["12.0", "14.0", "16.0", "200.0", "18.0", "20.0", "22.0", "24.0", "26.0"]
    processed = moving_average(
        filter_range(read_measurements(stream_lines), 0.0, 100.0),
        window_size=2,
    )
    batches = list(batch(take(5, drop(1, processed)), size=2))
    print("Пакеты после drop(1) -> take(5) -> batch(2):", batches)

    lazy_mem, eager_mem = compare_memory(100_000)
    print(f"Пиковая память (ленивый конвейер): {lazy_mem} байт")
    print(f"Пиковая память (списки на каждом этапе): {eager_mem} байт")

