"""Input parsing and validation helpers using LBYL and EAFP paradigms."""

from __future__ import annotations

import math

from app.exceptions import ValidationError


def parse_number(value: object) -> float:
    """Parse ``value`` into a finite float using LBYL checks and EAFP conversion."""
    # LBYL: guard against missing or non-scalar inputs before attempting conversion
    if value is None or isinstance(value, bool):
        raise ValidationError("Operand must be a valid number.")

    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned:
            raise ValidationError("Operand cannot be empty.")
        raw_input: object = cleaned
    else:
        raw_input = value

    # EAFP: attempt conversion directly and handle failures
    try:
        number = float(raw_input)  # type: ignore[arg-type]
    except (ValueError, TypeError) as exc:
        raise ValidationError(f"Invalid numeric operand: '{value}'.") from exc

    if math.isnan(number) or math.isinf(number):
        raise ValidationError("Operand must be a finite number.")

    return number


def parse_command(line: str) -> tuple[str, list[str]]:
    """Split a REPL input line into ``(command, args)``."""
    # LBYL: check for blank input before splitting
    if not isinstance(line, str) or not line.strip():
        return "", []

    parts = line.strip().split()
    return parts[0].lower(), parts[1:]
