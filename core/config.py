from pydantic_settings import BaseSettings
from pydantic import Field
import os


class Settings(BaseSettings):
    MONGODB_URI: str = Field(..., env="MONGODB_URI")
    JWT_SECRET: str = Field(..., env="JWT_SECRET")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    JWT_EXPIRE_MINUTES: int = Field(default=30, env="JWT_EXPIRE_MINUTES")
    ENVIRONMENT: str = Field(default="production", env="ENVIRONMENT")

    class Config:
        env_file = ".env" if os.getenv("ENVIRONMENT") != "production" else None
        env_file_encoding = "utf-8"


settings = Settings()
