from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str = "gpt-4o"
    openai_base_url: str | None = None
    upload_dir: str = "./uploads"
    reports_dir: str = "./reports"
    max_reports: int = 10
    redis_url: str = "redis://localhost:6379/0"
    port: int = 8000

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
