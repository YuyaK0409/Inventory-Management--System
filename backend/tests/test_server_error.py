"""Real loopback Uvicorn regression for synthetic diagnostic confidentiality."""

import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen
from uuid import UUID

import pytest

DIAGNOSTIC = "INF003_SYNTHETIC_DIAGNOSTIC"


def test_uvicorn_error_response_and_log_are_safe(tmp_path: Path) -> None:
    # A test-only application; no real secret, external connection, or production route.
    log_path = tmp_path / "uvicorn.log"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    server_code = f"""
from app.main import create_app
import uvicorn
app = create_app()
@app.get("/test-error", include_in_schema=False)
async def test_error():
    raise RuntimeError({DIAGNOSTIC!r})
uvicorn.run(app, host="127.0.0.1", port={port})
"""
    with log_path.open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            [sys.executable, "-c", server_code],
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 15
            while True:
                assert process.poll() is None, "Uvicorn exited before startup"
                if time.monotonic() >= deadline:
                    raise AssertionError("Uvicorn startup timed out")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                        break
                except OSError:
                    time.sleep(0.05)

            try:
                with urlopen(f"http://127.0.0.1:{port}/test-error", timeout=5) as response:
                    raise AssertionError(f"Expected HTTP 500, got {response.status}")
            except HTTPError as error:
                with error:
                    assert error.code == 500
                    assert error.headers["Content-Type"] == "application/problem+json"
                    assert error.headers["Cache-Control"] == "no-store"
                    request_id = error.headers["X-Request-ID"]
                    assert UUID(request_id).version == 4
                    body = error.read()
                    assert DIAGNOSTIC.encode() not in body
                    assert json.loads(body) == {
                        "type": "about:blank",
                        "title": "Internal Server Error",
                        "status": 500,
                        "code": "INTERNAL_ERROR",
                        "request_id": request_id,
                    }
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)

    server_log = log_path.read_text(encoding="utf-8", errors="replace")
    assert DIAGNOSTIC not in server_log
    assert f"Unhandled API error request_id={request_id}" in server_log
    assert "500 Internal Server Error" in server_log


def test_started_response_is_not_replaced(caplog: pytest.LogCaptureFixture) -> None:
    """A late failure cannot send a second start or leak the original exception."""
    import asyncio
    import traceback

    from starlette.types import Message, Receive, Scope, Send

    from app.core.middleware import RequestIDMiddleware

    messages: list[Message] = []

    async def failing_app(scope: Scope, receive: Receive, send: Send) -> None:
        await send({"type": "http.response.start", "status": 200, "headers": []})
        raise RuntimeError(DIAGNOSTIC)

    async def receive() -> Message:
        return {"type": "http.disconnect"}

    async def send(message: Message) -> None:
        messages.append(message)

    with pytest.raises(RuntimeError, match="HTTP response interrupted") as error:
        asyncio.run(RequestIDMiddleware(failing_app)({"type": "http"}, receive, send))

    assert len(messages) == 1
    assert messages[0]["type"] == "http.response.start"
    assert DIAGNOSTIC not in "".join(traceback.format_exception(error.value))
    assert DIAGNOSTIC not in caplog.text
