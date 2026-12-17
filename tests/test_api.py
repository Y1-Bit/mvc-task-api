"""End-to-end tests: start a real server and talk to it over HTTP."""

import json
import threading
import unittest
import urllib.request
from http import HTTPStatus
from urllib.error import HTTPError

from app.core.server import AppServer
from app.main import create_app
from app.models import Database


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db = Database(":memory:")
        cls.server = AppServer(("127.0.0.1", 0), create_app(cls.db))  # port 0 = any free port
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.db.close()

    def call(self, method: str, path: str, payload: dict | None = None) -> tuple[int, dict | None]:
        data = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(self.base_url + path, data=data, method=method)
        request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request) as response:
                status, raw = response.status, response.read()
        except HTTPError as error:
            with error:
                status, raw = error.code, error.read()
        return status, json.loads(raw) if raw else None

    def test_full_task_lifecycle(self) -> None:
        status, created = self.call("POST", "/tasks", {"title": "Teach MVC"})
        self.assertEqual(status, HTTPStatus.CREATED)
        task_id = created["data"]["id"]

        status, listing = self.call("GET", "/tasks")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertIn(task_id, [t["id"] for t in listing["data"]])

        status, updated = self.call("PATCH", f"/tasks/{task_id}", {"done": True})
        self.assertEqual(status, HTTPStatus.OK)
        self.assertTrue(updated["data"]["done"])

        status, _ = self.call("DELETE", f"/tasks/{task_id}")
        self.assertEqual(status, HTTPStatus.NO_CONTENT)

        status, _ = self.call("GET", f"/tasks/{task_id}")
        self.assertEqual(status, HTTPStatus.NOT_FOUND)

    def test_unknown_route_returns_404(self) -> None:
        status, payload = self.call("GET", "/nope")
        self.assertEqual(status, HTTPStatus.NOT_FOUND)
        self.assertEqual(payload["error"]["message"], "Not found.")

    def test_wrong_method_returns_405(self) -> None:
        status, _ = self.call("DELETE", "/tasks")
        self.assertEqual(status, HTTPStatus.METHOD_NOT_ALLOWED)


if __name__ == "__main__":
    unittest.main()
