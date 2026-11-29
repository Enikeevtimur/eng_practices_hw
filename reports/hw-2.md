# Домашнее задание № 2. Версионирование данных с DVC

## Граф DVC

Вывод `uv run dvc dag`:

```text
  +----------+
  | get_data |
  +----------+
        *
        *
        *
+--------------+
| prepare_data |
+--------------+
```

Первый `uv run dvc repro` скачал архив Kaggle без токена. `get_data` сохранил
исходный `data/raw/heart.csv` с 918 строками и 12 столбцами. `prepare_data`
записал `data/processed/heart.csv`, сначала с параметром
`preparation.drop_zero_measurements=false`. После переключения параметра на
`true` команда `dvc repro` повторно запустила только `prepare_data`.

## Локальное хранилище DVC

По умолчанию используется `local-storage` в папке `.dvc/storage`. В `.dvc/config`
путь `storage` задан относительно папки `.dvc`:

```ini
[core]
    site_cache_dir = .dvc/site-cache
    remote = local-storage
['remote "local-storage"']
    url = storage
```

После каждого прогона выполнен `uv run dvc push`: оба раза команда сообщила
`1 file pushed`. В первой версии исходный и подготовленный CSV побайтно
совпадают, поэтому DVC хранит их как один объект. Во второй версии подготовленный
CSV имеет собственный объект. Оба объекта входят в архив проекта.

## Статус DVC

После восстановления каждого тега команды показали:

```text
$ uv run dvc status
Data and pipelines are up to date.

$ uv run dvc status -c
Cache and remote 'local-storage' are in sync.
```

## Восстановление `data-v1`

Проверка выполнена в отдельной копии Git-репозитория с хранилищем `.dvc/storage`.
Перед `pull` в копии отсутствовали оба CSV и кеш `.dvc/cache`.

```text
$ git switch --detach data-v1
HEAD is now at 3e8fb97 Добавить DVC-пайплайн и версию данных data-v1

$ uv run dvc pull
A       data/processed/heart.csv
A       data/raw/heart.csv
1 file fetched and 2 files added
```

## Восстановление `data-v2`

Для второго тега использована другая чистая копия с тем же хранилищем.

```text
$ git switch --detach data-v2
HEAD is now at fddf269 Зафиксировать подготовленную версию данных data-v2

$ uv run dvc pull
A       data/processed/heart.csv
A       data/raw/heart.csv
2 files fetched and 2 files added
```

## Контроль воспроизводимости

В обеих копиях после `pull` выполнена команда
`uv run dvc repro --force --single-item prepare_data`. Повторная подготовка
воссоздала те же файлы, а статус DVC остался актуальным. Число строк проверено
через CSV-парсер без учёта заголовка. Контрольные суммы совпали с `dvc.lock`
соответствующего тега.

| Версия | Файл | Строки | MD5 |
| --- | --- | ---: | --- |
| `data-v1`, `data-v2` | `data/raw/heart.csv` | 918 | `ab21f2524241ed14b321bcaf40c8b86e` |
| `data-v1` | `data/processed/heart.csv` | 918 | `ab21f2524241ed14b321bcaf40c8b86e` |
| `data-v2` | `data/processed/heart.csv` | 746 | `e76fbc6265a63a63d38ddc5ada8238c6` |

Проверка `uv run pre-commit run --all-files` прошла по обоим хукам Ruff.
Базовое обучение из ДЗ 1 повторено на исходном CSV. Accuracy составила
`0.8695652173913043`, ROC-AUC — `0.9253945480631277`.
