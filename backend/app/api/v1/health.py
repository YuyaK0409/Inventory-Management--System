"""Operational readiness endpoint, not a business API."""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import APIRouter, Depends, Response

router = APIRouter()
ReadinessProbe = Callable[[], Awaitable[bool]]
READINESS_TIMEOUT_SECONDS = 4.0


async def database_not_configured() -> bool:
    """Fail closed until INF-005 connects a real PostgreSQL probe."""
    return False


def get_readiness_probe() -> ReadinessProbe:
    return database_not_configured


HEALTH_HEADERS = {
    "Cache-Control": {"required": True, "schema": {"type": "string", "const": "no-store"}},
    "X-Request-ID": {"required": True, "schema": {"type": "string", "format": "uuid"}},
}


@router.get(
    "/health",
    operation_id="getHealth",
    response_class=Response,
    status_code=200,
    responses={
        200: {"description": "Database readiness confirmed", "headers": HEALTH_HEADERS},
        503: {"description": "Database readiness unavailable", "headers": HEALTH_HEADERS},
    },
    openapi_extra={
        "security": [],
        "x-authentication-required": False,
        "x-roles": [],
        "x-requirement-ids": ["NFR-AVL-001", "NFR-OPS-006", "NFR-SEC-004"],
    },
)
async def get_health(
    probe: Annotated[ReadinessProbe, Depends(get_readiness_probe)],
) -> Response:
    """Return no body or diagnostic details; bound cooperative async checks."""
    try:
        async with asyncio.timeout(READINESS_TIMEOUT_SECONDS):
            ready = await probe()
    except Exception:  # noqa: BLE001 - readiness must fail closed
        # Never expose exception text or treat a failed probe as ready.
        ready = False
    return Response(
        status_code=200 if ready is True else 503,
        headers={"Cache-Control": "no-store"},
    )
