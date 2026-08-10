from collections.abc import Awaitable, Callable
import time
import uuid

from fastapi import Request, Response

from app.core.logging import configure_logging

configure_logging()


async def security_headers_middleware(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex)
    started = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    elapsed_ms = (time.perf_counter() - started) * 1000
    request.app.state.logger.info("%s %s %s %.2fms request_id=%s", request.method, request.url.path, response.status_code, elapsed_ms, request_id)
    return response
