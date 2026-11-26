"""Typed local PostgreSQL configuration and safe connection lifecycle."""

from typing import Annotated, Literal

from pydantic import Field, SecretStr, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL, Engine, create_engine

from backend.domain.contracts import ConfigurationError

DatabaseIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,62}$")
]


class DatabaseSettings(BaseSettings):
    """Load local connection fields without default passwords."""

    model_config = SettingsConfigDict(
        env_prefix="AGENTSHIELD_DB_",
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    host: Literal["127.0.0.1", "localhost"] = "127.0.0.1"
    port: int = Field(default=55432, ge=1, le=65535)
    name: DatabaseIdentifier = "agentshield"
    user: DatabaseIdentifier = "agentshield_app"
    password: SecretStr | None = None
    owner: DatabaseIdentifier = "agentshield_owner"
    owner_password: SecretStr | None = None
    connect_timeout: int = Field(default=3, ge=1, le=30)
    pool_size: int = Field(default=4, ge=1, le=32)
    statement_timeout_ms: int = Field(default=5000, ge=100, le=60_000)

    def url(self, *, administrative: bool = False) -> URL:
        """Build a driver URL without string interpolation of credentials."""
        secret = self.owner_password if administrative else self.password
        if not secret or not secret.get_secret_value():
            raise ConfigurationError("Local database credentials are required.")
        if self.owner == self.user:
            raise ConfigurationError("Database role separation is required.")
        return URL.create(
            "postgresql+psycopg",
            username=self.owner if administrative else self.user,
            password=secret.get_secret_value(),
            host=self.host,
            port=self.port,
            database=self.name,
        )

    def engine(self, *, administrative: bool = False) -> Engine:
        """Create a bounded synchronous pool. The app owns its disposal."""
        options = "-c timezone=UTC"
        if not administrative:
            options += f" -c statement_timeout={self.statement_timeout_ms}"
        return create_engine(
            self.url(administrative=administrative),
            pool_pre_ping=True,
            pool_size=self.pool_size,
            max_overflow=0,
            pool_timeout=self.connect_timeout,
            connect_args={
                "connect_timeout": self.connect_timeout,
                "options": options,
            },
            hide_parameters=True,
        )
