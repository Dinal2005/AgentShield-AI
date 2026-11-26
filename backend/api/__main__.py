"""Run the local API using validated loopback settings."""

import uvicorn

from backend.api.app import create_app
from backend.api.settings import ApiSettings


def main() -> None:
    """Start Uvicorn without sensitive request-line access logs."""
    settings = ApiSettings()
    uvicorn.run(
        create_app(settings),
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        access_log=False,
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
