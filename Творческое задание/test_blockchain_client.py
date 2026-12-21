# -*- coding: utf-8 -*-
"""Тесты блокчейн-клиента на локальном мок-сервере (без сети преподавателя)."""
import hashlib
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import student_client_task as client

ZERO = "0" * 64
GENESIS = {
    "index": 0,
    "timestamp": 0,
    "data": "Genesis",
    "surname": "",
    "group": "",
    "prev_hash": ZERO,
    "nonce": 0,
}
GENESIS["hash"] = hashlib.sha256(
    "0|{}|Genesis|0|0".format(ZERO).encode("utf-8")
).hexdigest()

CHAIN = [dict(GENESIS)]


class MockBlockchainHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/last_block":
            self._send_json(200, CHAIN[-1])
        elif self.path == "/chain":
            self._send_json(200, {"chain": CHAIN})
        else:
            self._send_json(404, {})

    def do_POST(self):
        if self.path != "/add_block":
            self._send_json(404, {})
            return

        length = int(self.headers.get("Content-Length", "0"))
        block = json.loads(self.rfile.read(length))
        last = CHAIN[-1]
        header = "{}|{}|{}|{}|{}".format(
            block["index"], block["prev_hash"], block["data"],
            block["timestamp"], block["nonce"],
        )
        expected_hash = hashlib.sha256(header.encode("utf-8")).hexdigest()

        if block["prev_hash"] != last["hash"] or block["index"] != last["index"] + 1:
            self._send_json(409, {"accepted": False, "reason": "conflict"})
            return
        if block["hash"] != expected_hash or not block["hash"].startswith("0" * 4):
            self._send_json(400, {"accepted": False, "reason": "bad hash/pow"})
            return

        CHAIN.append(block)
        self._send_json(201, {
            "accepted": True,
            "index": block["index"],
            "chain_length": len(CHAIN),
        })


class BlockchainClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), MockBlockchainHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        CHAIN[:] = [dict(GENESIS)]

    def test_01_calc_hash_and_to_dict(self):
        block = client.Block(
            1, "Кузин", "ОКБП-401", ZERO,
            message="тест", timestamp=0, nonce=0,
        )
        expected = hashlib.sha256(block.header().encode("utf-8")).hexdigest()
        self.assertEqual(block.calc_hash(), expected)
        block.hash = expected
        data = block.to_dict()
        self.assertEqual(
            set(data),
            {"index", "timestamp", "data", "surname", "group",
             "prev_hash", "nonce", "hash"},
        )
        self.assertEqual(data["surname"], "Кузин")
        self.assertEqual(data["group"], "ОКБП-401")

    def test_02_mine_proof_of_work(self):
        block = client.Block(1, "Кузин", "ОКБП-401", ZERO, timestamp=0)
        nonce, digest = block.mine()
        self.assertTrue(digest.startswith("0000"))
        self.assertEqual(block.hash, digest)
        self.assertEqual(block.calc_hash(), digest)
        self.assertEqual(nonce, block.nonce)

    def test_03_create_block(self):
        student = client.StudentClient("127.0.0.1:1", "Кузин", "ОКБП-401")
        last = {"index": 0, "hash": ZERO}
        block = student.create_block(last, "сообщение")
        self.assertEqual(block.index, 1)
        self.assertEqual(block.prev_hash, ZERO)
        self.assertEqual(block.surname, "Кузин")
        self.assertEqual(block.group, "ОКБП-401")
        self.assertEqual(block.message, "сообщение")

    def test_04_submit_to_mock_server(self):
        student = client.StudentClient(
            "http://127.0.0.1:{}".format(self.port),
            "Кузин", "ОКБП-401",
        )
        student.run("Мой блок на ООП")
        self.assertEqual(len(CHAIN), 2)
        block = CHAIN[-1]
        self.assertEqual(block["surname"], "Кузин")
        self.assertEqual(block["group"], "ОКБП-401")
        self.assertTrue(block["hash"].startswith("0000"))
        self.assertEqual(block["prev_hash"], GENESIS["hash"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
