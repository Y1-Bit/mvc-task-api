"""Maps (HTTP method, URL path) pairs to controller actions."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from http import HTTPStatus

from app.core.http import Request, Response
from app.views.json_view import render_error

type Handler = Callable[..., Response]

# "{task_id}" in a pattern becomes a named group that only matches digits.
_PARAM = re.compile(r"\{(\w+)\}")


@dataclass(frozen=True, slots=True)
class Route:
    method: str
    regex: re.Pattern[str]
    handler: Handler


class Router:
    def __init__(self) -> None:
        self._routes: list[Route] = []

    def add(self, method: str, pattern: str, handler: Handler) -> None:
        regex = re.compile(_PARAM.sub(r"(?P<\1>\\d+)", pattern))
        self._routes.append(Route(method.upper(), regex, handler))

    def get(self, pattern: str, handler: Handler) -> None:
        self.add("GET", pattern, handler)

    def post(self, pattern: str, handler: Handler) -> None:
        self.add("POST", pattern, handler)

    def patch(self, pattern: str, handler: Handler) -> None:
        self.add("PATCH", pattern, handler)

    def delete(self, pattern: str, handler: Handler) -> None:
        self.add("DELETE", pattern, handler)

    def dispatch(self, request: Request) -> Response:
        path_exists = False
        for route in self._routes:
            match = route.regex.fullmatch(request.path)
            if match is None:
                continue
            path_exists = True
            if route.method != request.method:
                continue
            params = {name: int(value) for name, value in match.groupdict().items()}
            return route.handler(request, **params)

        if path_exists:
            return render_error(HTTPStatus.METHOD_NOT_ALLOWED, "Method not allowed.")
        return render_error(HTTPStatus.NOT_FOUND, "Not found.")
