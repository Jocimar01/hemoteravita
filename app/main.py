from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.v1 import admin, auth, clinicas, compradores, doadores, notificacoes, produtos
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger("main")

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API da Hemoteravita — banco de sangue animal, doadores, inventário e logística.",
    debug=settings.app_debug,
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]

# CORS restrito a domínios explícitos — nunca "*" (OWASP ASVS 4.0 V13.2).
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def security_headers(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Headers de segurança (OWASP ASVS V14) e tratamento de erro que não
    vaza stack traces nem caminhos internos (exceptions não tratadas são
    apanhadas pelo handler global do FastAPI, nunca devolvidas em debug=True
    fora de development)."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
    )
    if settings.app_env == "production":
        response.headers["Strict-Transport-Security"] = (
            "max-age=63072000; includeSubDomains; preload"
        )
    return response


@app.get("/healthz", tags=["infra"])
def healthz() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth.router, prefix="/api/v1")
app.include_router(doadores.router, prefix="/api/v1")
app.include_router(compradores.router, prefix="/api/v1")
app.include_router(clinicas.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(produtos.router, prefix="/api/v1")
app.include_router(notificacoes.router, prefix="/api/v1")
