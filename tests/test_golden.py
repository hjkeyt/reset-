"""Характеризационные (golden) тесты: фиксируют поведение v1 как эталон.

Каждый сценарий: файл .in (ввод пользователя) и .out (эталонный вывод программы v1).
Тест запускает CLI как отдельный процесс в чистой временной папке и сравнивает вывод.
Во время рефакторинга эти тесты гарантируют, что поведение не изменилось.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = Path(__file__).resolve().parent / "golden"
CLI_CMD = [sys.executable, "-m", "delivery"]
SRC = str(ROOT / "src")
SCENARIOS = sorted(p.stem for p in GOLDEN.glob("*.in"))


def run_cli(stdin_text, cwd):
    result = subprocess.run(
        CLI_CMD,
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=cwd,
        env={**os.environ, "PYTHONPATH": SRC},
        check=False,
    )
    return result.stdout


@pytest.mark.parametrize("name", SCENARIOS)
def test_cli_matches_golden_output(name, tmp_path):
    stdin_text = (GOLDEN / f"{name}.in").read_text(encoding="utf-8")
    expected = (GOLDEN / f"{name}.out").read_text(encoding="utf-8")
    assert run_cli(stdin_text, tmp_path) == expected


def test_orders_persist_between_runs(tmp_path):
    run_cli("1\nИван\n5\n100\nstandard\n\nn\n0\n", tmp_path)
    second = run_cli("2\n0\n", tmp_path)
    assert "№1 | Иван | standard | 1170.00 руб. | new" in second
