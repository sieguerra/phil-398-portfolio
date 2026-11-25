"""Application configuration for Language & Meaning Lab."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ → repo root
REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = REPO_ROOT / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LML_", env_file=".env", extra="ignore")

    app_name: str = "Language & Meaning Lab"
    api_prefix: str = "/api"
    database_url: str = f"sqlite:///{DATA_ROOT / 'lab.db'}"
    datasets_dir: Path = DATA_ROOT / "datasets"
    model_cache_dir: Path = DATA_ROOT / "model-cache"
    runs_dir: Path = DATA_ROOT / "runs"
    exports_dir: Path = DATA_ROOT / "exports"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


settings = Settings()
