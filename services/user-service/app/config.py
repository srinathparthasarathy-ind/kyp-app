from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "KYP User Service"
    app_version: str = "0.1.0"

    database_url: str = "mysql+aiomysql://root:admin123%24@localhost:3306/kyp_users"
    auth_service_url: str = "http://localhost:8001"

    cors_origins: str = "http://localhost:3000,http://localhost:8081"

    class Config:
        env_file = ".env"


settings = Settings()
