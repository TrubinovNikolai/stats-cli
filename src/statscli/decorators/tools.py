"""Декораторы для логирования, подсчёта вызовов, повторов и замера времени."""

import functools
import logging
import time
from typing import Any, Callable

logger = logging.getLogger("statscli")


def log_calls(func: Callable) -> Callable:
    """Логирует имя функции, аргументы и результат через модуль logging."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s: args=%s, kwargs=%s", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("Результат %s: %s", func.__name__, result)
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Подсчитывает количество вызовов декорированной функции."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов функции при возникновении исключения до times раз."""
    if times < 1:
        raise ValueError("Количество попыток должно быть >= 1")

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    last_exc = exc
                    logger.warning(
                        "Ошибка в %s (попытка %d/%d): %s",
                        func.__name__,
                        attempt,
                        times,
                        exc,
                    )
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


def measure_time(func: Callable) -> Callable:
    """Новый декоратор: замеряет время выполнения функции в миллисекундах."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.debug("Функция %s выполнена за %.3f мс", func.__name__, elapsed_ms)
        return result

    return wrapper
