class ServiceUnavailable(RuntimeError):
    """Raised when a required free-tier service is not configured or rejects a call."""


class UpstreamError(RuntimeError):
    """Raised when an external service returns an unusable response."""

