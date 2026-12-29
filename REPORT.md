# Итоговый проект: `stats-cli` — Калькулятор статистических показателей

> Разработка профессиональной консольной утилиты
> Курс «Программирование на Python»

---

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `stats-cli` — Калькулятор статистических показателей |
| Предметная область | Калькулятор статистических показателей (Вариант № 3) |
| Автор | Трубинов Николай |
| Группа | ИТ-2-2026 |
| Репозиторий | https://github.com/TrubinovNikolai/stats-cli |
| Дата сдачи | 30.12.2026 |
| Версия | 1.0.0 |

---

## 2. Описание предметной области

### 2.1. Что делает проект

Консольная утилита `stats-cli` предназначена для предварительной очистки, нормализации и статистического анализа одномерных числовых рядов. Программа позволяет отфильтровывать выбросы, ограничивать значения заданным диапазоном, выполнять нормализацию (`minmax` и `zscore`), а также рассчитывать основные описательные статистики (среднее, медиану, дисперсию, стандартное отклонение, минимум, максимум и размах).

### 2.2. Какие данные обрабатываются

| Поле / Элемент | Тип | Описание |
|---|---|---|
| Элементы ряда | `float` | Одномерный числовой ряд (`list[float]`) |
| `count` | `int` | Количество элементов в выборке после фильтрации |
| `mean` / `median` | `float` | Среднее арифметическое и медиана выборки |
| `variance` / `std_dev` | `float` | Дисперсия и стандартное отклонение |
| `min` / `max` / `range` | `float` | Минимум, максимум и размах выборки |

**Формат входного файла:** `.txt` (по одному числу на строку) и `.json` (JSON-массив чисел).

**Обоснование выбора формата:** Входные данные представляют собой плоский одномерный список числовых значений без вложенных полей, поэтому текстовый построчный формат `.txt` и компактный массив `.json` являются наиболее удобными и наглядными.

### 2.3. Пример входных данных (`data/values.txt`)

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

---

## 3. Архитектура проекта

### 3.1. Структура каталогов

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
│   ├── values.json
│   ├── output.txt          # игнорируется Git
│   └── app.log             # игнорируется Git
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

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | Фабрики-замыкания для фильтрации и нормализации чисел | ЛР 8 |
| `decorators/` | Декораторы логирования, подсчёта вызовов, повторов и замера времени | ЛР 8 |
| `analyzers/` | Класс `Dataset` с магическими методами, `@classmethod` и расчётом статистик | ЛР 7, 9 |
| `pipeline/` | Класс-конвейер `StatsPipeline` для последовательной обработки данных | ЛР 8 |
| `logger.py` | Настройка логирования одновременно в консоль и в `data/app.log` | ЛР 11 |
| `main.py` | CLI-интерфейс на `argparse`, работа с `pathlib`, обработка ошибок и коды выхода | ЛР 10 |
| `tests/` | Набор юнит-тестов на `pytest` и измерение покрытия `coverage` | ЛР 12 |

### 3.3. Реализованные компоненты

**Фабрики-замыкания:**
- `create_outlier_filter(threshold)` — фильтрует выбросы, оставляя элементы с модулем `<= threshold`.
- `create_range_filter(min_v, max_v)` — оставляет значения в заданном интервале `[min_v, max_v]`.
- `create_normalizer(method)` — выполняет нормализацию ряда методом `minmax` или `zscore`.
- `create_pipeline(transforms)` — объединяет список преобразователей в единую функцию.

**Декораторы:**
- `@log_calls` — логирует имя вызываемой функции, аргументы и результат через `logging`.
- `@count_calls` — подсчитывает количество вызовов функции в атрибуте `call_count`.
- `@retry(times=3)` — повторяет вызов функции при возникновении исключения.
- `@measure_time` — собственный декоратор для замера времени выполнения функции в миллисекундах.

**Класс-методы:**
- `Dataset.from_file(path)` — загружает числовой ряд из `.txt` или `.json` файла.
- `Dataset.from_string(text)` — создаёт экземпляр `Dataset` из многострочного текста.

**Магические методы:**
- `__len__`, `__str__`, `__call__`, `__getitem__` в классе `Dataset`; `__len__`, `__iter__` в `StatsPipeline`.

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `str` | Путь к входному файлу (`.txt` или `.json`) |
| `--output` | `-o` | `str` | Путь к выходному файлу (по умолчанию `data/output.txt`) |
| `--mode` | `-m` | `str` | Режим работы (`process` / `analyze` / `stats`) |
| `--verbose` | `-v` | флаг | Подробный вывод отладочных сообщений (`DEBUG`) |
| `--outlier-threshold` | — | `float` | Порог фильтрации выбросов (`|x| <= threshold`) |
| `--min-value` | — | `float` | Нижняя граница диапазона фильтрации |
| `--max-value` | — | `float` | Верхняя граница диапазона фильтрации |
| `--normalize` | — | `str` | Метод нормализации (`minmax` или `zscore`) |

