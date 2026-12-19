from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str | None = Field(
        default=None,
        validation_alias="ME009_DATABASE_URL",
    )
    database_user: str = Field(
        default="postgres",
        validation_alias="ME009_DB_USER",
    )
    database_password: SecretStr | None = Field(
        default=None,
        validation_alias="ME009_DB_PASSWORD",
    )
    database_host: str = Field(
        default="localhost",
        validation_alias="ME009_DB_HOST",
    )
    database_port: int = Field(
        default=5432,
        validation_alias="ME009_DB_PORT",
    )
    database_name: str = Field(
        default="me009_migration_test",
        validation_alias="ME009_DB_NAME",
    )

    def sqlalchemy_url(self) -> str | URL:
        if self.database_url:
            return self.database_url

        if self.database_password is None:
            raise RuntimeError(
                "Database credentials are missing. "
                "Set ME009_DB_PASSWORD or ME009_DATABASE_URL."
            )

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.database_user,
            password=self.database_password.get_secret_value(),
            host=self.database_host,
            port=self.database_port,
            database=self.database_name,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
