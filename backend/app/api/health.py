from fastapi import APIRouter

from app.core.config import settings
from app.core.device import probe_device
from app.schemas.health import HealthResponse
from app.services.llm_config import public_config

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    llm = public_config()
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version="0.1.0",
        device=probe_device(),
        llm={
            "configured": llm.configured,
            "base_url": llm.base_url,
            "model": llm.model,
            "api_key_set": llm.api_key_set,
        },
    )
