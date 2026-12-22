"""Parameterized tests for Calculation value object."""

import pytest

from app.calculation import Calculation


@pytest.mark.parametrize(
    "op,a,b,result,timestamp",
    [
        ("add", 2.0, 3.0, 5.0, ""),
        ("divide", 10.0, 2.0, 5.0, "2026-12-21T00:00:00+00:00"),
    ],
)
def test_calculation_roundtrip(op, a, b, result, timestamp):
    calc = Calculation(operation=op, a=a, b=b, result=result, timestamp=timestamp)
    assert calc.timestamp != ""
    as_dict = calc.to_dict()
    rebuilt = Calculation.from_dict(as_dict)
    assert rebuilt == calc


def test_calculation_is_frozen():
    calc = Calculation(operation="add", a=1.0, b=2.0, result=3.0, timestamp="2026-12-21T00:00:00+00:00")
    with pytest.raises(AttributeError):
        calc.result = 99.0  # type: ignore[misc]
