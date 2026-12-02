from __future__ import annotations

from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http_client = httpx.AsyncClient(timeout=30.0)
    yield
    await app.state.http_client.aclose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Central API Gateway for KYP microservices",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Service route map ────────────────────────────────────────────────────────
SERVICE_ROUTES: dict[str, str] = {
    "/auth": settings.auth_service_url,
    "/users": settings.user_service_url,
    "/assessments": settings.assessment_service_url,
    "/notifications": settings.notification_service_url,
}


def resolve_upstream(path: str) -> str | None:
    for prefix, url in SERVICE_ROUTES.items():
        if path.startswith(prefix):
            return url
    return None


# ─── Health check (must be before catch-all proxy) ───────────────────────────
@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "service": settings.app_name, "version": settings.app_version}


# ─── Generic proxy handler ────────────────────────────────────────────────────
@app.api_route(
    "/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def proxy(request: Request, path: str):
    upstream_base = resolve_upstream(f"/{path}")
    if upstream_base is None:
        raise HTTPException(status_code=404, detail="Route not found")

    upstream_url = f"{upstream_base}/{path}"
    if request.query_params:
        upstream_url += f"?{request.url.query}"

    headers = dict(request.headers)
    headers.pop("host", None)

    body = await request.body()

    try:
        upstream_response = await request.app.state.http_client.request(
            method=request.method,
            url=upstream_url,
            headers=headers,
            content=body,
        )
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Upstream service unavailable")

    return Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        headers=dict(upstream_response.headers),
        media_type=upstream_response.headers.get("content-type"),
    )
