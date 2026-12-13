# Данные Heart Failure Prediction

`data/raw/heart.csv` содержит 918 наблюдений и 12 столбцов из версии 1
набора [Heart Failure Prediction Dataset](https://www.kaggle.com/datasets/fedesoriano/heart-failure-prediction),
опубликованного fedesoriano на Kaggle. На странице набора указано
**Database: Open Database, Contents: © Original Authors**. Лицензия базы данных —
[Open Database License 1.0 (ODbL)](https://opendatacommons.org/licenses/odbl/1.0/).

## Признаки

| Столбец | Описание |
| --- | --- |
| `Age` | Возраст в годах |
| `Sex` | Пол, `F` или `M` |
| `ChestPainType` | Тип боли в груди, `TA`, `ATA`, `NAP` или `ASY` |
| `RestingBP` | Артериальное давление в покое, мм рт. ст. |
| `Cholesterol` | Сывороточный холестерин, мг/дл |
| `FastingBS` | Сахар крови натощак выше 120 мг/дл (`1` — да, `0` — нет) |
| `RestingECG` | Результат ЭКГ в покое, `Normal`, `ST` или `LVH` |
| `MaxHR` | Максимальная достигнутая частота сердечных сокращений, уд./мин |
| `ExerciseAngina` | Стенокардия при нагрузке, `Y` или `N` |
| `Oldpeak` | Депрессия сегмента ST при нагрузке относительно покоя |
| `ST_Slope` | Наклон сегмента ST на пике нагрузки, `Up`, `Flat` или `Down` |

Целевая переменная `HeartDisease` обозначает наличие заболевания сердца (`1`)
или его отсутствие (`0`).

## Версии

| Git-тег | Подготовка `data/processed/heart.csv` | Строки |
| --- | --- | ---: |
| `data-v1` | Запись всех наблюдений в CSV с кодировкой UTF-8 и переводами строк LF | 918 |
| `data-v2` | Та же запись CSV с исключением строк, где `RestingBP` или `Cholesterol` равны `0` | 746 |

Исключение нулей — выбранное для задания правило обработки измерений.
Подготовка сохраняет порядок строк, схему и значения остальных наблюдений.

В пайплайне ДЗ 4 подготовленный CSV дополнительно делится на `data/split/train.csv`
и `data/split/test.csv`. При текущих настройках из `params.yaml` в этих выборках
596 и 150 строк. Разбиение стратифицировано по `HeartDisease`.
