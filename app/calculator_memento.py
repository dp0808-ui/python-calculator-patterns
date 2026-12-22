"""Memento and caretaker implementations for undo/redo state management."""

from __future__ import annotations

from dataclasses import dataclass

from app.calculation import Calculation


@dataclass(frozen=True)
class CalculatorMemento:
    """Immutable snapshot of calculation history."""

    state: tuple[Calculation, ...]


class Caretaker:
    """Manages undo and redo mementos for calculation history."""

    def __init__(self) -> None:
        self._undo_stack: list[CalculatorMemento] = []
        self._redo_stack: list[CalculatorMemento] = []

    def backup(self, calculations: list[Calculation]) -> None:
        """Save a snapshot of ``calculations`` and clear redo history."""
        self._undo_stack.append(CalculatorMemento(tuple(calculations)))
        self._redo_stack.clear()

    def can_undo(self) -> bool:
        return len(self._undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0

    def undo(self, current_calculations: list[Calculation]) -> list[Calculation] | None:
        """Restore the previous snapshot, pushing current state onto redo."""
        if not self._undo_stack:
            return None
        self._redo_stack.append(CalculatorMemento(tuple(current_calculations)))
        memento = self._undo_stack.pop()
        return list(memento.state)

    def redo(self, current_calculations: list[Calculation]) -> list[Calculation] | None:
        """Re-apply the next snapshot, pushing current state onto undo."""
        if not self._redo_stack:
            return None
        self._undo_stack.append(CalculatorMemento(tuple(current_calculations)))
        memento = self._redo_stack.pop()
        return list(memento.state)

    def clear(self) -> None:
        """Clear both undo and redo stacks."""
        self._undo_stack.clear()
        self._redo_stack.clear()