---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 17 |
| Пройдено | 17 |
| Провалено | 0 |
| Покрытие кода | 91% |

### 4.2. Вывод запуска тестов

```text
collected 17 items

tests/test_analyzers.py::test_dataset_magic_methods_and_history PASSED                                           [  5%]
tests/test_analyzers.py::test_dataset_classmethods PASSED                                                        [ 11%]
tests/test_analyzers.py::test_dataset_stats_calculation PASSED                                                   [ 17%]
tests/test_analyzers.py::test_edge_cases_empty_and_invalid_json PASSED                                           [ 23%]
tests/test_decorators.py::test_count_calls_tracks_independently PASSED                                           [ 29%]
tests/test_decorators.py::test_retry_succeeds_after_failure PASSED                                               [ 35%]
tests/test_decorators.py::test_retry_raises_after_all_attempts PASSED                                            [ 41%]
tests/test_decorators.py::test_decorators_preserve_metadata PASSED                                               [ 47%]
tests/test_factories.py::test_outlier_filter_removes_outliers PASSED                                             [ 52%]
tests/test_factories.py::test_range_filter_parametrized[10.0-15.0-expected0] PASSED                              [ 58%]
tests/test_factories.py::test_range_filter_parametrized[12.0-14.0-expected1] PASSED                              [ 64%]
tests/test_factories.py::test_range_filter_parametrized[200.0-300.0-expected2] PASSED                            [ 70%]
tests/test_factories.py::test_factories_are_independent PASSED                                                   [ 76%]
tests/test_factories.py::test_normalizer_minmax_and_zscore PASSED                                                [ 82%]
tests/test_factories.py::test_create_pipeline_order PASSED                                                       [ 88%]
tests/test_pipeline.py::test_pipeline_process_len_iter PASSED                                                    [ 94%]
tests/test_pipeline.py::test_cli_exit_codes_and_modes PASSED                                                     [100%]

============================== 17 passed in 0.32s ==============================
```

### 4.3. Отчёт о покрытии кода

```text
Name                                     Stmts   Miss  Cover
------------------------------------------------------------
main.py                                    103     33    68%
src\statscli\__init__.py                     7      0   100%
src\statscli\analyzers\__init__.py           2      0   100%
src\statscli\analyzers\dataset.py           59      3    95%
src\statscli\decorators\__init__.py          2      0   100%
src\statscli\decorators\tools.py            46      1    98%
src\statscli\factories\__init__.py           2      0   100%
src\statscli\factories\transformers.py      42      4    90%
src\statscli\logger.py                      19      0   100%
src\statscli\pipeline\__init__.py            2      0   100%
src\statscli\pipeline\processor.py          19      0   100%
tests\__init__.py                            0      0   100%
tests\test_analyzers.py                     38      0   100%
tests\test_decorators.py                    42      0   100%
tests\test_factories.py                     31      0   100%
tests\test_pipeline.py                      26      0   100%
------------------------------------------------------------
TOTAL                                      440     41    91%
```

### 4.4. Что покрывают тесты

| Модуль | Количество тестов | Что проверяется |
|---|:---:|---|
| Фабрики (`test_factories.py`) | 6 | Фильтрация выбросов, параметризованный диапазон, независимость замыканий, нормализация, конвейер |
| Декораторы (`test_decorators.py`) | 4 | Независимый подсчёт вызовов, повторные попытки и проброс исключений, сохранение метаданных `functools.wraps` |
| Анализатор (`test_analyzers.py`) | 4 | Магические методы (`__len__`, `__str__`, `__call__`, `__getitem__`), `@classmethod`, расчёт статистик, граничные случаи |
| Конвейер и CLI (`test_pipeline.py`) | 3 | Последовательное выполнение `StatsPipeline`, `__len__`, `__iter__`, коды выхода CLI (0, 1, 3) |
---

## 5. Результаты профилирования

### 5.1. Профилирование через `cProfile`

Команда запуска:
```text
python -m cProfile -s cumulative main.py -i data/values.txt -o data/output.txt --mode process --outlier-threshold 50 -v
```

Топ-5 функций по общему времени выполнения (`cumtime`):

