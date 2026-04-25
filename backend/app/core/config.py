from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ai-search-engine"
    environment: str = "development"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    allowed_origins: str = "http://localhost:3001,http://frontend:3000,http://localhost:8000"

    database_url: str = "postgresql+psycopg2://postgres:postgres@postgres:5434/aisearch"
    redis_url: str = "redis://redis:6381/0"

    openai_api_key: str = ""
    openai_model: str = "gpt-4-mini"
    llm_provider: str = "openai"
    enable_query_rewrite: bool = True

    vector_store_dir: str = "vector_store"
    top_k: int = 5
    chunk_size: int = 450
    chunk_overlap: int = 80

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
