"""Parameterized tests for arithmetic strategies and OperationFactory."""

import math
import pytest

from app.exceptions import OperationError
from app.operations import OperationFactory, RootStrategy


@pytest.mark.parametrize(
    "op,a,b,expected",
    [
        ("add", 2, 3, 5.0),
        ("+", -4, 1.5, -2.5),
        ("subtract", 10, 4, 6.0),
        ("sub", 5, 8, -3.0),
        ("-", 0, 0, 0.0),
        ("multiply", 3, 5, 15.0),
        ("mul", -2, 4, -8.0),
        ("*", 1.5, 2, 3.0),
        ("divide", 20, 4, 5.0),
        ("div", 7, 2, 3.5),
        ("/", -9, 3, -3.0),
        ("power", 2, 3, 8.0),
        ("pow", 5, 0, 1.0),
        ("^", 4, 0.5, 2.0),
        ("**", 2, -1, 0.5),
        ("root", 9, 2, 3.0),
        ("root", 27, 3, 3.0),
        ("root", -8, 3, -2.0),
    ],
)
def test_factory_operations_positive(op, a, b, expected):
    strategy = OperationFactory.create(op)
    result = strategy.execute(float(a), float(b))
    assert math.isclose(result, expected, rel_tol=1e-9, abs_tol=1e-9)


@pytest.mark.parametrize(
    "op,a,b",
    [
        ("divide", 10, 0),
        ("/", -5, 0),
        ("power", 0, -1),
        ("power", 1e308, 1e308),
        ("root", 16, 0),
        ("root", -16, 2),
        ("root", -16, 1.5),
    ],
)
def test_operations_negative_math_errors(op, a, b):
    strategy = OperationFactory.create(op)
    with pytest.raises(OperationError):
        strategy.execute(float(a), float(b))


@pytest.mark.parametrize("bad_op", ["", "   ", "modulo", "unknown", "sqrt"])
def test_factory_unknown_operation_raises(bad_op):
    with pytest.raises(OperationError):
        OperationFactory.create(bad_op)


def test_supported_operations_and_direct_root_strategy():
    ops = OperationFactory.supported_operations()
    assert "add" in ops
    assert "root" in ops
    assert RootStrategy().execute(8.0, 3.0) == pytest.approx(2.0)


def test_power_strategy_overflow_branch(monkeypatch):
    from app.exceptions import OperationError
    from app.operations import PowerStrategy

    class _BoomFloat(float):
        def __pow__(self, other):
            raise OverflowError("boom")

    with pytest.raises(OperationError):
        PowerStrategy().execute(_BoomFloat(2.0), 3.0)






def test_power_strategy_non_finite_result():
    from app.exceptions import OperationError
    from app.operations import PowerStrategy

    with pytest.raises(OperationError, match="non-finite"):
        PowerStrategy().execute(float("inf"), 1.0)


def test_power_strategy_non_finite_result():
    from app.exceptions import OperationError
    from app.operations import PowerStrategy

    with pytest.raises(OperationError, match="non-finite"):
        PowerStrategy().execute(float("inf"), 1.0)
