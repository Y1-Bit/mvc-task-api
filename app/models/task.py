"""The Task model and the repository that persists it."""

import sqlite3
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.models.database import Database

MAX_TITLE_LENGTH = 200


class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("Validation failed.")
        self.errors = errors


@dataclass(slots=True, kw_only=True)
class Task:
    title: str
    done: bool = False
    id: int | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def validate(self) -> None:
        errors: dict[str, str] = {}

        if not isinstance(self.title, str) or not self.title.strip():
            errors["title"] = "Title is required."
        elif len(self.title) > MAX_TITLE_LENGTH:
            errors["title"] = f"Title must be at most {MAX_TITLE_LENGTH} characters."

        if not isinstance(self.done, bool):
            errors["done"] = "Done must be true or false."

        if errors:
            raise ValidationError(errors)


class TaskRepository:
    """All SQL for tasks lives here, so the rest of the app never sees it."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def all(self, *, done: bool | None = None) -> list[Task]:
        sql, params = "SELECT * FROM tasks", ()
        if done is not None:
            sql, params = sql + " WHERE done = ?", (int(done),)
        with self._db.transaction() as conn:
            rows = conn.execute(sql + " ORDER BY id", params).fetchall()
        return [self._to_task(row) for row in rows]

    def get(self, task_id: int) -> Task | None:
        with self._db.transaction() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._to_task(row) if row else None

    def add(self, task: Task) -> Task:
        task.validate()
        with self._db.transaction() as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title, done, created_at) VALUES (?, ?, ?)",
                (task.title, int(task.done), task.created_at.isoformat()),
            )
        task.id = cursor.lastrowid
        return task

    def update(self, task: Task) -> Task:
        task.validate()
        with self._db.transaction() as conn:
            conn.execute(
                "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
                (task.title, int(task.done), task.id),
            )
        return task

    def delete(self, task_id: int) -> bool:
        with self._db.transaction() as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0

    @staticmethod
    def _to_task(row: sqlite3.Row) -> Task:
        return Task(
            id=row["id"],
            title=row["title"],
            done=bool(row["done"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )
