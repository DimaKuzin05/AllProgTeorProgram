# -*- coding: utf-8 -*-
"""Самопроверка файловой почты: 9 тестов."""
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from file_exchange_starter import (
    create_package,
    receive_package,
    save_report,
    scan_files,
    sha256_file,
)
from tamper_demo import make_corrupted_copy


class FileExchangeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        (self.data / "a.txt").write_text("привет", encoding="utf-8")
        (self.data / "b.bin").write_bytes(b"\x00\x01\xff")
        (self.data / "nested").mkdir()
        (self.data / "nested" / "a.txt").write_text("вложенный файл", encoding="utf-8")
        (self.data / "nested" / "c.txt").write_text("другая строка", encoding="utf-8")

    def test_01_scan_filters_and_sorting(self):
        rows = scan_files(self.data, "*.txt")
        self.assertEqual([row["name"] for row in rows], ["a.txt", "a.txt", "c.txt"])
        self.assertEqual(
            [row["relative_path"] for row in rows],
            ["a.txt", "nested/a.txt", "nested/c.txt"],
        )
        self.assertEqual(set(rows[0]), {"name", "relative_path", "size_bytes", "modified"})
        self.assertTrue(all(row["name"].endswith(".txt") for row in rows))

    def test_02_scan_min_size(self):
        rows = scan_files(self.data, "*.txt", min_size=20)
        self.assertEqual(
            [row["relative_path"] for row in rows],
            ["nested/a.txt", "nested/c.txt"],
        )

    def test_03_sha256(self):
        for name in ("a.txt", "b.bin"):
            path = self.data / name
            self.assertEqual(
                sha256_file(path),
                hashlib.sha256(path.read_bytes()).hexdigest(),
            )

    def test_04_package_manifest_and_receive(self):
        outbox = self.root / "outbox"
        inbox = self.root / "inbox"
        package = create_package(self.data / "a.txt", "team_A", "team_B", outbox)

        self.assertEqual(package.name, "team_A__team_B__a.zip")
        with ZipFile(package, "r") as archive:
            manifest = json.loads(archive.read("manifest.json"))
            self.assertIn("files/a.txt", archive.namelist())
        self.assertEqual(manifest["sender"], "team_A")
        self.assertEqual(manifest["recipient"], "team_B")
        self.assertEqual(manifest["filename"], "a.txt")
        self.assertEqual(manifest["size_bytes"], (self.data / "a.txt").stat().st_size)
        self.assertEqual(manifest["sha256"], sha256_file(self.data / "a.txt"))

        result = receive_package(package, inbox, "team_B")
        self.assertEqual(result, inbox / "a.txt")
        self.assertEqual(result.read_bytes(), (self.data / "a.txt").read_bytes())

    def test_05_corrupted_package_is_rejected(self):
        outbox = self.root / "outbox"
        inbox = self.root / "inbox"
        package = create_package(self.data / "a.txt", "team_A", "team_B", outbox)
        corrupted = make_corrupted_copy(package)

        with self.assertRaises(ValueError):
            receive_package(corrupted, inbox, "team_B")
        self.assertFalse((inbox / "a.txt").exists())

    def test_06_existing_file_is_not_overwritten(self):
        outbox = self.root / "outbox"
        inbox = self.root / "inbox"
        inbox.mkdir()
        (inbox / "a.txt").write_text("старое содержимое", encoding="utf-8")
        package = create_package(self.data / "a.txt", "team_A", "team_B", outbox)

        with self.assertRaises(FileExistsError):
            receive_package(package, inbox, "team_B")
        self.assertEqual((inbox / "a.txt").read_text(encoding="utf-8"), "старое содержимое")

    def test_07_wrong_recipient_is_rejected(self):
        outbox = self.root / "outbox"
        inbox = self.root / "inbox"
        package = create_package(self.data / "a.txt", "team_A", "team_B", outbox)

        with self.assertRaises(ValueError):
            receive_package(package, inbox, "team_C")
        self.assertFalse((inbox / "a.txt").exists())

    def test_08_path_traversal_is_rejected(self):
        inbox = self.root / "inbox"
        content = b"bad"
        manifest = {
            "version": 1,
            "sender": "team_A",
            "recipient": "team_B",
            "filename": "../escape.txt",
            "size_bytes": len(content),
            "created_utc": "2026-01-01T00:00:00+00:00",
            "sha256": hashlib.sha256(content).hexdigest(),
        }
        bad_package = self.root / "bad.zip"
        with ZipFile(bad_package, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest))
            archive.writestr("files/escape.txt", content)

        with self.assertRaises(ValueError):
            receive_package(bad_package, inbox, "team_B")
        self.assertFalse((self.root / "escape.txt").exists())

    def test_09_report_csv(self):
        items = scan_files(self.data, "*.txt")
        report = self.root / "report.csv"
        save_report(items, report)

        with report.open("r", encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(
            list(rows[0].keys()),
            ["name", "relative_path", "size_bytes", "modified"],
        )
        self.assertEqual(len(rows), len(items))
        self.assertEqual([row["relative_path"] for row in rows],
                         ["a.txt", "nested/a.txt", "nested/c.txt"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
