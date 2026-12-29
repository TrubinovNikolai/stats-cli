"""Фабрики-замыкания для фильтрации и нормализации числовых рядов."""

import math
from typing import Callable

TransformFunc = Callable[[list[float]], list[float]]


def create_outlier_filter(threshold: float) -> TransformFunc:
    """Создаёт фильтр выбросов по максимальному пороговому значению.

    Args:
        threshold: Максимально допустимое абсолютное значение.

    Returns:
        TransformFunc: Функция фильтрации списка чисел.
    """
    def outlier_filter(data: list[float]) -> list[float]:
        return [x for x in data if abs(x) <= threshold]

    outlier_filter.__name__ = f"outlier_filter(<={threshold})"
    return outlier_filter


def create_range_filter(min_v: float, max_v: float) -> TransformFunc:
    """Создаёт фильтр значений, попадающих в диапазон [min_v, max_v].

    Args:
        min_v: Нижняя граница диапазона.
        max_v: Верхняя граница диапазона.

    Returns:
        TransformFunc: Функция фильтрации списка чисел.
    """
    def range_filter(data: list[float]) -> list[float]:
        return [x for x in data if min_v <= x <= max_v]

    range_filter.__name__ = f"range_filter([{min_v}, {max_v}])"
    return range_filter


def create_normalizer(method: str = "minmax") -> TransformFunc:
    """Создаёт преобразователь нормализации числового ряда.

    Args:
        method: Метод нормализации ('minmax' или 'zscore').

    Returns:
        TransformFunc: Функция нормализации списка чисел.

    Raises:
        ValueError: Если передан неизвестный метод нормализации.
    """
    if method not in ("minmax", "zscore"):
        raise ValueError(f"Неизвестный метод нормализации: {method}")

    def normalizer(data: list[float]) -> list[float]:
        if not data:
            return []
        if method == "minmax":
            min_val = min(data)
            max_val = max(data)
            span = max_val - min_val
            if span == 0:
                return [0.0 for _ in data]
            return [round((x - min_val) / span, 6) for x in data]

        mean_val = sum(data) / len(data)
        variance = sum((x - mean_val) ** 2 for x in data) / len(data)
        std_val = math.sqrt(variance)
        if std_val == 0:
            return [0.0 for _ in data]
        return [round((x - mean_val) / std_val, 6) for x in data]

    normalizer.__name__ = f"normalizer({method})"
    return normalizer


def create_pipeline(transforms: list[TransformFunc]) -> TransformFunc:
    """Объединяет список преобразователей в единую функцию-конвейер.

    Args:
        transforms: Список функций-преобразователей.

    Returns:
        TransformFunc: Функция последовательного применения преобразований.
    """
    def pipeline_func(data: list[float]) -> list[float]:
        current = list(data)
        for transform in transforms:
            current = transform(current)
        return current

    pipeline_func.__name__ = "custom_pipeline"
    return pipeline_func
