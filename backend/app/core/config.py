from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ChronoQuant API"
    database_url: str = "sqlite:///./app.db"
    secret_key: str
    access_token_expire_minutes: int = 60
    admin_email: str | None = None
    admin_password: str | None = None
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]


settings = Settings()
