"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api.v1.router import router
from app.core.middleware import RequestIDMiddleware


def create_app() -> FastAPI:
    application = FastAPI(title="Inventory & Order Management API", version="0.1.0")
    application.add_middleware(RequestIDMiddleware)
    application.include_router(router)
    return application


app = create_app()
