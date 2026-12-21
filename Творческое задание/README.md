# Творческое задание

В папке два выполненных задания.

## 1. Работа со списками в функциональном стиле (ФВП)

Файл: `fvp_linked_list.py`  
Условие: `FVP.docx`

Односвязный список представлен замыканиями (функциями высшего порядка), без
классов, обычных списков и кортежей. Реализованы пункты 2.1–2.15: `pair`,
`head`, `tail`, `make_list`, `list_to_string`, `list_range`, `foldl`, `list_sum`,
`fact`, `list_to_py`, `list_reverse`, `foldr`, `list_map`, `list_filter`,
`sum_odd_squares`, `list_concat`, `list_replace`.

Запуск самопроверки:

```bash
python fvp_linked_list.py
```

## 2. Блокчейн-клиент на ООП

Файл: `student_client_task.py`  
Условие: `zadanie_blockchain_oop.docx`

Реализованы классы `Block` и `StudentClient`: SHA-256, Proof-of-Work с четырьмя
нулями, манифест блока, создание блока с позиционными и именованными
аргументами, отправка на сервер преподавателя. В блоке указаны фамилия
**Кузин** и группа **ОКБП-401**.

Проверка без сервера преподавателя (локальный мок-сервер):

```bash
pip install requests
python -m unittest test_blockchain_client.py -v
```

Запуск реального обмена с сервером преподавателя:

```bash
python student_client_task.py
```

Сервер по умолчанию — `http://127.0.0.1:5000`; при необходимости адрес меняется
в `StudentClient(server_url=..., ...)` в конце файла `student_client_task.py`.
