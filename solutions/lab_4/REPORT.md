# Лабораторная работа № 4. Итераторы, генераторы и объектная модель Python

## Цель работы

Понять механизмы, лежащие в основе цикла for, научиться создавать ленивые последовательности и проектировать собственные типы, поддерживающие стандартные протоколы Python.

## Задачи работы

**После выполнения работы студент должен уметь:**

- различать iterable и iterator;
- применять iter(), next() и протокол StopIteration;
- создавать собственные итераторы и генераторы;
- объяснять ленивое выполнение и одноразовость генератора;
- использовать list-, set- и dict-comprehension;
- проектировать классы с осмысленной ответственностью;
- применять композицию и наследование;
- использовать dataclass, @property, @classmethod и @staticmethod;
- реализовывать специальные методы Python Data Model;
- создавать пользовательский объект, совместимый со стандартными функциями Python.

## Ход работы

## Задание 1. Протокол итерации

Создали `task_1.py` и исследовали следующий код:

```python
values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
```

После добавления четвертого вызова `next()` программа упадала с ошибкой `StopIteration`, так как элементы в итераторе закончились.

---

Реализовали функцию `consume(iterable)` (не используя цикл `for`, преобразование `list(iterable)` и готовые функции накопления). 

Завершение итерации обработали через `StopIteration`. Проверили функцию на списке, кортеже, строке, объекте `range` и на уже частично использованном итераторе:

```python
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
```

Полученный результат:

```
--- Основной исполняемый блок ---
False
True
10
20
30

--- Проверка на разных итерируемых объектах --- 
Список: [1, 2, 3]
Кортеж: [4, 5, 6]
Строка: ['a', 'b', 'c']
Range: [0, 1, 2, 3]
Частичный итератор: [20, 30, 40]
```

**Сравнение повторного обхода списка и его итератора:**

*Что происходит при повторном обходе списка:*
- 1-й обход: возвращает все элементы ([1, 2, 3]).
- 2-й обход: снова возвращает все элементы ([1, 2, 3]).

*Что происходит при повторном обходе итератора:*
- 1-й обход: возвращает все элементы ([1, 2, 3]).
- 2-й обход: возвращает пустой список ([]), так как элементы закончились.

**Почему результаты отличаются?**

**Список (`list`)** - это многоразовый контейнер (`iterable`). Он хранит сами данные в памяти и не запоминает, на каком месте остановился цикл. При каждом новом обходе список создает новый итератор, который начинает чтение заново с нулевого индекса.

**Итератор (`list_iterator`)** - это одноразовый механизм обхода (`iterator`). Он не хранит копию всего списка, а только хранит текущую позицию (указатель). Во время первого обхода указатель доходит до самого конца. При повторном вызове `iter(iterator)` итератор возвращает самого себя уже в исчерпанном состоянии, поэтому сразу срабатывает `StopIteration`, и новых элементов он больше не выдает.

### Практическое расширение

Не используя встроенные `enumerate()` и `zip()`, реализовали их упрощенные аналоги:

```python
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
```

Проверяем на списках, строках и генераторах:

```python
if __name__ == "__main__":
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

```

Полученный результат:

```
--- Практическое расширение: проверка my_enumerate и my_zip ---
my_enumerate (список): [(1, 'a'), (2, 'b'), (3, 'c')]
my_enumerate (строка): [(0, 'h'), (1, 'i')]
my_enumerate (генератор): [(10, 0), (11, 1), (12, 4)]
my_zip (списки): [(1, 'один'), (2, 'два')]
my_zip (строка + генератор): [('a', 0), ('b', 10), ('c', 20)]
```

Также проверили работу `my_enumerate()` и `my_zip()` на объектах пользовательского класса `StepRange` из задания 2:

```python
from task_2 import StepRange

step_r = StepRange(10, 35, 10)
print("my_enumerate (StepRange):", consume(my_enumerate(step_r, start=1)))
print("my_zip (StepRange + список):", consume(my_zip(StepRange(1, 10, 2), ["a", "b", "c"])))
```

Полученный результат:

```
my_enumerate (StepRange): [(1, 10), (2, 20), (3, 30)]
my_zip (StepRange + список): [(1, 'a'), (3, 'b'), (5, 'c')]
```

