"""FastAPI application entry point."""

import logging
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1.router import router
from app.core.middleware import RequestIDMiddleware

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    application = FastAPI(title="Inventory & Order Management API", version="0.1.0")
    application.add_middleware(RequestIDMiddleware)
    application.include_router(router)

    @application.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        request_id = str(getattr(request.state, "request_id", None) or uuid4())
        # Do not log exception messages, request bodies, or credentials.
        logger.error("Unhandled API error request_id=%s", request_id)
        return JSONResponse(
            status_code=500,
            media_type="application/problem+json",
            headers={"X-Request-ID": request_id, "Cache-Control": "no-store"},
            content={
                "type": "about:blank",
                "title": "Internal Server Error",
                "status": 500,
                "code": "INTERNAL_ERROR",
                "request_id": request_id,
            },
        )

    return application


app = create_app()
