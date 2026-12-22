"""Immutable calculation value object."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class Calculation:
    """Represents a single completed calculation record."""

    operation: str
    a: float
    b: float
    result: float
    timestamp: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            object.__setattr__(self, "timestamp", _utc_now_iso())

    def to_dict(self) -> dict[str, object]:
        return {
            "operation": self.operation,
            "a": self.a,
            "b": self.b,
            "result": self.result,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, row: dict[str, object]) -> "Calculation":
        return cls(
            operation=str(row["operation"]),
            a=float(row["a"]),  # type: ignore[arg-type]
            b=float(row["b"]),  # type: ignore[arg-type]
            result=float(row["result"]),  # type: ignore[arg-type]
            timestamp=str(row.get("timestamp") or ""),
        )
