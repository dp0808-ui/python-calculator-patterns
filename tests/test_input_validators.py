"""Parameterized tests for LBYL/EAFP input validators."""

import math
import pytest

from app.exceptions import ValidationError
from app.input_validators import parse_command, parse_number


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("5", 5.0),
        ("  -3.25 ", -3.25),
        (10, 10.0),
        (2.5, 2.5),
    ],
)
def test_parse_number_valid(raw, expected):
    assert parse_number(raw) == pytest.approx(expected)


@pytest.mark.parametrize(
    "bad_raw",
    [
        None,
        True,
        False,
        "",
        "   ",
        "abc",
        "nan",
        "inf",
        "-inf",
        math.nan,
        math.inf,
        [1, 2],
    ],
)
def test_parse_number_invalid(bad_raw):
    with pytest.raises(ValidationError):
        parse_number(bad_raw)


@pytest.mark.parametrize(
    "line,expected_cmd,expected_args",
    [
        ("", "", []),
        ("   \t\n ", "", []),
        (None, "", []),  # type: ignore[arg-type]
        ("add 2 3", "add", ["2", "3"]),
        ("  HISTORY  ", "history", []),
        ("Root 27 3", "root", ["27", "3"]),
    ],
)
def test_parse_command(line, expected_cmd, expected_args):
    cmd, args = parse_command(line)
    assert cmd == expected_cmd
    assert args == expected_args
