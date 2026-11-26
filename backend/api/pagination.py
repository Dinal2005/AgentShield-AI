"""Bound and authenticate process-local list cursors."""

import hmac
import re
from secrets import token_bytes
from typing import Generic, TypeVar

from pydantic import BaseModel

from backend.api.errors import invalid_request

Item = TypeVar("Item")


class Page(BaseModel, Generic[Item]):
    """A bounded page and optional continuation cursor."""

    items: tuple[Item, ...]
    next_cursor: str | None


class Paginator:
    """Bind offsets to a principal, route and filter using a per-process key."""

    def __init__(self) -> None:
        self._key = token_bytes(32)

    def _tag(self, binding: str, offset: str) -> str:
        return hmac.digest(self._key, f"{binding}/{offset}".encode(), "sha256").hex()

    def decode(self, binding: str, cursor: str | None) -> int:
        """Verify a cursor for the collection before querying it."""
        if cursor is None:
            return 0
        match = re.fullmatch(r"([1-9][0-9]{0,18})\.([0-9a-f]{64})", cursor)
        if match is None or not hmac.compare_digest(
            self._tag(binding, match[1]), match[2]
        ):
            raise invalid_request()
        offset = int(match[1])
        if offset > 2**63 - 1:
            raise invalid_request()
        return offset

    def encode(self, binding: str, position: int) -> str:
        """Create a continuation token for an observed position."""
        offset = str(position)
        return f"{offset}.{self._tag(binding, offset)}"

    def page(
        self, items: tuple[Item, ...], binding: str, cursor: str | None, limit: int
    ) -> Page[Item]:
        """Page over a bounded metadata catalogue."""
        start = self.decode(binding, cursor)
        if start > len(items):
            raise invalid_request()
        end = start + limit
        return Page(
            items=items[start:end],
            next_cursor=self.encode(binding, end) if end < len(items) else None,
        )
