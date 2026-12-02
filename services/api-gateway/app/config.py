from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "KYP API Gateway"
    app_version: str = "0.1.0"

    auth_service_url: str = "http://localhost:8001"
    user_service_url: str = "http://localhost:8002"
    assessment_service_url: str = "http://localhost:8003"
    notification_service_url: str = "http://localhost:8004"

    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"

    cors_origins: str = "http://localhost:3000,http://localhost:8081"

    class Config:
        env_file = ".env"


settings = Settings()
