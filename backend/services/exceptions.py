"""Redacted failures at application boundaries."""


class ServiceError(RuntimeError):
    """An operational authorisation could not complete."""


class IdentityError(ServiceError):
    """No verified or eligible caller was established."""


class ProviderError(ServiceError):
    """A required controlled provider did not supply usable state."""


class AuditError(ServiceError):
    """Mandatory decision journalling did not complete."""
