import json
import pickle

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

from src.get_data import PROJECT_ROOT
from src.train import TARGET


def main() -> None:
    artifacts = PROJECT_ROOT / "artifacts" / "pipeline"
    with (artifacts / "model.pkl").open("rb") as stream:
        model = pickle.load(stream)

    test = pd.read_csv(PROJECT_ROOT / "data" / "split" / "test.csv")
    features = test.drop(columns=TARGET)
    target = test[TARGET]
    classes = model.predict(features)
    probabilities = model.predict_proba(features)[:, 1]
    metrics = {
        "accuracy": accuracy_score(target, classes),
        "f1": f1_score(target, classes),
        "roc_auc": roc_auc_score(target, probabilities),
        "test_rows": len(test),
    }
    result = json.dumps(metrics, indent=2)
    (artifacts / "metrics.json").write_text(f"{result}\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
