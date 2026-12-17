"""Controller tests: call actions directly with Request objects, no server needed."""

import json
import unittest
from http import HTTPStatus

from app.controllers.task_controller import TaskController
from app.core.http import Request
from app.models import Database, Task, TaskRepository


def body(response) -> dict:
    return json.loads(response.body)


class TaskControllerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = Database(":memory:")
        self.repo = TaskRepository(self.db)
        self.controller = TaskController(self.repo)

    def tearDown(self) -> None:
        self.db.close()

    def test_create_returns_201(self) -> None:
        request = Request(method="POST", path="/tasks", body=b'{"title": "Read docs"}')
        response = self.controller.create(request)
        self.assertEqual(response.status, HTTPStatus.CREATED)
        self.assertEqual(body(response)["data"]["title"], "Read docs")

    def test_create_with_invalid_json_returns_400(self) -> None:
        response = self.controller.create(Request(method="POST", path="/tasks", body=b"{oops"))
        self.assertEqual(response.status, HTTPStatus.BAD_REQUEST)

    def test_create_with_missing_title_returns_422(self) -> None:
        response = self.controller.create(Request(method="POST", path="/tasks", body=b"{}"))
        self.assertEqual(response.status, HTTPStatus.UNPROCESSABLE_CONTENT)
        self.assertIn("title", body(response)["error"]["details"])

    def test_index_rejects_bad_filter(self) -> None:
        request = Request(method="GET", path="/tasks", query={"done": ["maybe"]})
        self.assertEqual(self.controller.index(request).status, HTTPStatus.BAD_REQUEST)

    def test_show_unknown_task_returns_404(self) -> None:
        response = self.controller.show(Request(method="GET", path="/tasks/99"), task_id=99)
        self.assertEqual(response.status, HTTPStatus.NOT_FOUND)

    def test_update_marks_task_done(self) -> None:
        task = self.repo.add(Task(title="Ship it"))
        request = Request(method="PATCH", path=f"/tasks/{task.id}", body=b'{"done": true}')
        response = self.controller.update(request, task_id=task.id)
        self.assertEqual(response.status, HTTPStatus.OK)
        self.assertTrue(body(response)["data"]["done"])


if __name__ == "__main__":
    unittest.main()
