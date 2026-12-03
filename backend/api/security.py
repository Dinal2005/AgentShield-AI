"""Controlled hash-only bearer lookup for the local demonstrator."""

import hashlib
import hmac
import re
from dataclasses import dataclass
from datetime import datetime
from threading import Lock
from uuid import UUID

from pydantic import ValidationError

from backend.api.errors import auth_required, forbidden
from backend.services.identity import IdentityProvider, VerifiedCaller

_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{43,128}", re.ASCII)


@dataclass(frozen=True, slots=True)
class CredentialGrant:
    """Controlled binding between a credential and operational capabilities."""

    handle: UUID
    audit: bool = False


class BearerStore:
    """Resolve high-entropy bearer keys without storing their plaintext."""

    def __init__(self, entries: tuple[tuple[str, CredentialGrant], ...]) -> None:
        self._lock = Lock()
        self._entries: dict[bytes, CredentialGrant] = {}
        for digest, grant in entries:
            if re.fullmatch(r"[0-9a-f]{64}", digest) is None:
                raise ValueError("Invalid credential provisioning.")
            key = bytes.fromhex(digest)
            if key in self._entries:
                raise ValueError("Duplicate credential provisioning.")
            self._entries[key] = grant

    def resolve(self, token: str) -> CredentialGrant | None:
        """Compare against all provisioned digests with constant-time comparisons."""
        if _TOKEN_PATTERN.fullmatch(token) is None:
            return None
        candidate = hashlib.sha256(token.encode("ascii")).digest()
        with self._lock:
            matched = None
            for key, grant in self._entries.items():
                if hmac.compare_digest(key, candidate):
                    matched = grant
            return matched

    def active(self, grant: CredentialGrant) -> bool:
        """Recheck an accepted grant after receiving a streamed request body."""
        with self._lock:
            return grant in self._entries.values()

    def revoke(self, handle: UUID) -> None:
        """Remove matching grants through trusted, in-process administration."""
        with self._lock:
            self._entries = {
                key: grant
                for key, grant in self._entries.items()
                if grant.handle != handle
            }

    def ready(self) -> bool:
        """Require at least one provisioned credential for local readiness."""
        with self._lock:
            return bool(self._entries)


@dataclass(frozen=True, slots=True)
class AuthenticatedCaller:
    """Identity and capability derived from a verified bearer lookup."""

    grant: CredentialGrant
    caller: VerifiedCaller

    def require_suite(self, suite: str, instant: datetime) -> None:
        """Check suite access independently of proposal permissions."""
        if not self.caller.permits(suite, instant):
            raise forbidden()


def authenticate(
    token: str, store: BearerStore, identities: IdentityProvider, instant: datetime
) -> AuthenticatedCaller:
    """Resolve a current identity through controlled providers."""
    grant = store.resolve(token)
    if grant is None:
        raise auth_required()
    return authenticate_grant(grant, identities, instant)


def authenticate_grant(
    grant: CredentialGrant, identities: IdentityProvider, instant: datetime
) -> AuthenticatedCaller:
    """Resolve trusted identity after transport-specific credential validation."""
    candidate = identities.resolve(grant.handle)
    if not isinstance(candidate, VerifiedCaller):
        raise auth_required()
    try:
        caller = VerifiedCaller.model_validate(candidate)
    except ValidationError:
        raise auth_required() from None
    if not caller.valid_from <= instant < caller.expires_at:
        raise auth_required()
    return AuthenticatedCaller(grant, caller)
