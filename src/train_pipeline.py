import pickle

import pandas as pd
import yaml

from src.get_data import PROJECT_ROOT
from src.train import TARGET, make_baseline


def main() -> None:
    config = yaml.safe_load((PROJECT_ROOT / "params.yaml").read_text(encoding="utf-8"))
    data = pd.read_csv(PROJECT_ROOT / "data" / "split" / "train.csv")
    model = make_baseline()
    model.named_steps["lgbmclassifier"].set_params(**config["model"])
    model.fit(data.drop(columns=TARGET), data[TARGET])

    output = PROJECT_ROOT / "artifacts" / "pipeline" / "model.pkl"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as stream:
        pickle.dump(model, stream, protocol=pickle.HIGHEST_PROTOCOL)

    trees = model.named_steps["lgbmclassifier"].n_estimators_
    print(f"Обучено деревьев: {trees}. Модель сохранена в artifacts/pipeline/model.pkl")


if __name__ == "__main__":
    main()
