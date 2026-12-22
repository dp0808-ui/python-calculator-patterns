"""Parameterized tests for CalculatorConfig loading and validation."""

import pytest

from app.calculator_config import CalculatorConfig
from app.exceptions import ConfigurationError


@pytest.mark.parametrize(
    "raw_bool,expected",
    [
        ("true", True),
        ("TRUE", True),
        ("1", True),
        ("yes", True),
        ("on", True),
        ("false", False),
        ("0", False),
        ("no", False),
        ("off", False),
    ],
)
def test_config_bool_parsing(monkeypatch, tmp_path, raw_bool, expected):
    env_file = tmp_path / ".env"
    env_file.write_text("", encoding="utf-8")
    monkeypatch.setenv("CALC_AUTO_SAVE", raw_bool)
    monkeypatch.setenv("CALC_MAX_HISTORY", "25")

    cfg = CalculatorConfig.from_env(str(env_file), override=True)
    assert cfg.auto_save is expected
    assert cfg.max_history == 25


def test_config_defaults_without_env_file(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("CALC_HISTORY_FILE", raising=False)
    monkeypatch.delenv("CALC_LOG_FILE", raising=False)
    monkeypatch.delenv("CALC_AUTO_SAVE", raising=False)
    monkeypatch.delenv("CALC_MAX_HISTORY", raising=False)

    cfg = CalculatorConfig.from_env()
    assert cfg.history_file == "history.csv"
    assert cfg.log_file == "calculator.log"
    assert cfg.auto_save is True
    assert cfg.max_history == 100


@pytest.mark.parametrize(
    "env_updates",
    [
        {"CALC_AUTO_SAVE": "maybe"},
        {"CALC_MAX_HISTORY": "not-an-int"},
        {"CALC_MAX_HISTORY": "0"},
        {"CALC_MAX_HISTORY": "-5"},
        {"CALC_HISTORY_FILE": "   "},
        {"CALC_LOG_FILE": "   "},
    ],
)
def test_config_invalid_values_raise(monkeypatch, tmp_path, env_updates):
    env_file = tmp_path / ".env"
    env_file.write_text("", encoding="utf-8")
    for k, v in env_updates.items():
        monkeypatch.setenv(k, v)

    with pytest.raises(ConfigurationError):
        CalculatorConfig.from_env(str(env_file), override=True)
