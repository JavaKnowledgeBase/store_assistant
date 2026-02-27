from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Core application metadata and runtime mode.
    app_name: str = "Retail OS"
    app_env: str = "development"
    app_port: int = 8000
    log_level: str = "INFO"

    # Primary transactional store (future use for persistent domain entities).
    postgres_db: str = "retail_os"
    postgres_user: str = "retail"
    postgres_password: str = "retail"
    postgres_host: str = Field(...)
    postgres_port: int = Field(...)

    # Redis supports async pipeline job state + cache-oriented workloads.
    redis_host: str = Field(...)
    redis_port: int = Field(...)
    redis_db: int = Field(...)
    pipeline_job_ttl_seconds: int = Field(...)

    # Internal service discovery endpoints for orchestration calls.
    ingestion_service_url: str = Field(...)
    etl_service_url: str = Field(...)
    feature_store_service_url: str = Field(...)

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


settings = Settings()
