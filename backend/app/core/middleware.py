"""Server-generated correlation IDs and a safe HTTP error boundary."""

import logging
from uuid import uuid4

from fastapi.responses import JSONResponse
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)


class RequestIDMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = str(uuid4())
        scope.setdefault("state", {})["request_id"] = request_id
        response_started = False

        async def send_with_request_id(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message)["X-Request-ID"] = request_id
                response_started = True
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        except Exception:  # noqa: BLE001 - unexpected HTTP errors must cross a safe boundary
            # Do not re-raise an original exception containing private values into Uvicorn.
            logger.error("Unhandled API error request_id=%s", request_id)
            if response_started:
                # A second HTTP start would be invalid. Abort with a safe exception instead.
                raise RuntimeError("HTTP response interrupted") from None
            response = JSONResponse(
                status_code=500,
                media_type="application/problem+json",
                headers={"Cache-Control": "no-store"},
                content={
                    "type": "about:blank",
                    "title": "Internal Server Error",
                    "status": 500,
                    "code": "INTERNAL_ERROR",
                    "request_id": request_id,
                },
            )
            await response(scope, receive, send_with_request_id)
