"""statscli — консольная утилита для статистического анализа числовых рядов."""

__version__ = "1.0.0"

from .analyzers import Dataset
from .decorators import count_calls, log_calls, measure_time, retry
from .factories import (
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)
from .logger import setup_logging
from .pipeline import StatsPipeline

__all__ = [
    "__version__",
    "Dataset",
    "StatsPipeline",
    "setup_logging",
    "create_outlier_filter",
    "create_range_filter",
    "create_normalizer",
    "create_pipeline",
    "log_calls",
    "count_calls",
    "retry",
    "measure_time",
]
