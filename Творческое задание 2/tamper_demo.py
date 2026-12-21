# -*- coding: utf-8 -*-
"""Создать повреждённую копию учебного ZIP-пакета для проверки защиты.

Использование:
    python tamper_demo.py путь_к_пакету.zip

Оригинальный архив не изменяется; рядом создаётся файл
corrupted_<исходное имя>.zip, в котором изменён ровно один байт содержимого.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def make_corrupted_copy(source, destination=None) -> Path:
    """Сделать копию пакета с испорченным содержимым файла."""
    source = Path(source)
    if destination is None:
        destination = source.with_name("corrupted_" + source.name)
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError("Тестовая копия уже существует: {}".format(destination))

    with ZipFile(source, "r") as archive:
        manifest_bytes = archive.read("manifest.json")
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        entry = "files/" + manifest["filename"]
        content = archive.read(entry)

    if content:
        corrupted = bytes([content[0] ^ 1]) + content[1:]
    else:
        corrupted = b"!"

    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", manifest_bytes)
        archive.writestr(entry, corrupted)

    return destination


def main() -> None:
    if len(sys.argv) != 2:
        print("Использование: python tamper_demo.py путь_к_пакету.zip")
        raise SystemExit(2)

    destination = make_corrupted_copy(sys.argv[1])
    print("Создан повреждённый тестовый пакет:", destination)
    print("Исходный пакет не изменён.")


if __name__ == "__main__":
    main()
