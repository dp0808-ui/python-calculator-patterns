"""Parameterized tests for HistoryManager, pandas CSV I/O, and observers."""

import pytest

from app.calculation import Calculation
from app.exceptions import HistoryError
from app.history import AutoSaveObserver, HistoryManager, LoggingObserver


def _calc(n: float) -> Calculation:
    return Calculation(operation="add", a=n, b=1.0, result=n + 1.0, timestamp="2026-12-21T00:00:00+00:00")


def test_history_observers_attach_detach_and_logging(tmp_path):
    log_file = tmp_path / "logs" / "calc.log"
    csv_file = tmp_path / "data" / "history.csv"

    mgr = HistoryManager(history_file=str(csv_file), max_history=5)
    logger = LoggingObserver(str(log_file))
    auto_saver = AutoSaveObserver(enabled=True)

    mgr.attach(logger)
    mgr.attach(logger)  # duplicate attach is idempotent
    mgr.attach(auto_saver)

    mgr.add(_calc(2.0))
    assert csv_file.exists()
    assert log_file.exists()
    assert "add(2.0, 1.0) = 3.0" in log_file.read_text(encoding="utf-8")

    mgr.detach(auto_saver)
    mgr.detach(auto_saver)  # duplicate detach is safe
    mgr.clear()
    assert mgr.records == []


def test_history_max_history_trimming_and_dataframe(tmp_path):
    csv_file = tmp_path / "history.csv"
    mgr = HistoryManager(history_file=str(csv_file), max_history=2)
    assert mgr.to_dataframe().empty

    for i in range(4):
        mgr.add(_calc(float(i)))
    assert [c.a for c in mgr.records] == [2.0, 3.0]

    mgr.replace_records([_calc(10.0), _calc(20.0), _calc(30.0)], event="restore")
    assert [c.a for c in mgr.records] == [20.0, 30.0]

    mgr.replace_records([_calc(1.0)], event="restore_zero")
    mgr.max_history = 0
    mgr.replace_records([_calc(1.0)], event="restore_zero")
    assert mgr.records == []


def test_history_save_and_load_csv_roundtrip(tmp_path):
    csv_file = tmp_path / "history.csv"
    mgr = HistoryManager(history_file=str(csv_file), max_history=10)

    # Missing file loads empty list
    assert mgr.load_csv() == []

    mgr.add(_calc(5.0))
    mgr.add(_calc(6.0))
    saved = mgr.save_csv()
    assert saved == str(csv_file)

    mgr2 = HistoryManager(history_file=str(csv_file), max_history=10)
    loaded = mgr2.load_csv()
    assert len(loaded) == 2
    assert loaded[0].result == 6.0


def test_history_empty_csv_and_errors(tmp_path, monkeypatch):
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("", encoding="utf-8")
    mgr = HistoryManager(history_file=str(empty_csv), max_history=10)
    assert mgr.load_csv() == []

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("col1,col2\n1", encoding="utf-8")
    monkeypatch.setattr("pandas.read_csv", lambda *args, **kwargs: (_ for _ in ()).throw(OSError("boom")))
    with pytest.raises(HistoryError):
        mgr.load_csv(str(bad_csv))

    def _boom_to_csv(self, *args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr("pandas.DataFrame.to_csv", _boom_to_csv)
    mgr.add(_calc(1.0))
    with pytest.raises(HistoryError):
        mgr.save_csv(str(tmp_path / "out.csv"))


def test_history_relative_log_file_and_empty_replace(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    logger = LoggingObserver("calc.log")
    mgr = HistoryManager(history_file="history.csv", max_history=1)
    mgr.attach(logger)
    mgr.add(_calc(1.0))
    assert (tmp_path / "calc.log").exists()

    mgr.replace_records([_calc(2.0)], event="restore_zero")
    mgr.max_history = -1
    mgr.replace_records([_calc(3.0)], event="restore_negative")
    assert mgr.records == []


def test_history_zero_max_history_and_empty_df(monkeypatch, tmp_path):
    import pandas as pd

    mgr = HistoryManager(history_file=str(tmp_path / "h.csv"), max_history=0)
    mgr.replace_records([_calc(1.0)], event="restore_zero")
    assert mgr.records == []

    csv_file = tmp_path / "header_only.csv"
    csv_file.write_text("operation,a,b,result,timestamp\n", encoding="utf-8")
    mgr2 = HistoryManager(history_file=str(csv_file), max_history=5)
    assert mgr2.load_csv() == []


def test_history_replace_records_zero_cap_branches(tmp_path):
    mgr = HistoryManager(history_file=str(tmp_path / "cap.csv"), max_history=2)
    mgr.add(_calc(1.0))
    mgr.max_history = 0

    mgr.replace_records([], event="empty_with_zero_cap")
    assert mgr.records == []

    mgr.replace_records([_calc(2.0)], event="non_empty_with_zero_cap")
    assert mgr.records == []


def test_history_to_dataframe_non_empty(tmp_path):
    mgr = HistoryManager(history_file=str(tmp_path / "df.csv"), max_history=5)
    mgr.add(_calc(4.0))
    df = mgr.to_dataframe()
    assert len(df) == 1
    assert df.iloc[0]["result"] == 5.0


def test_history_save_csv_relative_current_dir(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    mgr = HistoryManager(history_file="default.csv", max_history=5)
    saved = mgr.save_csv("explicit.csv")
    assert saved == "explicit.csv"
    assert (tmp_path / "explicit.csv").exists()
