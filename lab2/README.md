# Лабораторная работа 2 — 30 задач по Python

Каждая задача — отдельный файл `zadN.py`: функция по условию задания плюс вызов
с примером из задания, чтобы результат было видно при запуске.

Запуск любого файла:

```bash
python3 zad1.py
```

| № | Файл | Функция | Что делает |
|:--|:--|:--|:--|
| 1 | `zad1.py` | `convert_types` | числа → строки, строки → числа, остальное → строка |
| 2 | `zad2.py` | `swap_values` | обмен двух значений без третьей переменной |
| 3 | `zad3.py` | `bool_transform` | приведение к True/False без bool() |
| 4 | `zad4.py` | `compound_operations` | все составные операции (+=, -=, *=, /=, //=, %=, **=) |
| 5 | `zad5.py` | `check_type` | проверка типа по имени через type().__name__ |
| 6 | `zad6.py` | `logical_and` | логическое И без and |
| 7 | `zad7.py` | `logical_or` | логическое ИЛИ без or |
| 8 | `zad8.py` | `is_between` | попадание в диапазон включительно |
| 9 | `zad9.py` | `print_even_numbers` | чётные числа от 1 до n (for) |
| 10 | `zad10.py` | `countdown_while` | обратный отсчёт (while) |
| 11 | `zad11.py` | `skip_multiples` | пропуск кратных через continue |
| 12 | `zad12.py` | `if_elif_else_chain` | знак числа через if-elif-else |
| 13 | `zad13.py` | `abs_value` | модуль числа без abs() |
| 14 | `zad14.py` | `binary_representation` | двоичное представление без bin() |
| 15 | `zad15.py` | `custom_round` | округление без round() |
| 16 | `zad16.py` | `find_max_min` | максимум и минимум без max()/min() |
| 17 | `zad17.py` | `all_true` | все элементы истинные, без all() |
| 18 | `zad18.py` | `any_true` | хотя бы один истинный, без any() |
| 19 | `zad19.py` | `custom_enumerate` | аналог enumerate() |
| 20 | `zad20.py` | `custom_filter` | аналог filter() |
| 21 | `zad21.py` | `custom_map` | аналог map() |
| 22 | `zad22.py` | `custom_zip` | аналог zip() |
| 23 | `zad23.py` | `custom_reversed` | разворот без reversed() и срезов |
| 24 | `zad24.py` | `custom_sorted` | сортировка пузырьком без sorted() |
| 25 | `zad25.py` | `sum_digits` | сумма цифр числа (while) |
| 26 | `zad26.py` | `count_vowels` | количество гласных без учёта регистра |
| 27 | `zad27.py` | `power` | возведение в степень циклом, без ** и pow() |
| 28 | `zad28.py` | `is_prime` | проверка на простое число |
| 29 | `zad29.py` | `factorial` | факториал циклом |
| 30 | `zad30.py` | `fibonacci` | n-е число Фибоначчи (for) |

## Особенности решений

- Где по условию запрещены встроенные функции — они не используются: `bool()`, `and`/`or`,
  `abs()`, `bin()`, `round()`, `max()`/`min()`, `all()`/`any()`, `enumerate()`, `filter()`,
  `map()`, `zip()`, `reversed()`, `sorted()`.
- Сортировка реализована пузырьком, разворот — циклом с конца, двоичное представление —
  делением на 2 с накоплением остатков.
- Учтены краевые случаи: `binary_representation(0)` → `"0"`, `factorial(0)` → `1`,
  `fibonacci(0/1)` → `0/1`, `custom_round(2.5, 0)` → `3.0`, отрицательные числа.
