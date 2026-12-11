"""Language & Meaning Lab API entrypoint."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.ince import router as ince_router
from app.api.llm import router as llm_router
from app.api.week1 import router as week1_router
from app.core.config import settings
from app.experiments.ince import storage as ince_storage


def ensure_data_dirs() -> None:
    for path in (
        settings.datasets_dir,
        settings.model_cache_dir,
        settings.runs_dir,
        settings.exports_dir,
        settings.datasets_dir.parent,
        settings.runs_dir / "ince",
        settings.runs_dir / "ince_pilot",
        settings.runs_dir / "ince_followup",
        settings.runs_dir / "week1",
        settings.exports_dir / "ince",
    ):
        path.mkdir(parents=True, exist_ok=True)
    ince_storage.ensure_dirs()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    ensure_data_dirs()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "Local academic research platform for philosophy of language "
        "and reproducible LLM experiments. Does not fabricate results."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(llm_router, prefix=settings.api_prefix)
app.include_router(week1_router, prefix=settings.api_prefix)
app.include_router(ince_router, prefix=settings.api_prefix)
