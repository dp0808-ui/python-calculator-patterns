"""Arithmetic operation strategies and factory."""

from __future__ import annotations

from abc import ABC, abstractmethod
import math

from app.exceptions import OperationError


class OperationStrategy(ABC):
    """Strategy interface for binary arithmetic operations."""

    @abstractmethod
    def execute(self, a: float, b: float) -> float:
        """Execute the operation on operands ``a`` and ``b``."""


class AddStrategy(OperationStrategy):
    def execute(self, a: float, b: float) -> float:
        return a + b


class SubtractStrategy(OperationStrategy):
    def execute(self, a: float, b: float) -> float:
        return a - b


class MultiplyStrategy(OperationStrategy):
    def execute(self, a: float, b: float) -> float:
        return a * b


class DivideStrategy(OperationStrategy):
    def execute(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Division by zero is not allowed.")
        return a / b


class PowerStrategy(OperationStrategy):
    def execute(self, a: float, b: float) -> float:
        if a == 0 and b < 0:
            raise OperationError("Zero cannot be raised to a negative power.")
        try:
            result = a**b
        except (OverflowError, ValueError) as exc:
            raise OperationError(f"Power operation failed: {exc}") from exc
        if math.isnan(result) or math.isinf(result):
            raise OperationError("Power operation produced a non-finite result.")
        return float(result)


class RootStrategy(OperationStrategy):
    def execute(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Root degree cannot be zero.")
        if a < 0:
            # Check whether b is an odd integer so odd roots of negatives can work if needed
            if not b.is_integer() or int(b) % 2 == 0:
                raise OperationError("Cannot compute an even or fractional root of a negative number.")
            return -((-a) ** (1.0 / b))
        return a ** (1.0 / b)


class OperationFactory:
    """Factory creating strategy instances from operation names or aliases."""

    _REGISTRY: dict[str, type[OperationStrategy]] = {
        "add": AddStrategy,
        "+": AddStrategy,
        "subtract": SubtractStrategy,
        "sub": SubtractStrategy,
        "-": SubtractStrategy,
        "multiply": MultiplyStrategy,
        "mul": MultiplyStrategy,
        "*": MultiplyStrategy,
        "divide": DivideStrategy,
        "div": DivideStrategy,
        "/": DivideStrategy,
        "power": PowerStrategy,
        "pow": PowerStrategy,
        "^": PowerStrategy,
        "**": PowerStrategy,
        "root": RootStrategy,
    }

    @classmethod
    def create(cls, operation: str) -> OperationStrategy:
        key = operation.strip().lower()
        strategy_cls = cls._REGISTRY.get(key)
        if strategy_cls is None:
            raise OperationError(f"Unsupported operation: '{operation}'.")
        return strategy_cls()

    @classmethod
    def supported_operations(cls) -> tuple[str, ...]:
        return tuple(sorted(cls._REGISTRY.keys()))
