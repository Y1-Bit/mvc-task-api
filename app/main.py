"""Composition root: builds every object and wires them together."""

import logging

from app.config import Settings
from app.controllers.task_controller import TaskController
from app.core.router import Router
from app.core.server import AppServer
from app.models import Database, TaskRepository
from app.routes import build_router


def create_app(db: Database) -> Router:
    repository = TaskRepository(db)  # Model
    controller = TaskController(repository)  # Controller (uses views internally)
    return build_router(controller)


def run(settings: Settings | None = None) -> None:
    settings = settings or Settings.from_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    db = Database(settings.database)
    server = AppServer((settings.host, settings.port), create_app(db))
    logging.info("Listening on http://%s:%d", settings.host, settings.port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Shutting down")
    finally:
        server.server_close()
        db.close()
