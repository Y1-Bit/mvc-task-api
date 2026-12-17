"""Plain request/response objects, independent of the HTTP server in use."""

import json
from dataclasses import dataclass, field
from http import HTTPStatus
from typing import Any


class BadRequest(Exception):
    """The client sent something we cannot understand."""


@dataclass(slots=True, kw_only=True)
class Request:
    method: str
    path: str
    query: dict[str, list[str]] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes = b""

    def json(self) -> Any:
        if not self.body:
            raise BadRequest("Request body is required.")
        try:
            return json.loads(self.body)
        except json.JSONDecodeError as exc:
            raise BadRequest(f"Invalid JSON: {exc.msg}.") from exc


@dataclass(slots=True, kw_only=True)
class Response:
    status: HTTPStatus = HTTPStatus.OK
    body: bytes = b""
    headers: dict[str, str] = field(default_factory=dict)