### Вопросы для анализа

#### 1. Что должен возвращать `iter()` для итерируемого объекта?
Функция `iter()` должна возвращать **новый объект-итератор**, связанный с этим итерируемым объектом и готовый начать обход с самого первого элемента. Так, при вызове `iterator = iter(values)`, проверка `iterator is values` вернула `False`, так как итератор - это отдельный служебный объект со своим указателем позиции, а не сам исходный список. При каждом новом вызове `iter(values)` создается новый независимый итератор, что позволяет обходить список многократно.

#### 2. Что должен делать `next()` после исчерпания данных?
После того как все элементы итерируемого объекта выданы, каждый последующий вызов `next()` должен возвращать исключение **`StopIteration`**. В базовом эксперименте со списком из трех элементов (`[10, 20, 30]`) четвертый вызов `next(iterator)` привел к исключению `StopIteration`. Именно этот сигнал используется в циклах `for` и в нашей функции `consume()` (в блоке `try ... except StopIteration: break`) как стандартный признак корректного завершения итерации.

#### 3. Почему итератор обычно возвращает себя при вызове `iter(iterator)`?
Это необходимо для соблюдения **протокола итерации Python**, согласно которому **любой итератор сам является итерируемым объектом (`iterable`)**.
Встроенные конструкции языка (например, цикл `for x in obj:`) или написанные нами функции (`consume()`, `my_enumerate()`, `my_zip()`) в самом начале своей работы всегда вызывают `iter(obj)`. Поскольку `iter(iterator) is iterator` возвращает `True`, в такие функции и циклы можно передавать как обычные коллекции (список, строку), так и уже готовые или частично использованные итераторы (как `part_iter` в `task_1.py`) - обход продолжится с текущей позиции без ошибки.

## Задание 2. Собственный итератор

Реализовали класс `StepRange`, представляющий последовательность целых чисел с произвольным ненулевым шагом без использования встроенного `range` и без хранения всех элементов в памяти. Для разделения ответственности реализовали отдельный класс-итератор `StepRangeIterator`:

```python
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
            raise ValueError("Шаг (step) не может быть равен нулю.")
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Создает и возвращает новый независимый итератор для этого диапазона."""
        return StepRangeIterator(self.start, self.stop, self.step)
```

Проверили пример,
```python
numbers = StepRange(2, 11, 3)
print(list(numbers))
# [2, 5, 8]
```
граничные случаи,
```python
list(StepRange(0, 5, 1))
list(StepRange(5, 0, -1))
list(StepRange(0, 0, 1))
list(StepRange(0, 5, -1))
```
а также отклонение нулевого шага через `ValueError`. 

Создали два итератора одного диапазона и вызывали next() поочередно:

```python
if __name__ == "__main__":
    print("--- Проверка примера ---")
    numbers = StepRange(2, 11, 3)
    print("Объект:", repr(numbers))
    print("Первый обход:", list(numbers))
    print("Повторный обход:", list(numbers))

    print("\n--- Проверка граничных случаев ---")
    print("StepRange(0, 5, 1):", list(StepRange(0, 5, 1)))
    print("StepRange(5, 0, -1):", list(StepRange(5, 0, -1)))
    print("StepRange(0, 0, 1):", list(StepRange(0, 0, 1)))
    print("StepRange(0, 5, -1):", list(StepRange(0, 5, -1)))

    try:
        StepRange(0, 5, 0)
    except ValueError as err:
        print("Проверка нулевого шага (ValueError):", err)

    print("\n--- Поочередный вызов двух независимых итераторов ---")
    r = StepRange(10, 40, 10)
    it1 = iter(r)
    it2 = iter(r)

    print("Шаг 1 -> next(it1):", next(it1))
    print("Шаг 2 -> next(it1):", next(it1))
    print("Шаг 3 -> next(it2):", next(it2))
    print("Шаг 4 -> next(it1):", next(it1))
    print("Шаг 5 -> next(it2):", next(it2))
```

Полученный результат:

