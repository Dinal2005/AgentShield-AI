"""Short-lived, server-managed sessions for the loopback demonstration."""

import hashlib
from secrets import token_urlsafe
from threading import Lock
from time import monotonic
from uuid import UUID

from fastapi import Request

from backend.api.errors import forbidden
from backend.api.security import CredentialGrant

LOCAL_PRINCIPAL = UUID(int=22)
LOCAL_GRANT = CredentialGrant(UUID(int=32))
COOKIE = "agentshield_local_demo"
SESSION_SECONDS = 30 * 60


class LocalDemoSessions:
    """Store only opaque session digests in bounded process-local state."""

    def __init__(self, origin: str) -> None:
        self.origin = origin
        self._sessions: dict[bytes, float] = {}
        self._lock = Lock()

    def check_request(self, request: Request) -> None:
        """Require a direct loopback peer and same-origin dashboard fetch."""
        if (
            request.client is None
            or request.client.host not in {"127.0.0.1", "::1"}
            or any(
                name in request.headers
                for name in (
                    "forwarded",
                    "x-forwarded-for",
                    "x-forwarded-host",
                    "x-forwarded-proto",
                )
            )
            or request.headers.getlist("sec-fetch-site") != ["same-origin"]
            or request.headers.getlist("x-agentshield-local") != ["1"]
            or (
                request.method == "POST"
                and request.headers.getlist("origin") != [self.origin]
            )
        ):
            raise forbidden()

    @staticmethod
    def _digest(token: str) -> bytes:
        return hashlib.sha256(token.encode()).digest()

    def open(self, previous: str) -> str:
        token = token_urlsafe(32)
        now = monotonic()
        with self._lock:
            self._sessions = {
                key: expiry for key, expiry in self._sessions.items() if expiry > now
            }
            self._sessions.pop(self._digest(previous), None)
            if len(self._sessions) >= 64:
                raise forbidden()
            self._sessions[self._digest(token)] = now + SESSION_SECONDS
        return token

    def active(self, token: str) -> bool:
        with self._lock:
            return self._sessions.get(self._digest(token), 0) > monotonic()

    def close(self, token: str) -> None:
        with self._lock:
            self._sessions.pop(self._digest(token), None)
