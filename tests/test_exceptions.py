"""Parameterized tests for calculator exception hierarchy."""

import pytest

from app.exceptions import (
    CalculatorError,
    ConfigurationError,
    HistoryError,
    OperationError,
    ValidationError,
)


@pytest.mark.parametrize(
    "exc_cls,message",
    [
        (CalculatorError, "base error"),
        (ValidationError, "bad input"),
        (OperationError, "bad op"),
        (ConfigurationError, "bad config"),
        (HistoryError, "bad history"),
    ],
)
def test_exception_hierarchy_and_message(exc_cls, message):
    err = exc_cls(message)
    assert isinstance(err, CalculatorError)
    assert str(err) == message
