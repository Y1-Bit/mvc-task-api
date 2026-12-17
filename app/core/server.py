"""Adapter between the standard library HTTP server and our Router."""

import logging
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from app.core.http import Request, Response
from app.core.router import Router
from app.views.json_view import render_error

logger = logging.getLogger(__name__)


class AppServer(ThreadingHTTPServer):
    def __init__(self, address: tuple[str, int], router: Router) -> None:
        super().__init__(address, RequestHandler)
        self.router = router


class RequestHandler(BaseHTTPRequestHandler):
    server: AppServer
    server_version = "MVCTaskAPI/1.0"

    def handle_request(self) -> None:
        request = self._build_request()
        try:
            response = self.server.router.dispatch(request)
        except Exception:
            logger.exception("Unhandled error for %s %s", request.method, request.path)
            response = render_error(HTTPStatus.INTERNAL_SERVER_ERROR, "Internal server error.")
        self._send(response)

    do_GET = do_POST = do_PATCH = do_DELETE = handle_request

    def _build_request(self) -> Request:
        url = urlsplit(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        return Request(
            method=self.command,
            path=url.path,
            query=parse_qs(url.query),
            headers=dict(self.headers.items()),
            body=self.rfile.read(length) if length else b"",
        )

    def _send(self, response: Response) -> None:
        self.send_response(response.status)
        for name, value in response.headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(response.body)))
        self.end_headers()
        if response.body:
            self.wfile.write(response.body)

    def log_message(self, format: str, *args: object) -> None:
        logger.info("%s - %s", self.address_string(), format % args)
