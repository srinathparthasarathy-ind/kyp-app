from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "KYP Assessment Service"
    app_version: str = "0.1.0"

    database_url: str = "mysql+aiomysql://root:admin123%24@localhost:3306/kyp_assessments"
    auth_service_url: str = "http://localhost:8001"
    user_service_url: str = "http://localhost:8002"

    cors_origins: str = "http://localhost:3000,http://localhost:8081"

    # Anthropic API key for AI question generation
    # Set ANTHROPIC_API_KEY in your environment or in a .env file
    anthropic_api_key: str = ""

    @field_validator("database_url")
    @classmethod
    def _normalize_db_url(cls, v: str) -> str:
        # Accept Neon/Render style URLs and convert them for SQLAlchemy + asyncpg.
        if v.startswith(("postgres://", "postgresql://")):
            v = "postgresql+asyncpg://" + v.split("://", 1)[1]
        if v.startswith("postgresql+asyncpg://"):
            v = v.replace("sslmode=", "ssl=").replace("&channel_binding=require", "").replace("channel_binding=require&", "")
        return v

    class Config:
        env_file = ".env"


settings = Settings()