```
--- Проверка примера ---
Объект: StepRange(2, 11, 3)
Первый обход: [2, 5, 8]
Повторный обход: [2, 5, 8]

--- Проверка граничных случаев ---
StepRange(0, 5, 1): [0, 1, 2, 3, 4]
StepRange(5, 0, -1): [5, 4, 3, 2, 1]
StepRange(0, 0, 1): []
StepRange(0, 5, -1): []
Проверка нулевого шага (ValueError): Шаг (step) не может быть равен нулю.

--- Поочередный вызов двух независимых итераторов ---
Шаг 1 -> next(it1): 10
Шаг 2 -> next(it1): 20
Шаг 3 -> next(it2): 10
Шаг 4 -> next(it1): 30
Шаг 5 -> next(it2): 20
```

**Схема состояния независимых итераторов для `r = StepRange(10, 40, 10)`:**

| Шаг | Действие | Возвращенное значение | Состояние `it1.current` | Состояние `it2.current` |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `it1 = iter(r)`, `it2 = iter(r)` | — | `10` (готов к выдаче) | `10` (готов к выдаче) |
| 1 | `next(it1)` | `10` | `20` | `10` |
| 2 | `next(it1)` | `20` | `30` | `10` |
| 3 | `next(it2)` | `10` | `30` | `20` |
| 4 | `next(it1)` | `30` | `40` (достиг `stop`, исчерпан) | `20` |
| 5 | `next(it2)` | `20` | `40` (исчерпан) | `30` |

### Практическое расширение

Добавили к классу `StepRange` специальные методы `__len__()`, `__contains__()` и `__repr__()`. Проверка принадлежности элемента выполняется математическим вычислением без полного перебора диапазона:

```python
    def __len__(self) -> int:
        """Вычисляет количество элементов в диапазоне без перебора."""
        if (self.step > 0 and self.start >= self.stop) or (
            self.step < 0 and self.start <= self.stop
        ):
            return 0
        if self.step > 0:
            return (self.stop - self.start - 1) // self.step + 1
        return (self.start - self.stop - 1) // (-self.step) + 1

    def __contains__(self, value: object) -> bool:
        """Проверяет принадлежность числа диапазону за O(1) без полного перебора."""
        if not isinstance(value, int) or isinstance(value, bool):
            return False
        if self.step > 0:
            if not (self.start <= value < self.stop):
                return False
            return (value - self.start) % self.step == 0
        if not (self.stop < value <= self.start):
            return False
        return (self.start - value) % (-self.step) == 0

    def __repr__(self) -> str:
        """Возвращает однозначное строковое представление объекта StepRange."""
        return f"StepRange({self.start}, {self.stop}, {self.step})"
```

Проверка на большом диапазоне `StepRange(0, 1_000_000, 3)`:

```python
    print("\n--- Практическое расширение: __len__, __contains__, __repr__ ---")
    big_range = StepRange(0, 1_000_000, 3)
    print("Представление (repr):", repr(big_range))
    print("Длина (len):", len(big_range))
    print("999_999 in big_range:", 999_999 in big_range)
    print("999_998 in big_range:", 999_998 in big_range)
```

Полученный результат:

```text
--- Практическое расширение: __len__, __contains__, __repr__ ---
Представление (repr): StepRange(0, 1000000, 3)
Длина (len): 333334
999_999 in big_range: True
999_998 in big_range: False
```

**Сравнение числа операций при проверке принадлежности:**
- **Через собственный `__contains__()`:** выполняется за константное время O(1) (всего 3 элементарные операции: проверка типа, проверка попадания в границы `[start, stop)` и проверка остатка от деления `(value - start) % step == 0`). Для числа `999_999` в диапазоне из 333 334 элементов выполняется одна проверка вместо сотен тысяч шагов.
- **Через явный последовательный обход:** выполняется за линейное время O(N), где N - количество элементов диапазона. Чтобы найти элемент `999_999` или убедиться, что числа `999_998` нет в последовательности `StepRange(0, 1_000_000, 3)`, циклу придется выполнить 333 334 итерации (`next()`).

### Вопросы для анализа

#### 1. Почему состояние обхода лучше хранить в отдельном объекте?
Хранение состояния обхода (`current`) в отдельном объекте-итераторе `StepRangeIterator` разделяет сам контейнер данных и процесс его чтения. Благодаря этому один и тот же объект `StepRange` можно безопасно обходить многократно (в том числе во вложенных циклах или из разных участков кода): каждый вызов `iter(r)` создает собственный независимый экземпляр `StepRangeIterator` со своим счетчиком `current`, и они никак не мешают друг другу.

