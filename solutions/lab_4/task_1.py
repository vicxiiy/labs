from task_2 import StepRange

def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    result = []
    iterator = iter(iterable)

    while True:
        try:
            item = next(iterator)
            result.append(item)
        except StopIteration:
            break

    return result

# ------------- Практическое расширение -----------------------

def my_enumerate(iterable, start=0):
    """Упрощенный аналог встроенной функции enumerate()."""
    index = start
    iterator = iter(iterable)

    while True:
        try:
            item = next(iterator)
            yield (index, item)
            index += 1
        except StopIteration:
            break


def my_zip(first, second):
    """Упрощенный аналог встроенной функции zip()."""
    iter_first = iter(first)
    iter_second = iter(second)

    while True:
        try:
            item_first = next(iter_first)
            item_second = next(iter_second)
            yield (item_first, item_second)
        except StopIteration:
            break

# ---------------- Получение результатов --------------------

if __name__ == "__main__":
    print("--- Основной исполняемый блок ---")
    values = [10, 20, 30]
    iterator = iter(values)

    print(iterator is values)
    print(iter(iterator) is iterator)
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))
    # print(next(iterator))

    print("\n--- Проверка на разных итерируемых объектах --- ")
    print("Список:", consume([1, 2, 3]))
    print("Кортеж:", consume((4, 5, 6)))
    print("Строка:", consume("abc"))
    print("Range:", consume(range(4)))

    # Частично использованный итератор:
    part_iter = iter([10, 20, 30, 40])
    next(part_iter)
    print("Частичный итератор:", consume(part_iter))

    # --- Практическое рассширение: проверка my_enumerate и my_zip ---
    print("\n--- Практическое расширение: проверка my_enumerate и my_zip ---")
    # 1. На списке
    print("my_enumerate (список):", consume(my_enumerate(["a", "b", "c"], start=1)))

    # 2. На строке
    print("my_enumerate (строка):", consume(my_enumerate("hi")))

    # 3. На генераторе (выражение-генератор квадратов чисел)
    gen = (x * x for x in range(3))
    print("my_enumerate (генератор):", consume(my_enumerate(gen, start=10)))

    # 4. Проверка my_zip на списках разной длины (остановится по короткому)
    print("my_zip (списки):", consume(my_zip([1, 2, 3, 4], ["один", "два"])))

    # 5. Проверка my_zip на строке и генераторе
    gen2 = (x * 10 for x in range(5))
    print("my_zip (строка + генератор):", consume(my_zip("abc", gen2)))

    # 6. Проверка my_enumerate и my_zip на объектах StepRange
    step_r = StepRange(10, 35, 10)
    print("my_enumerate (StepRange):", consume(my_enumerate(step_r, start=1)))
    print("my_zip (StepRange + список):", consume(my_zip(StepRange(1, 10, 2), ["a", "b", "c"])))

