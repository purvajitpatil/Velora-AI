from pydantic import model_validator
from pydantic_settings import BaseSettings
from typing import List

PLACEHOLDER_KEY = "change-me-to-a-random-secret-key"


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./velora_dev.db"
    SECRET_KEY: str = PLACEHOLDER_KEY
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    AI_API_KEY: str = ""
    AI_MODEL: str = "gpt-4"
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    @property
    def origins(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    @model_validator(mode="after")
    def own_key_in_production(self):
        # With the published key anyone could sign a login token for any user
        if self.ENVIRONMENT == "production" and self.SECRET_KEY == PLACEHOLDER_KEY:
            raise ValueError("Set SECRET_KEY to a random value in production")
        return self

    model_config = {"env_file": ".env", "case_sensitive": True}


settings = Settings()
