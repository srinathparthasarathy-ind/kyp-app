"""Single FastAPI app: auth + users + assessments, mounted under /api."""
from __future__ import annotations

import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from kyp.assessments.database import create_tables as create_assessment_tables
from kyp.assessments.routes.assessments import router as assessments_router
from kyp.assessments.seed import seed_questions
from kyp.auth.database import create_tables as create_auth_tables
from kyp.auth.routes.auth import router as auth_router
from kyp.users.database import create_tables as create_user_tables
from kyp.users.routes.users import router as users_router

_init_lock = asyncio.Lock()
_initialized = False


async def init_db() -> None:
    """Create tables + seed questions once per process (cold start)."""
    global _initialized
    async with _init_lock:
        if _initialized:
            return
        await create_auth_tables()
        await create_user_tables()
        await create_assessment_tables()
        await seed_questions()
        _initialized = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="KYP API", version="0.2.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get(
        "CORS_ORIGINS", "http://localhost:3000,http://localhost:8081"
    ).split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api = APIRouter(prefix="/api")
api.include_router(auth_router)
api.include_router(users_router)
api.include_router(assessments_router)


@api.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "service": "KYP API"}


app.include_router(api)
