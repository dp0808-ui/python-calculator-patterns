"""Parameterized tests for Calculator facade and REPL loop."""

import pytest

from app.calculator_config import CalculatorConfig
from app.calculator_repl import Calculator, execute_repl_line, run_repl
from app.exceptions import ValidationError


def _make_calc(tmp_path, auto_save: bool = False) -> Calculator:
    cfg = CalculatorConfig(
        history_file=str(tmp_path / "history.csv"),
        log_file=str(tmp_path / "calc.log"),
        auto_save=auto_save,
        max_history=50,
    )
    return Calculator(config=cfg)


@pytest.mark.parametrize(
    "line,expected_substring",
    [
        ("", ""),
        ("help", "Commands:"),
        ("history", "No calculations in history."),
        ("undo", "Nothing to undo."),
        ("redo", "Nothing to redo."),
        ("add 2 3", "5.0"),
        ("history", "1. add(2.0, 3.0) = 5.0"),
        ("undo", "Undid last action."),
        ("redo", "Redid last action."),
        ("save", "Saved history to"),
        ("load", "Loaded history from"),
        ("clear", "History cleared."),
    ],
)
def test_execute_repl_line_sequence(tmp_path, line, expected_substring):
    calc = getattr(test_execute_repl_line_sequence, "_calc", None)
    if calc is None or line == "":
        calc = _make_calc(tmp_path)
        test_execute_repl_line_sequence._calc = calc

    out, should_exit = execute_repl_line(calc, line)
    assert should_exit is False
    assert expected_substring in out


@pytest.mark.parametrize("bad_line", ["add", "add 2", "add 2 3 4"])
def test_execute_repl_line_wrong_arity(tmp_path, bad_line):
    calc = _make_calc(tmp_path)
    with pytest.raises(ValidationError):
        execute_repl_line(calc, bad_line)


def test_run_repl_exit_and_errors(tmp_path):
    calc = _make_calc(tmp_path)
    inputs = iter(["add 10 5", "divide 1 0", "exit"])
    outputs: list[str] = []

    run_repl(input_func=lambda _prompt: next(inputs), output_func=outputs.append, calculator=calc)

    assert any("15.0" in line for line in outputs)
    assert any("Error:" in line for line in outputs)
    assert outputs[-1] == "Goodbye."


def test_run_repl_eof_and_default_config(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    outputs: list[str] = []

    def _eof(_prompt: str) -> str:
        raise EOFError

    run_repl(input_func=_eof, output_func=outputs.append)
    assert outputs[-1] == "Goodbye."


def test_run_repl_skips_empty_line_output(tmp_path):
    calc = _make_calc(tmp_path)
    inputs = iter(["", "exit"])
    outputs: list[str] = []

    run_repl(input_func=lambda _prompt: next(inputs), output_func=outputs.append, calculator=calc)
    assert outputs == ["Calculator REPL ready. Type 'help' for commands.", "Goodbye."]
