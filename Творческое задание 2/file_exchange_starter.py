# -*- coding: utf-8 -*-
"""Творческое задание 2. Файловая почта: поиск, сортировка и безопасный обмен.

Практическая работа №8. Реализованы:
  * сканирование каталога с фильтрами и сортировкой;
  * потоковое вычисление SHA-256;
  * упаковка файла в ZIP с manifest.json;
  * проверка и безопасный приём пакета без перезаписи;
  * выгрузка результатов сканирования в CSV.

Команды:
    python file_exchange_starter.py prepare
    python file_exchange_starter.py scan --pattern "*.txt" --min-size 100
    python file_exchange_starter.py pack --file notes.txt --sender team_A --recipient team_B
    python file_exchange_starter.py receive --package путь.zip --recipient team_B
    python file_exchange_starter.py report
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import hashlib
import hmac
import json
from datetime import datetime, timezone
from pathlib import Path
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = BASE_DIR / "workspace"
DATA_DIR = WORKSPACE / "data"
OUTBOX_DIR = WORKSPACE / "outbox"
INBOX_DIR = WORKSPACE / "inbox"
REPORT_PATH = WORKSPACE / "report.csv"

MANIFEST_NAME = "manifest.json"
CHUNK_SIZE = 4096
REPORT_FIELDS = ("name", "relative_path", "size_bytes", "modified")


def prepare() -> None:
    """Создать учебные каталоги и файлы для работы с файловой почтой."""
    for folder in (DATA_DIR, OUTBOX_DIR, INBOX_DIR, DATA_DIR / "nested"):
        folder.mkdir(parents=True, exist_ok=True)

    samples = {
        DATA_DIR / "notes.txt": "Заметка: файловая почта\nUTF-8: привет!\n",
        DATA_DIR / "log.txt": "2026-01-10;start\n2026-01-10;finish\n",
        DATA_DIR / "nested" / "task.txt": "Задание для соседней команды\n",
    }
    for path, content in samples.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")

    binary_path = DATA_DIR / "sample.bin"
    if not binary_path.exists():
        binary_path.write_bytes(bytes([0, 1, 2, 254, 255]))

    print("Создана учебная структура:", WORKSPACE)


def scan_files(folder, pattern: str = "*", min_size: int = 0) -> list[dict]:
    """Найти файлы в каталоге и вернуть отсортированный список атрибутов.

    Учитываются только обычные файлы, имя которых подходит к pattern, а размер
    не меньше min_size. Сортировка — по имени, затем по относительному пути.
    """
    folder = Path(folder)
    if not folder.is_dir():
        raise NotADirectoryError("Каталог не найден: {}".format(folder))

    result = []
    for path in folder.rglob("*"):
        if not path.is_file():
            continue
        if not fnmatch.fnmatch(path.name, pattern):
            continue
        info = path.stat()
        if info.st_size < min_size:
            continue
        result.append({
            "name": path.name,
            "relative_path": path.relative_to(folder).as_posix(),
            "size_bytes": info.st_size,
            "modified": datetime.fromtimestamp(info.st_mtime).isoformat(
                timespec="seconds"
            ),
        })

    result.sort(key=lambda row: (row["name"], row["relative_path"]))
    return result


def sha256_file(path) -> str:
    """Вернуть SHA-256 файла, читая его блоками по CHUNK_SIZE байт."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while True:
            chunk = stream.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _check_team_name(value, field_name: str) -> None:
    """Имя команды должно быть идентификатором Python: team_A, team_B и т. п."""
    if not isinstance(value, str) or not value.isidentifier():
        raise ValueError(
            "{}: имя команды должно состоять из букв, цифр и _, "
            "начинаться с буквы или _".format(field_name)
        )


def _safe_filename(name) -> str:
    """Проверить, что имя файла не содержит путь и не является '.' или '..'."""
    if not isinstance(name, str) or not name or name in {".", ".."}:
        raise ValueError("Пустое или недопустимое имя файла: {!r}".format(name))
    if "/" in name or "\\" in name or "\x00" in name or Path(name).name != name:
        raise ValueError("Имя файла не должно содержать путь: {!r}".format(name))
    return name


