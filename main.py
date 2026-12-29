"""Точка входа CLI-утилиты stats-cli."""

import argparse
import json
import logging
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from statscli import (  # noqa: E402
    Dataset,
    StatsPipeline,
    __version__,
    create_normalizer,
    create_outlier_filter,
    create_range_filter,
    setup_logging,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="stats-cli",
        description="Калькулятор статистических показателей и фильтрации числовых рядов.",
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному файлу (.txt или .json)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="data/output.txt",
        help="Путь к выходному файлу (по умолчанию: data/output.txt)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы утилиты: process, analyze или stats",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод отладочных сообщений (DEBUG)",
    )
    parser.add_argument(
        "--outlier-threshold",
        type=float,
        default=None,
        help="Порог фильтрации выбросов (оставляет |x| <= threshold)",
    )
    parser.add_argument(
        "--min-value",
        type=float,
        default=None,
        help="Нижняя граница диапазона значений",
    )
    parser.add_argument(
        "--max-value",
        type=float,
        default=None,
        help="Верхняя граница диапазона значений",
    )
    parser.add_argument(
        "--normalize",
        choices=["minmax", "zscore"],
        default=None,
        help="Метод нормализации данных (minmax или zscore)",
    )
    return parser.parse_args(argv)


def build_transforms(args: argparse.Namespace) -> list:
    """Собирает список преобразователей из аргументов CLI."""
    transforms = []
    if args.outlier_threshold is not None:
        transforms.append(create_outlier_filter(args.outlier_threshold))
    if args.min_value is not None or args.max_value is not None:
        low = args.min_value if args.min_value is not None else float("-inf")
        high = args.max_value if args.max_value is not None else float("inf")
        transforms.append(create_range_filter(low, high))
    if args.normalize is not None:
        transforms.append(create_normalizer(args.normalize))
    return transforms


def load_dataset(input_path: Path, logger: logging.Logger) -> tuple[Dataset | None, int]:
    """Загружает входной файл и возвращает (Dataset, код_выхода)."""
    if not input_path.exists():
        logger.error("Входной файл не найден: %s", input_path)
        return None, 1
    if not input_path.is_file():
        logger.error("Указанный путь не является файлом: %s", input_path)
        return None, 1

    try:
        dataset = Dataset.from_file(input_path)
    except PermissionError:
        logger.error("Нет прав на чтение файла: %s", input_path)
        return None, 1
    except (json.JSONDecodeError, ValueError) as exc:
        logger.error("Ошибка формата входных данных в %s: %s", input_path, exc)
        return None, 3

    if len(dataset) == 0:
        logger.warning("Входной файл пуст: %s", input_path)
    else:
        logger.info("Загружено %d значений из %s", len(dataset), input_path)

    return dataset, 0


def save_results(
    output_path: Path, values: list[float], logger: logging.Logger
) -> int:
    """Сохраняет обработанные данные в .json или .txt и возвращает код выхода."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if output_path.suffix.lower() == ".json":
            text = json.dumps(values, indent=2, ensure_ascii=False)
        else:
            text = "\n".join(str(v) for v in values) + ("\n" if values else "")
        output_path.write_text(text, encoding="utf-8")
    except PermissionError:
        logger.error("Нет прав на запись в файл: %s", output_path)
        return 2
    except OSError as exc:
        logger.error("Ошибка записи выходного файла %s: %s", output_path, exc)
        return 2

    logger.info("Результат (%d значений) сохранён в %s", len(values), output_path)
    return 0


def main(argv: list[str] | None = None) -> int:
    """Основная функция запуска CLI-утилиты."""
    args = parse_args(argv)
    logger = setup_logging(Path("data/app.log"), verbose=args.verbose)
    logger.info("Запуск stats-cli v%s в режиме '%s'", __version__, args.mode)

    input_path = Path(args.input)
    output_path = Path(args.output)

    dataset, load_code = load_dataset(input_path, logger)
    if load_code != 0 or dataset is None:
        return load_code

    transforms = build_transforms(args)

    if args.mode == "process":
        if not transforms:
            logger.warning("Фильтры и преобразователи не заданы — данные без изменений")
        pipeline = StatsPipeline(transforms)
        processed = pipeline.process(dataset.data)
        save_code = save_results(output_path, processed, logger)
        if save_code != 0:
            return save_code
        result_ds = Dataset(processed)
        logger.info("Статистика после обработки: %s", result_ds.compute_stats())

    elif args.mode == "analyze":
        if not transforms:
            logger.warning("Преобразователи не заданы для анализа")
        for transform in transforms:
            dataset(transform)
        logger.info("Состояние анализатора: %s", dataset)
        logger.info("История операций: %s", dataset.history())
        logger.info("Статистические показатели: %s", dataset.compute_stats())

    elif args.mode == "stats":
        for transform in transforms:
            dataset(transform)
        stats = dataset.compute_stats()
        logger.info("Сводная статистика (%d элементов): %s", len(dataset), stats)

    logger.info("Работа утилиты успешно завершена")
    return 0


if __name__ == "__main__":
    sys.exit(main())
