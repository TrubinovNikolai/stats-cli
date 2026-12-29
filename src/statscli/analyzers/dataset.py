"""Класс-анализатор числового набора данных с расчётом статистик."""

import json
import math
from pathlib import Path
from typing import Callable


class Dataset:
    """Хранит числовой ряд, применяет преобразователи и вычисляет статистики."""

    def __init__(self, values: list[float]) -> None:
        self._data: list[float] = [float(x) for x in values]
        self._history: list[str] = []

    @classmethod
    def from_file(cls, path: Path) -> "Dataset":
        """Создаёт объект Dataset из .txt или .json файла."""
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            return cls([])
        if path.suffix.lower() == ".json":
            raw = json.loads(content)
            if not isinstance(raw, list):
                raise ValueError("JSON-файл должен содержать список чисел")
            return cls([float(item) for item in raw])
        return cls.from_string(content)

    @classmethod
    def from_string(cls, text: str) -> "Dataset":
        """Создаёт объект Dataset из многострочного текста с числами."""
        values: list[float] = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped:
                values.append(float(stripped))
        return cls(values)

    @property
    def data(self) -> list[float]:
        """Возвращает копию текущих числовых данных."""
        return list(self._data)

    def history(self) -> list[str]:
        """Возвращает историю имён применённых преобразователей."""
        return list(self._history)

    def __call__(self, transformer: Callable[[list[float]], list[float]]) -> "Dataset":
        """Применяет преобразователь к данным и сохраняет имя в историю."""
        self._data = transformer(self._data)
        name = getattr(transformer, "__name__", "unknown_transformer")
        self._history.append(name)
        return self

    def __len__(self) -> int:
        """Возвращает количество элементов в наборе данных."""
        return len(self._data)

    def __getitem__(self, index: int | slice) -> float | list[float]:
        """Позволяет обращаться к элементам набора данных по индексу."""
        return self._data[index]

    def __str__(self) -> str:
        """Возвращает краткое строковое представление набора данных."""
        preview = self._data[:5]
        return f"Dataset(count={len(self)}, preview={preview})"

    def compute_stats(self) -> dict[str, float | int]:
        """Вычисляет основные статистические показатели выборки."""
        n = len(self._data)
        if n == 0:
            return {
                "count": 0,
                "mean": 0.0,
                "median": 0.0,
                "variance": 0.0,
                "std_dev": 0.0,
                "min": 0.0,
                "max": 0.0,
                "range": 0.0,
            }

        sorted_data = sorted(self._data)
        mean_val = sum(sorted_data) / n
        mid = n // 2
        if n % 2 == 1:
            median_val = sorted_data[mid]
        else:
            median_val = (sorted_data[mid - 1] + sorted_data[mid]) / 2

        variance_val = sum((x - mean_val) ** 2 for x in sorted_data) / n
        std_val = math.sqrt(variance_val)
        min_val = sorted_data[0]
        max_val = sorted_data[-1]

        return {
            "count": n,
            "mean": round(mean_val, 4),
            "median": round(median_val, 4),
            "variance": round(variance_val, 4),
            "std_dev": round(std_val, 4),
            "min": round(min_val, 4),
            "max": round(max_val, 4),
            "range": round(max_val - min_val, 4),
        }