#### 2. Что произойдет, если `__iter__()` всегда будет возвращать один и тот же изменяемый итератор?
Если `__iter__()` будет возвращать один и тот же итератор (например, `self` с сохраненным внутри `current`), объект `StepRange` станет одноразовым:
- После первого полного цикла `for` или вызова `list(numbers)` указатель `current` достигнет границы `stop`, и все последующие попытки обойти диапазон будут сразу возвращать пустую последовательность (`StopIteration`).
- При попытке запустить два вложенных или параллельных обхода (например, `my_zip(r, r)`) оба цикла будут сдвигать один и тот же счетчик `current`, ломая логику обхода и пропуская элементы.

#### 3. Сколько памяти относительно числа элементов требует `StepRange`?
Объект `StepRange` требует константный объем памяти - O(1), который никак не зависит от количества элементов N в диапазоне. Внутри экземпляра хранятся только три целых числа (`start`, `stop`, `step`), поэтому `StepRange(0, 10, 1)` и `StepRange(0, 10_000_000_000, 1)` занимают в оперативной памяти одинаковое минимальное количество байт, вычисляя значения лениво по мере запроса.

## Задание 3. Генераторы и ленивый конвейер

Реализовали генераторные функции `read_measurements()`, `filter_range()` и `moving_average()`, объединенные в ленивый конвейер обработки данных без создания промежуточных списков:

```python
from collections import deque
from collections.abc import Iterable, Iterator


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
```

Проверили пошаговое извлечение элементов из конвейера через `next()`, сбор остатка, повторный обход исчерпанного генератора, создание нового конвейера и работу включений (comprehensions):

```python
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
```

Полученный результат:

```
--- Основной исполняемый блок ---
Первое значение (next): 11.333333333333334
Второе значение (next): 12.333333333333334
Оставшиеся значения (list): [11.333333333333334]
Повторный обход исчерпанного генератора: []
Новый конвейер: [11.333333333333334, 12.333333333333334, 11.333333333333334]
Исходные данные не изменились: ['10.0', '', '12.5', '100.0', '11.5', '13.0', '9.5']
Проверка некорректного окна (ValueError): Размер окна должен быть положительным целым числом.

--- Включения (comprehensions) и генераторное выражение ---
Список квадратов четных чисел (1..20): [4, 16, 36, 64, 100, 144, 196, 256, 324, 400]
Множество длин непустых строк: {2, 4, 6}
Словарь квадратов (1..10): {1: 1, 2: 4, 3: 9, 4: 16, 5: 25, 6: 36, 7: 49, 8: 64, 9: 81, 10: 100]
Сумма квадратов от 1 до 1 000 000: 333333833333500000
```

Анализ поведения генераторного конвейера:
- Генератор является одноразовым итератором: первые два вызова `next(pipeline)` извлекли первые два скользящих средних (`11.33` и `12.33`), вызов `list(pipeline)` собрал единственный оставшийся элемент (`[11.33]`), а повторный вызов `list(pipeline)` вернул пустой список `[]`, так как генератор уже исчерпан.
- Для повторного прогона данных необходимо заново собрать цепочку генераторов (`new_pipeline`), которая снова выдала все три значения, при этом исходный список `raw_lines` остался без изменений.

Различия между включением и генераторным выражением:
- По времени вычисления: включение (например, `[x * x for x in ...]`) вычисляет все элементы сразу в момент создания коллекции (жадное вычисление). Генераторное выражение (`(x * x for x in ...)`) создает объект-генератор мгновенно за O(1), а сами значения вычисляет лениво - по одному при каждом запросе `next()`.
- По потреблению памяти: включение выделяет память сразу под всю результирующую коллекцию из N элементов (O(N)). Генераторное выражение хранит в памяти только текущее состояние цикла и один текущий элемент (O(1)), что позволяет обрабатывать миллионы значений без переполнения оперативной памяти.

### Практическое расширение

