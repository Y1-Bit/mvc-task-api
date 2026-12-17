"""The URL map: one place to see every endpoint the API offers."""

from app.controllers.task_controller import TaskController
from app.core.router import Router


def build_router(tasks: TaskController) -> Router:
    router = Router()
    router.get("/tasks", tasks.index)
    router.post("/tasks", tasks.create)
    router.get("/tasks/{task_id}", tasks.show)
    router.patch("/tasks/{task_id}", tasks.update)
    router.delete("/tasks/{task_id}", tasks.destroy)
    return router
