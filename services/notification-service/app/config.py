from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "KYP Notification Service"
    app_version: str = "0.1.0"

    redis_url: str = "redis://localhost:6379"
    auth_service_url: str = "http://auth-service:8000"

    smtp_host: str = "smtp.example.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "noreply@kyp.app"

    cors_origins: str = "http://localhost:3000,http://localhost:8081"

    class Config:
        env_file = ".env"


settings = Settings()