| Функция | Вызовов (`ncalls`) | Общее время (`cumtime`, сек) |
|---|:---:|:---:|
| `{built-in method builtins.exec}` | 44/1 | 0.074 |
| `main.py:1(<module>)` | 1 | 0.074 |
| `<frozen importlib._bootstrap>:1302(_find_and_load)` | 62/5 | 0.067 |
| `<frozen importlib._bootstrap>:1205(_find_and_load_unlocked)` | 62/5 | 0.067 |
| `main.py:145(main)` | 1 | 0.023 |

### 5.2. Профилирование через `timeit` (список из 100 элементов)

| Функция | 1000 вызовов (сек) | Один вызов (мс) |
|---|:---:|:---:|
| `create_outlier_filter(50)` | 0.0069 | 0.0069 |
| `create_normalizer('minmax')` | 0.0452 | 0.0452 |

### 5.3. Сравнение режимов работы (50 запусков)

| Режим | Время выполнения (сек) |
|---|:---:|
| `process` | 0.0929 |
| `analyze` | 0.0485 |
| `stats` | 0.0590 |

### 5.4. Узкое место и рекомендация по оптимизации

**Найденное узкое место:** При однократном запуске утилиты основное время (`0.067 сек` из `0.074 сек`) уходит на импорт модулей стандартной библиотеки (`importlib`), а среди пользовательских функций самой затратной является `create_normalizer('minmax')` (`0.0452 сек` на 1000 вызовов против `0.0069 сек` у фильтра выбросов) и режим `process` (`0.0929 сек` за 50 запусков), который тратит дополнительное время на запись выходного файла на диск.

**Рекомендация:** Для ускорения нормализации больших числовых выборок рекомендуется находить минимальное и максимальное значения за один проход вместо двух отдельных вызовов `min()` и `max()`, а при последовательном применении нескольких фильтров объединять условия в единый проход без создания промежуточных списков.

---

## 6. Выводы

### 6.1. Что удалось

- Реализована модульная консольная утилита `stats-cli` с четырьмя фабриками-замыканиями, четырьмя декораторами (с сохранением метаданных через `functools.wraps`), классом-анализатором `Dataset` (`@classmethod` и магические методы) и классом-конвейером `StatsPipeline`.
- Настроен CLI-интерфейс через `argparse` с поддержкой форматов `.txt` и `.json`, обработкой ошибок файловой системы и кодами возврата `0/1/2/3`.
- Реализовано многоуровневое логирование (`DEBUG`, `INFO`, `WARNING`, `ERROR`) одновременно в консоль и файл `data/app.log`.
- Написано 17 юнит-тестов на `pytest` с итоговым покрытием кода **91%**, проведено профилирование через `cProfile` и `timeit`.

### 6.2. Что не удалось / возникшие трудности

- При настройке логирования потребовалось добавить очистку существующих обработчиков (`logger.handlers.clear()`), чтобы при многократных вызовах функции `main()` в тестах и замерах `timeit` записи не дублировались в журнале.

### 6.3. Что можно улучшить в будущем

- Добавить поддержку входных и выходных файлов формата `.csv`.
- Расширить статистический анализ расчётом квантилей (25-й и 75-й перцентили) и межквартильного размаха (IQR) для автоматического поиска выбросов.

---

## Приложение А. Примеры запуска

```bash
python main.py --help
python main.py -i data/values.txt -o data/output.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.json --mode analyze --outlier-threshold 50 --normalize minmax -v
python main.py -i data/values.txt --mode stats
```

## Приложение Б. Пример содержимого `data/app.log`

```text
[2026-12-29 18:16:39] [INFO] Запуск stats-cli v1.0.0 в режиме 'process'
[2026-12-29 18:16:39] [INFO] Загружено 8 значений из data\values.txt
[2026-12-29 18:16:39] [DEBUG] [outlier_filter(<=50.0)] осталось элементов: 7
[2026-12-29 18:16:39] [DEBUG] Функция process выполнена за 0.311 мс
[2026-12-29 18:16:39] [INFO] Результат (7 значений) сохранён в data\output.txt
[2026-12-29 18:16:39] [INFO] Статистика после обработки: {'count': 7, 'mean': 14.1857, 'median': 14.2, 'variance': 0.8355, 'std_dev': 0.9141, 'min': 12.5, 'max': 15.3, 'range': 2.8}
[2026-12-29 18:16:39] [INFO] Работа утилиты успешно завершена
```

---

*Отчёт подготовлен в рамках итогового проекта курса «Программирование на Python».*
