from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(description="Overall API health")
    app: str
    version: str
    device: dict[str, Any]
    llm: dict[str, Any] = Field(default_factory=dict)
