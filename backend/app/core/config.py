from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    API_KEY: str = "dev-key-12345"
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]
    DATABASE_URL: str = "sqlite:///./budget.db"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