def create_package(source, sender: str, recipient: str, outbox=OUTBOX_DIR) -> Path:
    """Создать ZIP-пакет с manifest.json и файлом source.

    Возвращает путь к созданному архиву. Имя архива:
        <sender>__<recipient>__<stem исходного файла>.zip
    Существующий архив не перезаписывается.
    """
    _check_team_name(sender, "sender")
    _check_team_name(recipient, "recipient")

    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError("Исходный файл не найден: {}".format(source))

    outbox = Path(outbox)
    outbox.mkdir(parents=True, exist_ok=True)
    target = outbox / "{}__{}__{}.zip".format(sender, recipient, source.stem)

    manifest = {
        "version": 1,
        "sender": sender,
        "recipient": recipient,
        "filename": source.name,
        "size_bytes": source.stat().st_size,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": sha256_file(source),
    }

    try:
        with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
            archive.writestr(
                MANIFEST_NAME,
                json.dumps(manifest, ensure_ascii=False, indent=2),
            )
            archive.write(source, arcname="files/" + source.name)
    except FileExistsError:
        raise FileExistsError("Пакет уже существует: {}".format(target)) from None

    return target


def _read_package(package):
    """Прочитать manifest и содержимое файла из ZIP, проверив структуру архива."""
    package = Path(package)
    try:
        with ZipFile(package, "r") as archive:
            try:
                manifest_bytes = archive.read(MANIFEST_NAME)
            except KeyError as error:
                raise ValueError("В пакете нет manifest.json") from error

            try:
                manifest = json.loads(manifest_bytes.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as error:
                raise ValueError("manifest.json содержит некорректный JSON") from error

            if not isinstance(manifest, dict):
                raise ValueError("manifest.json должен содержать объект")

            filename = _safe_filename(manifest.get("filename"))
            try:
                content = archive.read("files/" + filename)
            except KeyError as error:
                raise ValueError(
                    "В пакете нет файла files/{}".format(filename)
                ) from error
    except BadZipFile as error:
        raise ValueError("Пакет не является корректным ZIP-архивом") from error

    return manifest, content


def receive_package(package, inbox=INBOX_DIR, recipient=None) -> Path:
    """Проверить пакет и сохранить файл в inbox без перезаписи.

    Проверяются имя файла, адресат, размер и SHA-256. Файл записывается только
    после успешных проверок и только в новый файл (режим xb).
    """
    manifest, content = _read_package(package)
    filename = _safe_filename(manifest.get("filename"))

    manifest_recipient = manifest.get("recipient")
    if recipient is not None and manifest_recipient != recipient:
        raise ValueError(
            "Пакет предназначен команде {!r}".format(manifest_recipient)
        )

    declared_size = manifest.get("size_bytes")
    if not isinstance(declared_size, int) or declared_size != len(content):
        raise ValueError("Размер файла не совпадает с манифестом")

    declared_hash = manifest.get("sha256")
    actual_hash = hashlib.sha256(content).hexdigest()
    if not isinstance(declared_hash, str) or not hmac.compare_digest(
        actual_hash, declared_hash
    ):
        raise ValueError("SHA-256 не совпадает: пакет повреждён")

    inbox = Path(inbox)
    inbox.mkdir(parents=True, exist_ok=True)
    destination = inbox / filename
    try:
        with destination.open("xb") as stream:
            stream.write(content)
    except FileExistsError:
        raise FileExistsError(
            "Файл уже существует в inbox: {}".format(destination)
        ) from None
    return destination


def save_report(items, path) -> None:
    """Сохранить список файлов в CSV с кодировкой utf-8-sig."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(REPORT_FIELDS))
        writer.writeheader()
        for item in items:
            writer.writerow({field: item[field] for field in REPORT_FIELDS})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Файловая почта: практическая работа №8")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("prepare", help="создать учебные каталоги и файлы")

    scan = commands.add_parser("scan", help="показать файлы в workspace/data")
    scan.add_argument("--pattern", default="*", help="шаблон имени файла")
    scan.add_argument("--min-size", type=int, default=0, help="минимальный размер, байт")

    pack = commands.add_parser("pack", help="упаковать файл в ZIP для команды")
    pack.add_argument("--file", default="notes.txt", help="файл из workspace/data")
    pack.add_argument("--sender", required=True)
    pack.add_argument("--recipient", required=True)

    receive = commands.add_parser("receive", help="проверить и принять ZIP-пакет")
    receive.add_argument("--package", required=True)
    receive.add_argument("--recipient", required=True)

    commands.add_parser("report", help="сохранить отчёт workspace/report.csv")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "prepare":
        prepare()
    elif args.command == "scan":
        rows = scan_files(DATA_DIR, args.pattern, args.min_size)
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif args.command == "pack":
        package = create_package(DATA_DIR / args.file, args.sender, args.recipient)
        print("Создан пакет:", package)
    elif args.command == "receive":
        destination = receive_package(args.package, INBOX_DIR, args.recipient)
        print("Принято:", destination)
    elif args.command == "report":
        rows = scan_files(DATA_DIR)
        save_report(rows, REPORT_PATH)
        print("Отчёт сохранён: {} (файлов: {})".format(REPORT_PATH, len(rows)))


if __name__ == "__main__":
    main()
