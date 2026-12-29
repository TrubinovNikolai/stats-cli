"""Юнит-тесты для декораторов."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from statscli.decorators import count_calls, log_calls, measure_time, retry  # noqa: E402


def test_count_calls_tracks_independently() -> None:
    @count_calls
    def f1(x: int) -> int:
        return x + 1

    @count_calls
    def f2(x: int) -> int:
        return x * 2

    f1(1)
    f1(2)
    f2(3)
    assert f1.call_count == 2
    assert f2.call_count == 1


def test_retry_succeeds_after_failure() -> None:
    attempts = 0

    @retry(times=3)
    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            raise RuntimeError("temporary")
        return "ok"

    assert flaky() == "ok"
    assert attempts == 2


def test_retry_raises_after_all_attempts() -> None:
    @retry(times=2)
    def always_fails() -> None:
        raise ValueError("fail")

    with pytest.raises(ValueError, match="fail"):
        always_fails()


def test_decorators_preserve_metadata() -> None:
    @log_calls
    @measure_time
    @count_calls
    def sample_func(a: int) -> int:
        """Тестовая документация."""
        return a

    assert sample_func.__name__ == "sample_func"
    assert sample_func.__doc__ == "Тестовая документация."
    assert sample_func(5) == 5
