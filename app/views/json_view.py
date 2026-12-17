"""Generic JSON rendering shared by every resource."""

import json
from http import HTTPStatus
from typing import Any

from app.core.http import Response


def render_json(data: Any, status: HTTPStatus = HTTPStatus.OK) -> Response:
    body = json.dumps(data, indent=2).encode()
    return Response(
        status=status,
        body=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )


def render_error(
    status: HTTPStatus, message: str, details: dict[str, str] | None = None
) -> Response:
    error: dict[str, Any] = {"status": status.value, "message": message}
    if details:
        error["details"] = details
    return render_json({"error": error}, status)


def render_no_content() -> Response:
    return Response(status=HTTPStatus.NO_CONTENT)
