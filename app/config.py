from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FastAPI App" # Default Value
    debug: bool = False
    database_url: str = "sqlite:///./blog.db"
    secret_key: str = "dev-secret-key-change-in-production"
    api_v1_prefix: str = "/api/v1"

    model_config = SettingsConfigDict(env_file=".env",env_file_encoding="utf-8")

@lru_cache
def get_settings() -> Settings:
    return Settings()

