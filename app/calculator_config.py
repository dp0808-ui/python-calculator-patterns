"""Configuration management using environment variables and python-dotenv."""

from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import load_dotenv

from app.exceptions import ConfigurationError

_TRUE_VALUES = {"1", "true", "yes", "on"}
_FALSE_VALUES = {"0", "false", "no", "off"}


def _parse_bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    raise ConfigurationError(f"Invalid boolean for {name}: '{raw}'.")


def _parse_positive_int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ConfigurationError(f"Invalid integer for {name}: '{raw}'.") from exc
    if value <= 0:
        raise ConfigurationError(f"{name} must be a positive integer, got {value}.")
    return value


@dataclass(frozen=True)
class CalculatorConfig:
    """Validated runtime settings for the calculator application."""

    history_file: str = "history.csv"
    log_file: str = "calculator.log"
    auto_save: bool = True
    max_history: int = 100

    @classmethod
    def from_env(cls, env_file: str | None = None, *, override: bool = False) -> "CalculatorConfig":
        if env_file is not None:
            load_dotenv(dotenv_path=env_file, override=override)
        else:
            load_dotenv(override=override)

        history_file = (os.getenv("CALC_HISTORY_FILE") or "history.csv").strip()
        log_file = (os.getenv("CALC_LOG_FILE") or "calculator.log").strip()
        if not history_file:
            raise ConfigurationError("CALC_HISTORY_FILE cannot be empty.")
        if not log_file:
            raise ConfigurationError("CALC_LOG_FILE cannot be empty.")

        auto_save = _parse_bool_env("CALC_AUTO_SAVE", True)
        max_history = _parse_positive_int_env("CALC_MAX_HISTORY", 100)

        return cls(
            history_file=history_file,
            log_file=log_file,
            auto_save=auto_save,
            max_history=max_history,
        )
