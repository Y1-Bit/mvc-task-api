"""Model tests: no HTTP, no JSON, just data and rules."""

import unittest

from app.models import Database, Task, TaskRepository, ValidationError


class TaskValidationTest(unittest.TestCase):
    def test_valid_task_passes(self) -> None:
        Task(title="Write tests").validate()

    def test_blank_title_is_rejected(self) -> None:
        with self.assertRaises(ValidationError) as ctx:
            Task(title="   ").validate()
        self.assertIn("title", ctx.exception.errors)

    def test_too_long_title_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            Task(title="x" * 201).validate()

    def test_done_must_be_bool(self) -> None:
        with self.assertRaises(ValidationError) as ctx:
            Task(title="ok", done="yes").validate()  # type: ignore[arg-type]
        self.assertIn("done", ctx.exception.errors)


class TaskRepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = Database(":memory:")
        self.repo = TaskRepository(self.db)

    def tearDown(self) -> None:
        self.db.close()

    def test_add_assigns_id_and_get_returns_it(self) -> None:
        task = self.repo.add(Task(title="Learn MVC"))
        self.assertIsNotNone(task.id)
        self.assertEqual(self.repo.get(task.id).title, "Learn MVC")

    def test_all_filters_by_done(self) -> None:
        self.repo.add(Task(title="open"))
        self.repo.add(Task(title="closed", done=True))
        self.assertEqual([t.title for t in self.repo.all()], ["open", "closed"])
        self.assertEqual([t.title for t in self.repo.all(done=True)], ["closed"])

    def test_update_persists_changes(self) -> None:
        task = self.repo.add(Task(title="draft"))
        task.done = True
        self.repo.update(task)
        self.assertTrue(self.repo.get(task.id).done)

    def test_delete(self) -> None:
        task = self.repo.add(Task(title="temp"))
        self.assertTrue(self.repo.delete(task.id))
        self.assertIsNone(self.repo.get(task.id))
        self.assertFalse(self.repo.delete(task.id))


if __name__ == "__main__":
    unittest.main()
