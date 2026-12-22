"""Facade Calculator class and interactive REPL loop."""

from __future__ import annotations

from typing import Callable

from app.calculation import Calculation
from app.calculator_config import CalculatorConfig
from app.calculator_memento import Caretaker
from app.exceptions import CalculatorError, ValidationError
from app.history import AutoSaveObserver, HistoryManager, LoggingObserver
from app.input_validators import parse_command, parse_number
from app.operations import OperationFactory

HELP_TEXT = (
    "Commands:\n"
    "  <op> <a> <b>  Run calculation (ops: add, subtract, multiply, divide, power, root)\n"
    "  history         Show calculation history\n"
    "  undo            Undo last history change\n"
    "  redo            Redo last undone change\n"
    "  clear           Clear calculation history\n"
    "  save            Save history to CSV\n"
    "  load            Load history from CSV\n"
    "  help            Show this help message\n"
    "  exit            Quit the REPL"
)


class Calculator:
    """Facade coordinating configuration, operations, memento, and history."""

    def __init__(self, config: CalculatorConfig | None = None) -> None:
        self.config = config or CalculatorConfig.from_env()
        self.caretaker = Caretaker()
        self.history = HistoryManager(
            history_file=self.config.history_file,
            max_history=self.config.max_history,
        )
        self.history.attach(LoggingObserver(self.config.log_file))
        self.history.attach(AutoSaveObserver(enabled=self.config.auto_save))

    def calculate(self, operation: str, raw_a: object, raw_b: object) -> Calculation:
        a = parse_number(raw_a)
        b = parse_number(raw_b)
        strategy = OperationFactory.create(operation)
        result = strategy.execute(a, b)

        self.caretaker.backup(self.history.records)
        calc = Calculation(
            operation=operation.strip().lower(),
            a=a,
            b=b,
            result=result,
        )
        self.history.add(calc)
        return calc

    def undo(self) -> bool:
        previous = self.caretaker.undo(self.history.records)
        if previous is None:
            return False
        self.history.replace_records(previous, event="undo")
        return True

    def redo(self) -> bool:
        restored = self.caretaker.redo(self.history.records)
        if restored is None:
            return False
        self.history.replace_records(restored, event="redo")
        return True

    def clear_history(self) -> None:
        self.caretaker.backup(self.history.records)
        self.history.clear()

    def save_history(self) -> str:
        return self.history.save_csv()

    def load_history(self) -> list[Calculation]:
        self.caretaker.backup(self.history.records)
        return self.history.load_csv()

    def format_history(self) -> str:
        if not self.history.records:
            return "No calculations in history."
        lines = [
            f"{idx + 1}. {calc.operation}({calc.a}, {calc.b}) = {calc.result}"
            for idx, calc in enumerate(self.history.records)
        ]
        return "\n".join(lines)


def execute_repl_line(calculator: Calculator, line: str) -> tuple[str, bool]:
    """Execute one REPL line and return ``(output_message, should_exit)``."""
    command, args = parse_command(line)
    if not command:
        return "", False

    if command == "exit":
        return "Goodbye.", True
    if command == "help":
        return HELP_TEXT, False
    if command == "history":
        return calculator.format_history(), False
    if command == "clear":
        calculator.clear_history()
        return "History cleared.", False
    if command == "undo":
        return ("Undid last action." if calculator.undo() else "Nothing to undo."), False
    if command == "redo":
        return ("Redid last action." if calculator.redo() else "Nothing to redo."), False
    if command == "save":
        saved_path = calculator.save_history()
        return f"Saved history to {saved_path}.", False
    if command == "load":
        calculator.load_history()
        return f"Loaded history from {calculator.config.history_file}.", False

    if len(args) != 2:
        raise ValidationError(f"Expected '<operation> <a> <b>', got: '{line.strip()}'.")

    calc = calculator.calculate(command, args[0], args[1])
    return f"{calc.result}", False


def run_repl(
    input_func: Callable[[str], str] = input,
    output_func: Callable[[str], None] = print,
    calculator: Calculator | None = None,
) -> None:
    """Run the interactive calculator REPL until ``exit`` or EOF."""
    calc = calculator or Calculator()
    output_func("Calculator REPL ready. Type 'help' for commands.")

    while True:
        try:
            line = input_func("calc> ")
        except EOFError:
            output_func("Goodbye.")
            break

        try:
            message, should_exit = execute_repl_line(calc, line)
        except CalculatorError as exc:
            output_func(f"Error: {exc}")
            continue

        if message:
            output_func(message)
        if should_exit:
            break


if __name__ == "__main__":  # pragma: no cover
    run_repl()
