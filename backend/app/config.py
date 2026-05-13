from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_ALG: str = "HS256"
    CORS_ORIGINS: list[str] = ["http://localhost:5500"]

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
