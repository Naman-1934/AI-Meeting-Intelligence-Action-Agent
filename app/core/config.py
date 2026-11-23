from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Meeting Intelligence & Action Agent"
    environment: str = "development"
    debug: bool = False

    # Database (required — no default value)
    database_url: str

    # Security / JWT (jwt_secret_key is required)
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # AI Providers (optional for now so DB/API work before keys are added)
    gemini_api_key: str | None = None
    groq_api_key: str | None = None

    # Local Audio Storage
    audio_storage_dir: Path = Path("storage/audio")
    MAX_AUDIO_FILE_SIZE_MB: int = 30

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        case_sensitive = False,
        extra = "ignore"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()