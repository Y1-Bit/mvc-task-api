from http import HTTPStatus
from typing import Any

from app.core.http import BadRequest, Request, Response
from app.models import Task, TaskRepository, ValidationError
from app.views import task_view
from app.views.json_view import render_error, render_no_content


class TaskController:
    def __init__(self, tasks: TaskRepository) -> None:
        self.tasks = tasks

    # GET /tasks?done=true|false
    def index(self, request: Request) -> Response:
        match request.query.get("done"):
            case None:
                done = None
            case ["true"]:
                done = True
            case ["false"]:
                done = False
            case _:
                return render_error(HTTPStatus.BAD_REQUEST, "'done' must be 'true' or 'false'.")
        return task_view.render_task_list(self.tasks.all(done=done))

    # GET /tasks/{task_id}
    def show(self, request: Request, task_id: int) -> Response:
        task = self.tasks.get(task_id)
        if task is None:
            return self._not_found(task_id)
        return task_view.render_task(task)

    # POST /tasks
    def create(self, request: Request) -> Response:
        try:
            payload = self._payload(request)
            task = self.tasks.add(
                Task(title=payload.get("title", ""), done=payload.get("done", False))
            )
        except BadRequest as exc:
            return render_error(HTTPStatus.BAD_REQUEST, str(exc))
        except ValidationError as exc:
            return render_error(HTTPStatus.UNPROCESSABLE_CONTENT, str(exc), exc.errors)
        return task_view.render_task(task, HTTPStatus.CREATED)

    # PATCH /tasks/{task_id}
    def update(self, request: Request, task_id: int) -> Response:
        task = self.tasks.get(task_id)
        if task is None:
            return self._not_found(task_id)
        try:
            payload = self._payload(request)
            if "title" in payload:
                task.title = payload["title"]
            if "done" in payload:
                task.done = payload["done"]
            self.tasks.update(task)
        except BadRequest as exc:
            return render_error(HTTPStatus.BAD_REQUEST, str(exc))
        except ValidationError as exc:
            return render_error(HTTPStatus.UNPROCESSABLE_CONTENT, str(exc), exc.errors)
        return task_view.render_task(task)

    # DELETE /tasks/{task_id}
    def destroy(self, request: Request, task_id: int) -> Response:
        if not self.tasks.delete(task_id):
            return self._not_found(task_id)
        return render_no_content()

    @staticmethod
    def _payload(request: Request) -> dict[str, Any]:
        payload = request.json()
        if not isinstance(payload, dict):
            raise BadRequest("Request body must be a JSON object.")
        return payload

    @staticmethod
    def _not_found(task_id: int) -> Response:
        return render_error(HTTPStatus.NOT_FOUND, f"Task {task_id} not found.")
