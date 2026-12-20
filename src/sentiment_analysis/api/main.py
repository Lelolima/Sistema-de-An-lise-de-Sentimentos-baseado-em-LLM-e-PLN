"""
Aplicação principal da API FastAPI.
"""

from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .routes import analyze, batch, history

api = FastAPI(
    title="Demonstração local de análise de sentimentos",
    description="Baseline lexical VADER em inglês, sem inferência LLM.",
    version="0.2.0",
)

api.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "[::1]", "testserver"]
)


@api.middleware("http")
async def local_api_headers(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        host = request.headers.get("host")
        if not host:
            return JSONResponse({"detail": "Host obrigatório"}, status_code=400,
                                headers={"Cache-Control": "no-store"})
        origin = request.headers.get("origin")
        expected_origin = f"{request.url.scheme}://{host}"
        if origin and origin != expected_origin:
            return JSONResponse({"detail": "Origem não permitida"}, status_code=403,
                                headers={"Cache-Control": "no-store"})
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@api.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    # Não devolver nem registrar o texto bruto rejeitado.
    return JSONResponse({"detail": "Entrada fora dos limites ou em formato inválido"}, status_code=422)


@api.get("/demo", response_class=HTMLResponse, include_in_schema=False)
async def demo():
    return HTMLResponse(Path(__file__).with_name("demo.html").read_text(encoding="utf-8"))


@api.get("/")
async def root():
    """Endpoint raiz - informações da API"""
    return {
        "name": "Sistema de Análise de Sentimentos API",
        "version": "0.2.0",
        "mode": "local_demo",
        "demo": "/demo",
        "docs": "/docs",
        "health": "/health",
    }


@api.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}


# Registra rotas
api.include_router(analyze.router, prefix="/api/v1/analyze", tags=["Análise"])
api.include_router(batch.router, prefix="/api/v1/batch", tags=["Batch"])
api.include_router(history.router, prefix="/api/v1/history", tags=["Histórico"])
# Alias exportado por api/__init__.py
app = api
