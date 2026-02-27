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
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # Redis supports async pipeline job state + cache-oriented workloads.
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    pipeline_job_ttl_seconds: int = 86400

    # Internal service discovery endpoints for orchestration calls.
    ingestion_service_url: str = "http://ingestion-service:8010"
    etl_service_url: str = "http://etl-service:8020"
    feature_store_service_url: str = "http://feature-store-service:8030"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


settings = Settings()
