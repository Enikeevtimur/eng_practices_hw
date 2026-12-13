# ДЗ 4. Пайплайн обучения с DVC

В ДЗ 3 лучше всего по среднему ROC-AUC на кросс-валидации показал себя
LightGBM с ограниченной сложностью деревьев. Его настройки перенёс в
блок `model` файла `params.yaml`. В блоке `split` указаны размер тестовой
выборки и seed. Фильтрация данных осталась такой же, как в `data-v2`.

## Граф

Вывод команды `uv run --locked dvc dag`:

```text
        +----------+
        | get_data |
        +----------+
              *
              *
              *
         +---------+
         | prepare |
         +---------+
         **        **
       **            *
      *               **
+-------+               *
| train |             **
+-------+            *
         **        **
           **    **
             *  *
        +----------+
        | evaluate |
        +----------+
```

`prepare` сохраняет подготовленный CSV и делит его на две выборки.
`train` получает только обучающий CSV, а `evaluate` — тестовый CSV и уже
обученную модель. Поэтому у `evaluate` две входящие связи.

## Первый запуск

Запустил `uv run --locked dvc repro` в копии без CSV, модели и локального кеша DVC.
Из вывода команды:

```text
Running stage 'get_data':
> uv run --locked python -m src.get_data
Файл: data/raw/heart.csv (918 строк, 12 столбцов)

Running stage 'prepare':
> uv run --locked python -m src.prepare
Файл: data/processed/heart.csv (строк сохранено: 746, исключено: 172)
Разбиение: 596 строк для обучения, 150 строк для теста

Running stage 'train':
> uv run --locked python -m src.train_pipeline
Обучено деревьев: 100. Модель сохранена в artifacts/pipeline/model.pkl

Running stage 'evaluate':
> uv run --locked python -m src.evaluate
{
  "accuracy": 0.8533333333333334,
  "f1": 0.8450704225352113,
  "roc_auc": 0.9245014245014245,
  "test_rows": 150
}
```

## Повторный запуск и восстановление из кеша

Повторил `uv run --locked dvc repro` с теми же файлами и настройками:

```text
Stage 'get_data' didn't change, skipping
Stage 'prepare' didn't change, skipping
Stage 'train' didn't change, skipping
Stage 'evaluate' didn't change, skipping
Data and pipelines are up to date.
```

Затем удалил из рабочей копии `artifacts/pipeline/model.pkl` и
`artifacts/pipeline/metrics.json`, сохранив кеш, и ещё раз запустил ту же
команду. DVC восстановил оба файла:

```text
Stage 'get_data' didn't change, skipping
Stage 'prepare' didn't change, skipping
Stage 'train' is cached - skipping run, checking out outputs
Stage 'evaluate' is cached - skipping run, checking out outputs
```

SHA-256 восстановленных файлов совпали с исходными.

## Изменение параметра

В `params.yaml` поменял только `model.n_estimators` со 100 на 160 и снова
выполнил `uv run --locked dvc repro`:

```text
Stage 'get_data' didn't change, skipping
Stage 'prepare' didn't change, skipping
Running stage 'train':
> uv run --locked python -m src.train_pipeline
Обучено деревьев: 160. Модель сохранена в artifacts/pipeline/model.pkl
Running stage 'evaluate':
> uv run --locked python -m src.evaluate
```

| Деревьев | Accuracy | F1 | ROC-AUC | Строк в тесте |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 0,8533 | 0,8451 | 0,9245 | 150 |
| 160 | 0,8600 | 0,8511 | 0,9218 | 150 |

Контрольные суммы исходного CSV, подготовленного CSV, train и test при этом
совпали. Вернул 100 деревьев, как в ДЗ 3. DVC восстановил первоначальную
модель и метрики из кеша, а `dvc status` снова показал
`Data and pipelines are up to date.`
