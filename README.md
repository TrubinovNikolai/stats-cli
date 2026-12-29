# stats-cli — Калькулятор статистических показателей

Консольная утилита для предварительной очистки, нормализации и статистического анализа одномерных числовых рядов (вариант № 3 итогового проекта).

## Предметная область и формат данных
Утилита принимает на вход числовые ряды (`list[float]`) в формате `.txt` (по одному числу на строку) или `.json` (JSON-массив чисел). Данные форматы выбраны как наиболее компактные и наглядные для хранения плоских одномерных выборок без вложенных полей.

## Структура проекта
```text
stats-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   ├── values.txt
│   └── values.json
├── src/
│   └── statscli/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── dataset.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh
```

## Примеры запуска
```bash
# Справка по всем аргументам
python main.py --help

# Фильтрация по диапазону и сохранение в файл (режим process)
python main.py -i data/values.txt -o data/output.txt --mode process --min-value 10 --max-value 20

# Анализ с фильтрацией выбросов и нормализацией (режим analyze)
python main.py -i data/values.json --mode analyze --outlier-threshold 50 --normalize minmax -v

# Расчёт сводной статистики (режим stats)
python main.py -i data/values.txt --mode stats
```

## Пример входного файла (`data/values.txt`)
```text
12.5
15.3
14.8
100.0
13.9
14.2
15.1
13.5
```

## Таблица аргументов CLI

| Аргумент | Короткий | Тип | Обязательный | Описание |
|---|:---:|:---:|:---:|---|
| `--input` | `-i` | `str` | Да | Путь к входному файлу (`.txt` или `.json`) |
| `--output` | `-o` | `str` | Нет | Путь к выходному файлу (по умолчанию `data/output.txt`) |
| `--mode` | `-m` | `str` | Нет | Режим работы: `process`, `analyze`, `stats` |
| `--verbose` | `-v` | флаг | Нет | Включить уровень логирования `DEBUG` в консоли |
| `--outlier-threshold` | — | `float` | Нет | Порог отсечения выбросов (`|x| <= threshold`) |
| `--min-value` | — | `float` | Нет | Нижняя граница фильтра диапазона |
| `--max-value` | — | `float` | Нет | Верхняя граница фильтра диапазона |
| `--normalize` | — | `str` | Нет | Нормализация: `minmax` или `zscore` |

## Тестирование и профилирование
```bash
# Установка зависимостей для тестирования
python -m pip install -r requirements.txt

# Запуск юнит-тестов и расчёт покрытия кода
python -m coverage run -m pytest tests/ -v
python -m coverage report

# Профилирование через cProfile
python -m cProfile -s cumulative main.py -i data/values.txt --mode process --outlier-threshold 50
```

## Автор
- **Автор:** Трубинов Николай
- **Группа:** ИТ-2-2026
- **Репозиторий:** https://github.com/TrubinovNikolai/stats-cli
