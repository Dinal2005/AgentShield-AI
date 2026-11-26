"""Run the local API using validated loopback settings."""

import uvicorn

from backend.api.app import create_app
from backend.api.settings import ApiSettings
from backend.domain.contracts import ConfigurationError
from backend.services.exceptions import ProviderError


def main() -> None:
    """Start Uvicorn without sensitive request-line access logs."""
    try:
        settings = ApiSettings()
        app = create_app(settings)
    except (ValueError, ConfigurationError, ProviderError):
        raise SystemExit(
            "Local API configuration or database is unavailable."
        ) from None
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        access_log=False,
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
