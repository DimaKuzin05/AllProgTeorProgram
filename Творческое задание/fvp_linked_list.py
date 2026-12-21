# -*- coding: utf-8 -*-
"""
Практическая работа: «Работа со списками в функциональном стиле» (ФВП).

Односвязный список построен на замыканиях (функциях высшего порядка):
пара (голова, хвост) представляется функцией-селектором, а не классом,
списком или кортежем. Элементы списка неизменяемы: все операции создают
новый список, не изменяя старый.

Пустой список — EMPTY (None). Узел списка всегда является функцией,
поэтому EMPTY нельзя спутать с узлом.

Запуск самопроверки:
    python fvp_linked_list.py
"""

EMPTY = None


# ---------------------------------------------------------------------------
# 2.1. pair(head, tail), head(lst), tail(lst)
# ---------------------------------------------------------------------------

def pair(head, tail):
    """Создать элемент списка (голова, хвост) без ветвлений.

    Пара хранится как замыкание: функция, принимающая селектор.
    Никаких классов, списков и кортежей для представления узла не используется.
    """
    return lambda selector: selector(head, tail)


def head(lst):
    """Вернуть голову (первый элемент) непустого списка."""
    if lst is EMPTY:
        raise IndexError("head() от пустого списка")
    return lst(lambda h, t: h)


def tail(lst):
    """Вернуть хвост (список без первого элемента) непустого списка."""
    if lst is EMPTY:
        raise IndexError("tail() от пустого списка")
    return lst(lambda h, t: t)


def is_empty(lst):
    """Проверить, пуст ли список."""
    return lst is EMPTY


# ---------------------------------------------------------------------------
# 2.2. make_list(*args)
# ---------------------------------------------------------------------------

def make_list(*args):
    """Создать список из аргументов, сохраняя их порядок."""
    lst = EMPTY
    for value in reversed(args):
        lst = pair(value, lst)
    return lst


# ---------------------------------------------------------------------------
# 2.3. list_to_string(lst)
# ---------------------------------------------------------------------------

def list_to_string(lst):
    """Вернуть строковое представление списка в стиле Scheme: (1 2 3).

    Пустой список представляется строкой "()".
    """
    if is_empty(lst):
        return "()"
    body = foldl(lambda acc, x: f"{acc} {x}", lst, "")
    return "(" + body[1:] + ")"


# ---------------------------------------------------------------------------
# 2.4. list_range(low, high)
# ---------------------------------------------------------------------------

def list_range(low, high):
    """Список чисел от low до high включительно (low <= high)."""
    if low > high:
        return EMPTY
    return pair(low, list_range(low + 1, high))


# ---------------------------------------------------------------------------
# 2.5. foldl(func, lst, acc)
# ---------------------------------------------------------------------------

def foldl(func, lst, acc):
    """Левая свёртка списка: func(func(func(acc, x1), x2), ...).

    Функция func получает (аккумулятор, элемент). Реализована циклом,
    чтобы не упираться в предел рекурсии Python на длинных списках.
    """
    while not is_empty(lst):
        acc = func(acc, head(lst))
        lst = tail(lst)
    return acc


# ---------------------------------------------------------------------------
# 2.6. list_sum(lst)
# ---------------------------------------------------------------------------

def list_sum(lst):
    """Сумма элементов списка через foldl."""
    return foldl(lambda acc, x: acc + x, lst, 0)


# ---------------------------------------------------------------------------
# 2.7. fact(n)
# ---------------------------------------------------------------------------

def fact(n):
    """Факториал n! через foldl и list_range. fact(0) == 1."""
    if n < 0:
        raise ValueError("fact() определён только для n >= 0")
    return foldl(lambda acc, x: acc * x, list_range(1, n), 1)


# ---------------------------------------------------------------------------
# 2.8. list_to_py(lst)
# ---------------------------------------------------------------------------

def list_to_py(lst):
    """Преобразовать функциональный список в обычный список Python."""
    return foldl(lambda acc, x: acc + [x], lst, [])


# ---------------------------------------------------------------------------
# 2.9. list_reverse(lst)
# ---------------------------------------------------------------------------

def list_reverse(lst):
    """Развернуть список через foldl."""
    return foldl(lambda acc, x: pair(x, acc), lst, EMPTY)


# ---------------------------------------------------------------------------
# 2.10. foldr(func, lst, acc)
# ---------------------------------------------------------------------------

def foldr(func, lst, acc):
    """Правая свёртка: func(x1, func(x2, ... func(xn, acc) ...)).

    Функция func получает (элемент, аккумулятор).
    """
    if is_empty(lst):
        return acc
    return func(head(lst), foldr(func, tail(lst), acc))


# ---------------------------------------------------------------------------
# 2.11. list_map(func, lst)
# ---------------------------------------------------------------------------

def list_map(func, lst):
    """Аналог map на основе foldr."""
    return foldr(lambda x, acc: pair(func(x), acc), lst, EMPTY)


# ---------------------------------------------------------------------------
# 2.12. list_filter(pred, lst)
# ---------------------------------------------------------------------------

