"""How a Task looks to API clients."""

from http import HTTPStatus
from typing import Any

from app.core.http import Response
from app.models import Task
from app.views.json_view import render_json


def serialize(task: Task) -> dict[str, Any]:
    return {
        "id": task.id,
        "title": task.title,
        "done": task.done,
        "created_at": task.created_at.isoformat(),
    }


def render_task(task: Task, status: HTTPStatus = HTTPStatus.OK) -> Response:
    return render_json({"data": serialize(task)}, status)


def render_task_list(tasks: list[Task]) -> Response:
    return render_json({"data": [serialize(task) for task in tasks], "count": len(tasks)})
