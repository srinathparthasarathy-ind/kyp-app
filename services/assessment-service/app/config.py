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

    class Config:
        env_file = ".env"


settings = Settings()
