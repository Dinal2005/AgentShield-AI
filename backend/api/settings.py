"""Environment configuration for a loopback-only demonstrator."""

from pathlib import Path
from typing import Annotated, Literal, Self
from urllib.parse import urlsplit

from pydantic import Field, StringConstraints, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]


class ApiSettings(BaseSettings):
    """Load local settings without supplying default credentials."""

    model_config = SettingsConfigDict(
        env_prefix="AGENTSHIELD_",
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    name: str = "AgentShield AI"
    version: str = "0.1.0"
    environment: Literal["local"] = "local"
    host: Literal["127.0.0.1", "localhost"] = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    max_request_bytes: int = Field(default=32_768, ge=256, le=262_144)
    operator_digest: Digest | None = Field(default=None, repr=False)
    auditor_digest: Digest | None = Field(default=None, repr=False)
    cors_origins: tuple[str, ...] = ()
    storage: Literal["memory", "postgres"] = "memory"
    local_demo_enabled: bool = False
    local_demo_origin: str = "http://127.0.0.1:5173"
    dataset_index: Path | None = None
    enterprise_enabled: bool = False
    demo_comparison_enabled: bool = False
    demo_simulation_enabled: bool = False
    openapi_enabled: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "WARNING"

    @field_validator("cors_origins")
    @classmethod
    def local_origins(cls, origins: tuple[str, ...]) -> tuple[str, ...]:
        """Accept only explicit, canonical loopback HTTP origins."""
        for origin in origins:
            parts = urlsplit(origin)
            if (
                parts.scheme not in {"http", "https"}
                or parts.hostname not in {"localhost", "127.0.0.1"}
                or parts.username is not None
                or parts.netloc
                != parts.hostname + (f":{parts.port}" if parts.port else "")
                or origin != f"{parts.scheme}://{parts.netloc}"
            ):
                raise ValueError("Only explicit loopback origins are supported.")
        return origins

    @model_validator(mode="after")
    def local_demo_boundary(self) -> Self:
        """Require an isolated, same-origin, IPv4 loopback demo profile."""
        if self.local_demo_enabled:
            origin = urlsplit(self.local_demo_origin)
            if (
                self.host != "127.0.0.1"
                or self.storage != "memory"
                or self.cors_origins
                or origin.scheme != "http"
                or origin.hostname != "127.0.0.1"
                or origin.port is None
                or self.local_demo_origin != f"http://127.0.0.1:{origin.port}"
            ):
                raise ValueError(
                    "Local demo requires memory storage, loopback and a same-origin dashboard."
                )
        return self