def list_filter(pred, lst):
    """Аналог filter на основе foldr."""
    return foldr(lambda x, acc: pair(x, acc) if pred(x) else acc, lst, EMPTY)


# ---------------------------------------------------------------------------
# 2.13. sum_odd_squares(lst)
# ---------------------------------------------------------------------------

def sum_odd_squares(lst):
    """Сумма квадратов нечётных элементов через list_filter, list_map, list_sum."""
    odds = list_filter(lambda x: x % 2 != 0, lst)
    squares = list_map(lambda x: x * x, odds)
    return list_sum(squares)


# ---------------------------------------------------------------------------
# 2.14. list_concat(lst1, lst2)
# ---------------------------------------------------------------------------

def list_concat(lst1, lst2):
    """Соединить два списка: элементы lst1, затем элементы lst2."""
    return foldr(lambda x, acc: pair(x, acc), lst1, lst2)


# ---------------------------------------------------------------------------
# 2.15. list_replace(lst, index, value)
# ---------------------------------------------------------------------------

def list_replace(lst, index, value):
    """Заменить элемент с индексом index (с нуля) на value.

    Возвращает новый список; исходный список не изменяется.
    """
    if index < 0:
        raise IndexError("Индекс должен быть неотрицательным")
    if is_empty(lst):
        raise IndexError("Индекс вне диапазона списка")
    if index == 0:
        return pair(value, tail(lst))
    return pair(head(lst), list_replace(tail(lst), index - 1, value))


# ---------------------------------------------------------------------------
# Самопроверка и демонстрация
# ---------------------------------------------------------------------------

def _self_test():
    xs = make_list(1, 2, 3, 4, 5)

    # 2.1
    assert head(xs) == 1
    assert list_to_py(tail(xs)) == [2, 3, 4, 5]
    assert head(pair(10, EMPTY)) == 10
    assert tail(pair(10, EMPTY)) is EMPTY
    assert is_empty(EMPTY)

    # 2.2
    assert list_to_py(make_list()) == []
    assert list_to_py(make_list("a", "b")) == ["a", "b"]

    # 2.3
    assert list_to_string(xs) == "(1 2 3 4 5)"
    assert list_to_string(EMPTY) == "()"

    # 2.4
    assert list_to_py(list_range(1, 5)) == [1, 2, 3, 4, 5]
    assert list_to_py(list_range(3, 3)) == [3]
    assert list_to_py(list_range(5, 1)) == []

    # 2.5, 2.6
    assert foldl(lambda acc, x: acc - x, xs, 0) == -15
    assert list_sum(xs) == 15
    assert list_sum(EMPTY) == 0

    # 2.7
    assert fact(0) == 1
    assert fact(1) == 1
    assert fact(5) == 120

    # 2.8, 2.9
    assert list_to_py(list_reverse(xs)) == [5, 4, 3, 2, 1]
    assert list_to_py(list_reverse(EMPTY)) == []

    # 2.10
    assert foldr(lambda x, acc: x - acc, xs, 0) == 1 - (2 - (3 - (4 - (5 - 0))))
    assert foldr(lambda x, acc: acc + [x], xs, []) == [5, 4, 3, 2, 1]

    # 2.11, 2.12
    assert list_to_py(list_map(lambda x: x * 2, xs)) == [2, 4, 6, 8, 10]
    assert list_to_py(list_filter(lambda x: x % 2 == 0, xs)) == [2, 4]

    # 2.13
    assert sum_odd_squares(xs) == 1 + 9 + 25 == 35
    assert sum_odd_squares(make_list(2, 4)) == 0

    # 2.14
    assert list_to_py(list_concat(make_list(1, 2), make_list(3, 4))) == [1, 2, 3, 4]
    assert list_to_py(list_concat(EMPTY, xs)) == [1, 2, 3, 4, 5]
    assert list_to_py(list_concat(xs, EMPTY)) == [1, 2, 3, 4, 5]

    # 2.15
    changed = list_replace(xs, 2, 99)
    assert list_to_py(changed) == [1, 2, 99, 4, 5]
    assert list_to_py(xs) == [1, 2, 3, 4, 5]  # исходный список не изменился
    assert list_to_py(list_replace(make_list(7), 0, 8)) == [8]
    for bad_index in (-1, 5):
        try:
            list_replace(xs, bad_index, 0)
        except IndexError:
            pass
        else:
            raise AssertionError("Ожидался IndexError")

    # Демонстрация
    print("Исходный список:       ", list_to_string(xs))
    print("Развёрнутый:           ", list_to_string(list_reverse(xs)))
    print("Квадраты:              ", list_to_string(list_map(lambda x: x * x, xs)))
    print("Чётные:                ", list_to_string(list_filter(lambda x: x % 2 == 0, xs)))
    print("Сумма квадратов нечётных:", sum_odd_squares(xs))
    print("5! =                   ", fact(5))
    print("Замена индекса 2 на 99:", list_to_string(changed))
    print("Все проверки пройдены.")


if __name__ == "__main__":
    _self_test()
