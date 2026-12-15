from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Market Sentiment API"
    database_url: str = "sqlite:///./app.db"
    secret_key: str
    access_token_expire_minutes: int = 60


settings = Settings()
