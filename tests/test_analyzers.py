"""Юнит-тесты для класса Dataset и граничных случаев."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from statscli.analyzers import Dataset  # noqa: E402
from statscli.factories import create_outlier_filter  # noqa: E402


@pytest.fixture
def dataset() -> Dataset:
    return Dataset([10.0, 20.0, 30.0, 40.0])


def test_dataset_magic_methods_and_history(dataset: Dataset) -> None:
    assert len(dataset) == 4
    assert dataset[1] == 20.0
    assert "Dataset(count=4" in str(dataset)

    dataset(create_outlier_filter(25.0))
    assert len(dataset) == 2
    assert dataset.history() == ["outlier_filter(<=25.0)"]


def test_dataset_classmethods(tmp_path: Path) -> None:
    txt_file = tmp_path / "nums.txt"
    txt_file.write_text("1.5\n2.5\n3.0\n", encoding="utf-8")
    ds_txt = Dataset.from_file(txt_file)
    assert ds_txt.data == [1.5, 2.5, 3.0]

    json_file = tmp_path / "nums.json"
    json_file.write_text("[4.0, 5.0]", encoding="utf-8")
    ds_json = Dataset.from_file(json_file)
    assert ds_json.data == [4.0, 5.0]


def test_dataset_stats_calculation(dataset: Dataset) -> None:
    stats = dataset.compute_stats()
    assert stats["count"] == 4
    assert stats["mean"] == 25.0
    assert stats["median"] == 25.0
    assert stats["range"] == 30.0


def test_edge_cases_empty_and_invalid_json(tmp_path: Path) -> None:
    empty_ds = Dataset([])
    assert empty_ds.compute_stats()["mean"] == 0.0

    broken = tmp_path / "broken.json"
    broken.write_text("{broken", encoding="utf-8")
    with pytest.raises(ValueError):
        Dataset.from_file(broken)
