import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.db.init_db import init_db_and_tables
from app.api.v1.auth import router as auth_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.cart import router as cart_router
from app.api.v1.orders import router as orders_router
from app.api.v1.payments import router as payments_router
from app.api.v1.engagement import router as engagement_router
from app.api.v1.admin import router as admin_router
from app.middleware.security import security_headers_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db_and_tables(auto_seed=True)
    except Exception as exc:
        logging.getLogger("friends_brand.api").warning(f"Database initialization warning on startup: {exc}")
    yield


app = FastAPI(
    title="Friend's Brand API",
    version="0.1.0",
    description="API foundation for an original premium fashion commerce platform.",
    lifespan=lifespan,
)
app.state.logger = logging.getLogger("friends_brand.api")

app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_host_list)
app.middleware("http")(security_headers_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_url_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"success": False, "message": "Request validation failed", "errors": exc.errors()})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    app.state.logger.exception("Unhandled application error", exc_info=exc)
    return JSONResponse(status_code=500, content={"success": False, "message": "An internal server error occurred", "errors": []})

app.include_router(auth_router, prefix="/api/v1")
app.include_router(catalog_router, prefix="/api/v1")
app.include_router(cart_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(payments_router, prefix="/api/v1")
app.include_router(engagement_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "fashion-commerce-api"}
