from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "xz-ai"
    database_url: str = "mysql+mysqlconnector://user:password@127.0.0.1:3306/vibe_shop?charset=utf8mb4"
    storage_dir: Path = Path("./storage")
    task_max_workers: int = 4
    openai_api_key: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
