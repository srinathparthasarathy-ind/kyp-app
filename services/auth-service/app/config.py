from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "KYP Auth Service"
    app_version: str = "0.1.0"

    database_url: str = "mysql+aiomysql://root:admin123%24@localhost:3306/kyp_auth"

    jwt_secret_key: str = "change-me-to-a-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    cors_origins: str = "http://localhost:3000,http://localhost:8081"

    class Config:
        env_file = ".env"


settings = Settings()
