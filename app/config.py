"""Application settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8000
    database: str = "tasks.db"

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            host=os.environ.get("APP_HOST", "127.0.0.1"),
            port=int(os.environ.get("APP_PORT", "8000")),
            database=os.environ.get("APP_DATABASE", "tasks.db"),
        )
