"""Unit verification of the local database settings boundary."""

import pytest
from pydantic import SecretStr, ValidationError

from backend.database.config import DatabaseSettings
from backend.domain.contracts import ConfigurationError


def test_missing_password_and_role_overlap_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("AGENTSHIELD_DB_PASSWORD", raising=False)
    settings = DatabaseSettings.model_validate({"password": None})
    with pytest.raises(ConfigurationError, match="credentials"):
        settings.url()
    overlapping = DatabaseSettings.model_validate(
        {
            "password": SecretStr("fictional"),
            "owner": "same_role",
            "user": "same_role",
        }
    )
    with pytest.raises(ConfigurationError, match="role separation"):
        overlapping.url()


def test_url_preserves_special_characters_without_rendering_secret() -> None:
    fictional = "fictional@:/#%"
    settings = DatabaseSettings.model_validate({"password": SecretStr(fictional)})
    assert settings.url().password == fictional
    assert fictional not in str(settings.url()) and fictional not in repr(settings)


@pytest.mark.parametrize(
    "fields",
    [{"host": "0.0.0.0"}, {"port": 0}, {"pool_size": 99}, {"name": "unsafe-name"}],
)
def test_local_configuration_validation(fields: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        DatabaseSettings.model_validate(fields)
