from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="AVAS_AI_",
        case_sensitive=False,
        extra="ignore",
    )

    environment: Literal["development", "test", "production"] = "development"
    service_key: SecretStr | None = None
    allowed_hosts: str = "localhost,127.0.0.1,testserver"
    log_level: str = "INFO"
    algorithm_version: str = "candidate-ranking-1.0.0"

    @property
    def service_key_value(self) -> str | None:
        if self.service_key is None:
            return None
        value = self.service_key.get_secret_value().strip()
        return value or None

    @property
    def hosts(self) -> list[str]:
        return [host.strip() for host in self.allowed_hosts.split(",") if host.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
