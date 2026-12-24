"""Public, safe-to-display application errors."""


class FeedbackError(Exception):
    """Base class for known application failures."""


class ValidationError(FeedbackError):
    """Input violates the application's contract."""


class ModelError(FeedbackError):
    """A model failed to load, execute, or produce valid output."""
