"""Parameterized tests for Memento and Caretaker undo/redo behavior."""

import pytest

from app.calculation import Calculation
from app.calculator_memento import Caretaker


def _calc(result: float) -> Calculation:
    return Calculation(operation="add", a=result, b=0.0, result=result, timestamp="2026-12-21T00:00:00+00:00")


def test_caretaker_empty_undo_and_redo():
    caretaker = Caretaker()
    assert not caretaker.can_undo()
    assert not caretaker.can_redo()
    assert caretaker.undo([]) is None
    assert caretaker.redo([]) is None


@pytest.mark.parametrize("steps", [1, 2, 3])
def test_caretaker_backup_undo_redo_and_clear(steps):
    caretaker = Caretaker()
    history: list[Calculation] = []

    for i in range(1, steps + 1):
        caretaker.backup(history)
        history = [*history, _calc(float(i))]

    assert caretaker.can_undo()
    assert not caretaker.can_redo()

    prev = caretaker.undo(history)
    assert prev is not None
    assert len(prev) == steps - 1
    assert caretaker.can_redo()

    redone = caretaker.redo(prev)
    assert redone is not None
    assert len(redone) == steps

    caretaker.clear()
    assert not caretaker.can_undo()
    assert not caretaker.can_redo()
