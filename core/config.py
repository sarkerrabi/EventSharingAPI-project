from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MONGODB_URI: str
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 30
    ENVIRONMENT: str = "production"

    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


settings = Settings()