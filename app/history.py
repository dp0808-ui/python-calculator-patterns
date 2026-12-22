"""Calculation history management with pandas DataFrames and Observer notifications."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from app.calculation import Calculation
from app.exceptions import HistoryError

HISTORY_COLUMNS = ["operation", "a", "b", "result", "timestamp"]


class HistoryObserver(ABC):
    """Observer interface reacting to history events."""

    @abstractmethod
    def update(self, event: str, history_manager: "HistoryManager", calculation: Calculation | None = None) -> None:
        """Handle a history state change notification."""


class LoggingObserver(HistoryObserver):
    """Appends human-readable event entries to a log file."""

    def __init__(self, log_file: str) -> None:
        self.log_file = log_file

    def update(self, event: str, history_manager: "HistoryManager", calculation: Calculation | None = None) -> None:
        path = Path(self.log_file)
        if path.parent and str(path.parent) not in ("", "."):
            path.parent.mkdir(parents=True, exist_ok=True)
        detail = ""
        if calculation is not None:
            detail = f" | {calculation.operation}({calculation.a}, {calculation.b}) = {calculation.result}"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"[{event}] count={len(history_manager.records)}{detail}\n")


class AutoSaveObserver(HistoryObserver):
    """Automatically persists history to CSV when enabled."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled

    def update(self, event: str, history_manager: "HistoryManager", calculation: Calculation | None = None) -> None:
        if self.enabled and event in {"add", "clear", "load"}:
            history_manager.save_csv()


class HistoryManager:
    """Stores calculations and manages pandas DataFrame serialization."""

    def __init__(self, history_file: str = "history.csv", max_history: int = 100) -> None:
        self.history_file = history_file
        self.max_history = max_history
        self.records: list[Calculation] = []
        self._observers: list[HistoryObserver] = []

    def attach(self, observer: HistoryObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: HistoryObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: str, calculation: Calculation | None = None) -> None:
        for observer in list(self._observers):
            observer.update(event, self, calculation)

    def add(self, calculation: Calculation) -> None:
        self.records.append(calculation)
        if len(self.records) > self.max_history:
            overflow = len(self.records) - self.max_history
            del self.records[:overflow]
        self.notify("add", calculation)

    def replace_records(self, calculations: list[Calculation], event: str = "restore") -> None:
        self.records = list(calculations)[-self.max_history :] if self.max_history > 0 else []
        self.notify(event)

    def clear(self) -> None:
        self.records.clear()
        self.notify("clear")

    def to_dataframe(self) -> pd.DataFrame:
        if not self.records:
            return pd.DataFrame(columns=HISTORY_COLUMNS)
        return pd.DataFrame([calc.to_dict() for calc in self.records], columns=HISTORY_COLUMNS)

    def save_csv(self, file_path: str | None = None) -> str:
        target = file_path or self.history_file
        path = Path(target)
        try:
            if path.parent and str(path.parent) not in ("", "."):
                path.parent.mkdir(parents=True, exist_ok=True)
            df = self.to_dataframe()
            df.to_csv(path, index=False)
        except OSError as exc:
            raise HistoryError(f"Failed to save history to '{target}': {exc}") from exc
        return str(path)

    def load_csv(self, file_path: str | None = None) -> list[Calculation]:
        target = file_path or self.history_file
        path = Path(target)
        if not path.exists():
            self.records = []
            self.notify("load")
            return []

        try:
            df = pd.read_csv(path)
        except pd.errors.EmptyDataError:
            self.records = []
            self.notify("load")
            return []
        except (OSError, pd.errors.ParserError) as exc:
            raise HistoryError(f"Failed to load history from '{target}': {exc}") from exc

        if df.empty:
            self.records = []
            self.notify("load")
            return []

        loaded: list[Calculation] = []
        for _, row in df.iterrows():
            loaded.append(Calculation.from_dict(row.to_dict()))
        self.records = loaded[-self.max_history :]
        self.notify("load")
        return list(self.records)


