# Творческое задание 2 — файловая почта

Практическая работа №8: поиск и сортировка файлов, SHA-256, упаковка ZIP с
`manifest.json`, безопасный приём пакета и выгрузка отчёта в CSV.

## Состав

| Файл | Назначение |
|---|---|
| `file_exchange_starter.py` | Основная программа и CLI |
| `tamper_demo.py` | Создание повреждённой копии пакета |
| `test_selfcheck.py` | Автотесты (9 тестов) |
| `test_log.txt` | Лог самопроверки и демонстрации обмена |
| `workspace/` | Пример обмена: пакет, повреждённая копия, inbox и report.csv |
| `zadanie_prakticheskaya_08.docx` | Условие работы |

## Быстрый старт

```bash
python file_exchange_starter.py prepare
python file_exchange_starter.py scan --pattern "*.txt"
python file_exchange_starter.py pack --file notes.txt --sender team_A --recipient team_B
python file_exchange_starter.py receive --package "workspace/outbox/team_A__team_B__notes.zip" --recipient team_B
python file_exchange_starter.py report
```

Проверка тестами:

```bash
python -m unittest test_selfcheck.py -v
```

Проверка защиты от подмены:

```bash
python tamper_demo.py "workspace/outbox/team_A__team_B__notes.zip"
python file_exchange_starter.py receive --package "workspace/outbox/corrupted_team_A__team_B__notes.zip" --recipient team_B
```

Последняя команда должна завершиться ошибкой `ValueError: SHA-256 не совпадает:
пакет повреждён`, а файл в `workspace/inbox` не должен появиться.

В папке `workspace/` уже лежит результат демонстрационного обмена:
`outbox/team_A__team_B__notes.zip`, его повреждённая копия и принятый
`inbox/notes.txt`. Полный вывод команд сохранён в `test_log.txt`.

## Что реализовано

* `scan_files(folder, pattern, min_size)` — обход `Path.rglob`, фильтрация по
  `fnmatch` и размеру, сортировка по имени и относительному пути.
* `sha256_file(path)` — SHA-256, файл читается блоками по 4096 байт.
* `create_package(...)` — манифест с отправителем, получателем, именем файла,
  размером, временем UTC и SHA-256; ZIP содержит `manifest.json` и `files/<имя>`.
* `receive_package(...)` — проверка имени файла, получателя, размера и SHA-256
  через `hmac.compare_digest`; запись только после проверок и только в новый файл
  режимом `xb`.
* `save_report(...)` — CSV с кодировкой `utf-8-sig`.

## Защита

* имя файла не может содержать `/`, `\` или быть `..`;
* чужой получатель отклоняется;
* несовпадение размера или SHA-256 отклоняется до записи;
* существующий файл в `inbox` не перезаписывается благодаря режиму `xb`.
