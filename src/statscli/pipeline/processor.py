"""Класс-конвейер для последовательной обработки числовых данных."""

import logging
from typing import Callable, Iterator

from statscli.decorators import measure_time

logger = logging.getLogger("statscli")


class StatsPipeline:
    """Последовательно применяет список преобразователей к данным."""

    def __init__(
        self, transforms: list[Callable[[list[float]], list[float]]]
    ) -> None:
        self._transforms = list(transforms)

    @measure_time
    def process(self, data: list[float]) -> list[float]:
        """Выполняет все шаги конвейера и логирует промежуточные результаты."""
        current = list(data)
        for transform in self._transforms:
            name = getattr(transform, "__name__", "unknown")
            current = transform(current)
            logger.debug("[%s] осталось элементов: %d", name, len(current))
        return current

    def __len__(self) -> int:
        """Возвращает количество шагов в конвейере."""
        return len(self._transforms)

    def __iter__(self) -> Iterator[Callable[[list[float]], list[float]]]:
        """Возвращает итератор по преобразователям конвейера."""
        return iter(self._transforms)
