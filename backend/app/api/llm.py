from typing import Any

from fastapi import APIRouter

from app.services.llm_config import (
    LlmConfigPublic,
    LlmConfigUpdate,
    probe_llm,
    public_config,
    save_config,
)

router = APIRouter(prefix="/llm", tags=["llm"])


@router.get("/config", response_model=LlmConfigPublic)
def get_llm_config() -> LlmConfigPublic:
    return public_config()


@router.put("/config", response_model=LlmConfigPublic)
def put_llm_config(body: LlmConfigUpdate) -> LlmConfigPublic:
    return save_config(body)


@router.post("/probe")
async def post_llm_probe() -> dict[str, Any]:
    return await probe_llm()
