import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

from src.get_data import PROJECT_ROOT
from src.prepare_data import OUTPUT_PATH
from src.prepare_data import main as prepare_data
from src.train import TARGET


def main() -> None:
    config = yaml.safe_load((PROJECT_ROOT / "params.yaml").read_text(encoding="utf-8"))
    prepare_data()
    data = pd.read_csv(OUTPUT_PATH)
    train, test = train_test_split(data, stratify=data[TARGET], **config["split"])

    output = PROJECT_ROOT / "data" / "split"
    output.mkdir(parents=True, exist_ok=True)
    train.to_csv(output / "train.csv", index=False, lineterminator="\n")
    test.to_csv(output / "test.csv", index=False, lineterminator="\n")
    print(f"Разбиение: {len(train)} строк для обучения, {len(test)} строк для теста")


if __name__ == "__main__":
    main()
