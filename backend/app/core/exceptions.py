"""Custom exceptions for LLM and AI-related errors."""


class LLMAPIError(Exception):
    """Base exception for LLM API errors."""

    pass


class RateLimitError(LLMAPIError):
    """Raised when API rate limit is exceeded."""

    pass


class LLMTimeoutError(LLMAPIError):
    """Raised when LLM request times out."""

    pass


class InvalidPromptError(LLMAPIError):
    """Raised when prompt validation fails."""

    pass


class LLMConnectionError(LLMAPIError):
    """Raised when connection to LLM API fails."""

    pass
