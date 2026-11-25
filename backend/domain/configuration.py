"""Checked JSON input for immutable local configuration snapshots."""

import json

from backend.domain.contracts import ConfigurationError

MAX_CONFIGURATION_BYTES = 262_144


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ConfigurationError("Duplicate configuration fields.")
    return fields


def _reject_constant(_: str) -> None:
    raise ConfigurationError("Invalid numeric constant in configuration.")


def checked_json(payload: str | bytes) -> bytes:
    """Bound configuration size and reject duplicate keys before model parsing."""
    if type(payload) not in (str, bytes) or len(payload) > MAX_CONFIGURATION_BYTES:
        raise ConfigurationError("Invalid configuration input.")
    try:
        data = payload.encode("utf-8") if isinstance(payload, str) else payload
        if len(data) > MAX_CONFIGURATION_BYTES:
            raise ConfigurationError("Configuration byte limit exceeded.")
        text = data.decode("utf-8")
        json.loads(
            text, object_pairs_hook=_unique_fields, parse_constant=_reject_constant
        )
    except ConfigurationError:
        raise
    except (ValueError, RecursionError):
        raise ConfigurationError("Invalid configuration JSON.") from None
    return data