Реализовали универсальные ленивые генераторы `take(n, iterable)`, `drop(n, iterable)` и `batch(iterable, size)`, объединили их с конвейером измерений и сравнили пиковую память через модуль `tracemalloc` на 100 000 элементов:

```python
import tracemalloc
from typing import TypeVar

T = TypeVar("T")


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
```

Проверка формирования пакетов и замера памяти на 100 000 элементов:

```python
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
```

Полученный результат:

```
--- Практическое расширение: take, drop, batch и tracemalloc ---
Пакеты после drop(1) -> take(5) -> batch(2): [[15.0, 17.0], [19.0, 21.0], [23.0]]
Пиковая память (ленивый конвейер): 3502 байт
Пиковая память (списки на каждом этапе): 11924500 байт
```

Вывод по замеру памяти (`tracemalloc`):
- Ленивый конвейер из генераторов занял около 3.5 КБ оперативной памяти, так как через все этапы одновременно проходило только одно число, а `moving_average` хранил в очереди `deque` лишь 5 последних элементов.
- Вариант с созданием нового списка на каждом этапе потребовал около 11.9 МБ (более чем в 3 400 раз больше), так как хранил в памяти одновременно все промежуточные списки из 100 000 элементов.

## Задание 4. Модель предметной области

Создали файл `task_4.py` и реализовали объектную модель системы сдачи лабораторных работ на основе классов `Submission`, `Student` и `Course`:

```python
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
```

Проверили создание объектов, защиту инвариантов, сравнение и сортировку `Submission`, а также работу стандартных функций `len()`, `iter()` и оператора `in`:

```python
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
```

Полученный результат:

```text
--- Основной исполняемый блок ---
Количество студентов на курсе (len): 3
'ST-001' in course: True
'ST-999' in course: False

--- Информация о студентах и сортировка работ ---
Студент Анна Смирнова (ID: ST-001), сдач: 3, средний балл: 85.00
Студент Иван Петров (ID: ST-002), сдач: 1, средний балл: 95.00
Студент Мария Иванова (ID: ST-003), сдач: 1, средний балл: 80.00
Лучший балл ST-001 по lab_01: 92.0
Исходный порядок попыток ST-001: [2, 1, 1]
Отсортированный порядок (попытка, балл): [(1, 75.0), (1, 88.0), (2, 92.0)]

--- Сравнение объектов Submission ---
sub2 == sub_copy: True
sub2 < sub1: True

--- Топ-2 студента курса ---
1. Иван Петров — 95.00
2. Анна Смирнова — 85.00

--- Проверка защиты инвариантов ---
Ошибка пустого ID: Идентификатор студента не может быть пустым.
Ошибка некорректного балла: Результат должен находиться в диапазоне от 0 до 100.
```

### Анализ архитектуры

#### 1. Mermaid-диаграмма классов

```mermaid
classDiagram
    class Submission {
        +str student_id
        +str laboratory_id
        +int attempt
        +float score
        +str comment
        +__post_init__() None
    }

    class Student {
        +str student_id
        +str name
        -list~Submission~ _submissions
        +is_valid_id(student_id: str) bool
        +from_full_name(student_id: str, full_name: str) Student
        +add_submission(submission: Submission) None
        +submissions tuple~Submission~
        +average_score float
        +best_score(laboratory_id: str) float | None
        +sorted_submissions() list~Submission~
        +__len__() int
        +__iter__() Iterator~Submission~
        +__str__() str
        +__repr__() str
    }

    class Course {
        +str title
        -dict~str, Student~ _students
        +add_student(student: Student) None
        +get_student(student_id: str) Student
        +submit(submission: Submission) None
        +top_students(limit: int) list~Student~
        +__contains__(student_id: object) bool
        +__len__() int
        +__iter__() Iterator~Student~
    }

    Course "1" *-- "0..*" Student : содержит (_students)
    Student "1" *-- "0..*" Submission : хранит (_submissions)
```

#### 2. Где используется композиция
Композиция (отношение «имеет» / «состоит из») применяется в двух местах модели:
- Класс `Course` содержит коллекцию зарегистрированных объектов `Student` в приватном словаре `_students` и управляет их добавлением и поиском.
- Класс `Student` содержит коллекцию своих попыток сдачи `Submission` в приватном списке `_submissions` и вычисляет на их основе агрегированные показатели (`average_score`, `best_score`).

