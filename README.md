# Бинарная классификация Heart Disease

Учебный проект с базовой моделью LightGBM. Целевая переменная
`HeartDisease` принимает значения 0 и 1 и обозначает отсутствие или
наличие заболевания сердца.

## Источник данных

[Heart Failure Prediction Dataset, fedesoriano, Kaggle](https://www.kaggle.com/datasets/fedesoriano/heart-failure-prediction).
Скрипт загружает `heart.csv` из версии 1. В таблице 918 строк, 11 признаков и одна
целевая переменная. На Kaggle указано **Database: Open Database, Contents: © Original Authors**.
Лицензия базы данных — [Open Database License 1.0 (ODbL)](https://opendatacommons.org/licenses/odbl/1.0/).

## Установка

Понадобятся Git и [uv](https://docs.astral.sh/uv/getting-started/installation/).
Распакуйте ZIP целиком и запускайте команды из папки `heart-disease-pipeline`.
В архив входят Git-история с тегами и локальное хранилище DVC `.dvc/storage`.

На macOS установите системную зависимость LightGBM командой `brew install libomp`.
На Linux, где нет `libgomp.so.1`, установите пакет `libgomp1` или его аналог.

```bash
uv sync --locked
```

При необходимости uv скачает Python 3.12. Зависимости устанавливаются из `uv.lock`.

## Пайплайн ДЗ 4

```bash
uv run --locked dvc repro
uv run --locked dvc dag
```

- `get_data` скачивает архив Kaggle и сохраняет `data/raw/heart.csv`.
- `prepare` применяет фильтрацию из `params.json`, сохраняет подготовленный CSV
  и делит его на `data/split/train.csv` и `data/split/test.csv`.
- `train` обучает LightGBM на `train.csv` и сохраняет `artifacts/pipeline/model.pkl`.
- `evaluate` оценивает модель на `test.csv` и записывает accuracy, F1 и ROC-AUC
  в `artifacts/pipeline/metrics.json`.

Модель и параметры разбиения заданы в `params.yaml`. Для проверки выборочного
пересчёта измените `model.n_estimators` со 100 до 160 и повторите `dvc repro`.
При первом прогоне с этим значением пересчитаются `train` и `evaluate`.
Чтобы восстановить уже сохранённые результаты без запроса к Kaggle, используйте
`uv run --locked dvc pull`. Если Kaggle запросит авторизацию при загрузке,
передайте токен через `KAGGLE_API_TOKEN`.

## Восстановление версий данных

После установки зависимостей обе версии можно восстановить из локального
хранилища без обращения к Kaggle. Переключайте теги из чистой рабочей копии Git.

```bash
git switch --detach data-v1
uv run dvc pull
uv run dvc status

git switch --detach data-v2
uv run dvc pull
uv run dvc status

git switch main
uv run dvc pull
```

В `data-v1` подготовленный набор содержит 918 строк, в `data-v2` — 746.
Чтобы сохранить новые DVC-объекты в хранилище, выполните `uv run dvc push`.
При передаче проекта через Git передайте также содержимое `.dvc/storage`
или настройте общее DVC-хранилище. [Описание данных](data/README.md).

## Проверка кода

```bash
git add .
uv run pre-commit run --all-files
uv run pre-commit install
```

Первые две команды запускают Ruff для файлов проекта. Последняя устанавливает
проверки перед будущими коммитами.

## Обучение

```bash
uv run python -m src.train
```

Базовая модель из ДЗ 1 читает `data/raw/heart.csv`. Данные делятся на обучающую
и тестовую выборки в пропорции 80/20 со
стратификацией по целевой переменной и `random_state=42`. One-hot-кодировщик и
LightGBM обучаются на обучающей выборке. Accuracy считается по предсказанным
классам, ROC-AUC — по вероятностям класса 1 на отложенной выборке.

- `artifacts/model.pkl` — обученный пайплайн с кодировщиком и классификатором.
- `artifacts/metrics.json` — метрики и размеры выборок.

## Эксперименты в MLflow

В ветке `main` восстановите подготовленный датасет `data-v2` и запустите сервер
из корня проекта:

```bash
uv sync --locked
uv run --locked dvc pull
uv run --locked mlflow server --host 127.0.0.1 --port 5000 --workers 1 \
  --backend-store-uri sqlite:///mlflow.db \
  --artifacts-destination ./mlartifacts --default-artifact-root mlflow-artifacts:/
```

В другом терминале из той же папки выполните:

```bash
uv run --locked python -m src.experiments
```

Откройте [MLflow](http://127.0.0.1:5000), выберите `heart-disease-hw3` и перейдите
в **Model training → Runs**.
В полном архиве ДЗ 3 уже есть `mlflow.db` и `mlartifacts/` с результатами. Чтобы их
посмотреть, достаточно запустить сервер. Каждый запуск скрипта добавляет три
новых run. Если порт 5000 занят, укажите другой порт при запуске сервера и передайте
соответствующий URL через `MLFLOW_TRACKING_URI` при запуске экспериментов.

[Отчёт о ДЗ 1](reports/hw-1.md) · [Отчёт о ДЗ 2](reports/hw-2.md) ·
[Отчёт о ДЗ 3](reports/hw-3.md) · [Отчёт о ДЗ 4](reports/hw-4.md)
