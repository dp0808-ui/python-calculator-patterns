"""Domain-specific exception hierarchy for the calculator application."""


class CalculatorError(Exception):
    """Base exception for all calculator errors."""


class ValidationError(CalculatorError):
    """Raised when user input or operand validation fails."""


class OperationError(CalculatorError):
    """Raised when an operation is unknown or mathematically invalid."""


class ConfigurationError(CalculatorError):
    """Raised when configuration values are missing or invalid."""


class HistoryError(CalculatorError):
    """Raised when saving, loading, or managing history fails."""