#### 3. Почему наследование между `Student` и `Submission` было бы некорректным
Наследование выражает отношение «является разновидностью» (is-a). Попытка сдачи работы (`Submission`) не является разновидностью студента (`Student`), а студент не является разновидностью попытки сдачи — у них разная природа, разные жизненные циклы и разный набор атрибутов (у одного студента может быть много сдач разных работ). Попытка унаследовать один класс от другого нарушила бы принцип подстановки и смешала бы свойства человека с параметрами отдельной оценки.

#### 4. Какие инварианты защищает каждый класс
- `Submission`: гарантирует неизменяемость записи (`frozen=True`), непустые строковые идентификаторы `student_id` и `laboratory_id`, положительный номер попытки (`attempt > 0`) и корректность балла в пределах от 0 до 100.
- `Student`: гарантирует валидный идентификатор без пробелов (`is_valid_id`), непустое имя студента, принадлежность всех добавляемых работ именно этому студенту (`submission.student_id == self.student_id`), а также невозможность изменить внутренний список работ снаружи (свойство `submissions` возвращает кортеж `tuple`, а `sorted_submissions()` возвращает новый список).
- `Course`: гарантирует непустое название курса, уникальность идентификаторов зарегистрированных студентов в словаре `_students` и невозможность прикрепить работу несуществующему на курсе студенту.

#### 5. Примеры работы стандартных функций `len()`, `iter()` и оператора `in`
- `len(course)` и `len(student)`: благодаря реализации `__len__()` возвращают число студентов на курсе (`3`) и число попыток сдачи у конкретного студента (`3` у `s1`).
- `iter(course)` и `iter(student)` (а также цикл `for student in course:` и `for sub in student:`): благодаря `__iter__()` позволяют напрямую перебирать студентов курса и работы студента без обращения к приватным полям.
- `"ST-001" in course`: благодаря `__contains__()` позволяет за O(1) проверить наличие студента на курсе по его идентификатору.

## Задание 5. Расширяемый журнал учебного курса

Создали файл `task_5.py` и реализовали систему учета активности студентов на основе иерархии событий, журнала `CourseJournal`, полиморфной функции `render_timeline()` и ленивых итерируемых представлений `ScoreView` и `FilteredJournalView`:

```python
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
        self._events: list[CourseEvent] =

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
```

### Практическое расширение

Добавили новый класс события `DeadlineEvent` (без изменения функции `render_timeline()`) и создали ленивое многоразовое представление `FilteredJournalView`, принимающее журнал и произвольный предикат:

```python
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
```

Проверили демонстрационный сценарий с тремя студентами, десятью событиями разных типов (включая две попытки сдачи одной работы и `DeadlineEvent`), выборками, срезами, `ScoreView` и `FilteredJournalView`:

```python
def is_high_score_submission(event: CourseEvent) -> bool:
    """Именованный предикат для отбора сдач с баллом не ниже 90."""
    return isinstance(event, SubmissionEvent) and event.submission.score >= 90.0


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
```

Полученный результат:

```text
--- Основной исполняемый блок ---
Сводка журнала: {'total': 10, 'AttendanceEvent': 3, 'SubmissionEvent': 4, 'CommentEvent': 2, 'DeadlineEvent': 1}

--- События студента ST-001 ---
[2026-05-10 10:00] Студент ST-001 присутствовал на занятии 'Итераторы в Python'
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 1, балл: 72.0)
[2026-05-10 10:00] Комментарий для ST-001 от Преподаватель: Нужно обработать StopIteration
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 2, балл: 94.0)

--- Только события сдачи работ (SubmissionEvent) ---
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 1, балл: 72.0)
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 2, балл: 94.0)
[2026-05-10 10:00] Студент ST-002 сдал lab_01 (попытка 1, балл: 88.0)
[2026-05-10 10:00] Студент ST-003 сдал lab_01 (попытка 1, балл: 91.0)

--- Срез журнала journal[3:6] ---
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 1, балл: 72.0)
[2026-05-10 10:00] Комментарий для ST-001 от Преподаватель: Нужно обработать StopIteration
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 2, балл: 94.0)

--- Полная временная шкала (включая DeadlineEvent) ---
[2026-05-10 10:00] Студент ST-001 присутствовал на занятии 'Итераторы в Python'
[2026-05-10 10:00] Студент ST-002 присутствовал на занятии 'Итераторы в Python'
[2026-05-10 10:00] Студент ST-003 отсутствовал на занятии 'Итераторы в Python'
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 1, балл: 72.0)
[2026-05-10 10:00] Комментарий для ST-001 от Преподаватель: Нужно обработать StopIteration
[2026-05-10 10:00] Студент ST-001 сдал lab_01 (попытка 2, балл: 94.0)
[2026-05-10 10:00] Студент ST-002 сдал lab_01 (попытка 1, балл: 88.0)
[2026-05-10 10:00] Студент ST-003 сдал lab_01 (попытка 1, балл: 91.0)
[2026-05-10 10:00] Комментарий для ST-002 от Преподаватель: Хорошая структура кода
[2026-05-10 10:00] Напоминание для ST-003: сдать lab_02 до 2026-05-20

--- Статистика по ScoreView (многоразовый обход) ---
Первый обход оценок: [72.0, 94.0, 88.0, 91.0]
Повторный обход оценок: [72.0, 94.0, 88.0, 91.0]
Средний балл по всем сдачам: 86.25

--- Фильтрация через FilteredJournalView ---
Именованный предикат (1-й обход): ['ST-001', 'ST-003']
Именованный предикат (2-й обход): ['ST-001', 'ST-003']
Lambda-предикат (события ST-003):
[2026-05-10 10:00] Студент ST-003 отсутствовал на занятии 'Итераторы в Python'
[2026-05-10 10:00] Студент ST-003 сдал lab_01 (попытка 1, балл: 91.0)
[2026-05-10 10:00] Напоминание для ST-003: сдать lab_02 до 2026-05-20
```

### Сравнение механизмов расширения поведения

1. Наследование (`CourseEvent` -> `SubmissionEvent`, `AttendanceEvent`, `CommentEvent`, `DeadlineEvent`):
- Где использовано: для создания семейства родственных типов событий с единым контрактом (`student_id` и `describe()`).
- Почему выбрано: позволяет полиморфно обрабатывать любые события в `render_timeline()` без проверок `isinstance` и легко добавлять новые типы событий (`DeadlineEvent`) без изменения существующего кода.

2. Композиция (`CourseJournal` хранит список `CourseEvent`; `SubmissionEvent` хранит `Submission`; `ScoreView` и `FilteredJournalView` хранят ссылку на `CourseJournal`):
- Где использовано: для объединения независимых сущностей в более сложные структуры.
- Почему выбрано: `CourseJournal` не является событием, а `ScoreView` не является журналом — они лишь используют данные журнала для своих задач. Композиция позволяет создавать разные представления над одним и тем же журналом без дублирования данных в памяти.

3. Протоколы Python (`__iter__`, `__len__`, `__getitem__` в `CourseJournal`, `ScoreView` и `FilteredJournalView`):
- Где использовано: для интеграции пользовательских классов в стандартные конструкции языка (`for`, `list()`, `sum()`, `len()`, срезы `journal[3:6]`).
- Почему выбрано: функция `render_timeline(events)` работает с любым объектом, поддерживающим протокол итерации — ей можно передать как сам `CourseJournal`, так и его срез или ленивое представление `FilteredJournalView`.

---

## Итоговый вывод

В ходе выполнения лабораторной работы мы изучили внутреннее устройство протокола итерации и объектной модели Python (Python Data Model). Реализация специальных методов (`__iter__`, `__next__`, `__len__`, `__contains__`, `__getitem__`, `__str__`, `__repr__`) позволяет пользовательским классам вести себя как встроенные типы данных языка и бесшовно взаимодействовать с циклом `for`, оператором `in` и функциями `len()`, `iter()`, `next()`, `sum()`, `list()`. Разделение итерируемого объекта и его итератора обеспечивает многоразовый и независимый обход коллекций, а применение генераторов и ленивых представлений позволяет обрабатывать большие объемы данных с минимальным расходом оперативной памяти O(1).
