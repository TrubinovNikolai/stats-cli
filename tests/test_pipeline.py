"""Юнит-тесты для конвейера StatsPipeline и запуска CLI."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from main import main  # noqa: E402
from statscli.factories import create_normalizer, create_outlier_filter  # noqa: E402
from statscli.pipeline import StatsPipeline  # noqa: E402


def test_pipeline_process_len_iter() -> None:
    transforms = [create_outlier_filter(50.0), create_normalizer("minmax")]
    pipeline = StatsPipeline(transforms)
    assert len(pipeline) == 2
    assert list(pipeline) == transforms
    assert pipeline.process([0.0, 10.0, 100.0]) == [0.0, 1.0]


def test_cli_exit_codes_and_modes(tmp_path: Path) -> None:
    in_file = tmp_path / "in.json"
    out_file = tmp_path / "out.json"
    in_file.write_text("[10.0, 20.0, 100.0]", encoding="utf-8")

    code_ok = main(
        ["-i", str(in_file), "-o", str(out_file), "-m", "process", "--outlier-threshold", "50"]
    )
    assert code_ok == 0
    assert out_file.exists()

    code_missing = main(["-i", str(tmp_path / "absent.txt")])
    assert code_missing == 1

    bad_file = tmp_path / "bad.json"
    bad_file.write_text("[1, 2", encoding="utf-8")
    code_bad_json = main(["-i", str(bad_file)])
    assert code_bad_json == 3
