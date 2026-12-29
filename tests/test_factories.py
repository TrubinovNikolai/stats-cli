"""Юнит-тесты для фабрик-замыканий."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from statscli.factories import (  # noqa: E402
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)


@pytest.fixture
def sample_values() -> list[float]:
    return [10.0, 12.0, 15.0, 100.0, 14.0]


def test_outlier_filter_removes_outliers(sample_values: list[float]) -> None:
    flt = create_outlier_filter(20.0)
    assert flt(sample_values) == [10.0, 12.0, 15.0, 14.0]


@pytest.mark.parametrize(
    "min_v,max_v,expected",
    [
        (10.0, 15.0, [10.0, 12.0, 15.0, 14.0]),
        (12.0, 14.0, [12.0, 14.0]),
        (200.0, 300.0, []),
    ],
)
def test_range_filter_parametrized(
    min_v: float, max_v: float, expected: list[float], sample_values: list[float]
) -> None:
    flt = create_range_filter(min_v, max_v)
    assert flt(sample_values) == expected


def test_factories_are_independent() -> None:
    flt_low = create_outlier_filter(12.0)
    flt_high = create_outlier_filter(50.0)
    data = [10.0, 25.0, 60.0]
    assert flt_low(data) == [10.0]
    assert flt_high(data) == [10.0, 25.0]


def test_normalizer_minmax_and_zscore() -> None:
    minmax = create_normalizer("minmax")
    assert minmax([10.0, 20.0, 30.0]) == [0.0, 0.5, 1.0]

    zscore = create_normalizer("zscore")
    res = zscore([10.0, 20.0, 30.0])
    assert res[1] == 0.0
    assert res[0] < 0 < res[2]


def test_create_pipeline_order() -> None:
    pipe = create_pipeline([create_outlier_filter(20.0), create_normalizer("minmax")])
    assert pipe([10.0, 20.0, 100.0]) == [0.0, 1.0]
