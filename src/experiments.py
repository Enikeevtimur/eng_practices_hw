import hashlib
import os
import subprocess
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from mlflow.models import infer_signature
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.get_data import PROJECT_ROOT
from src.train import RANDOM_STATE, TARGET, make_baseline

DATA_VERSION = "data-v2"
PROCESSED_PATH = "data/processed/heart.csv"
EXPERIMENT_NAME = "heart-disease-hw3"
TRACKING_URI = "http://127.0.0.1:5000"
TEST_SIZE = 0.2
CV_FOLDS = 5
SCORING = ("roc_auc", "f1", "accuracy")


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=PROJECT_ROOT, text=True).strip()


def load_dataset() -> tuple[pd.DataFrame, dict[str, str]]:
    path = PROJECT_ROOT / PROCESSED_PATH
    if not path.is_file():
        raise SystemExit(f"Нет {PROCESSED_PATH}. Выполните uv run --locked dvc pull.")

    lock = yaml.safe_load(git("show", f"{DATA_VERSION}:dvc.lock"))
    expected = lock["stages"]["prepare_data"]["outs"][0]["md5"]
    actual = hashlib.md5(path.read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit(f"{PROCESSED_PATH} не совпадает с {DATA_VERSION}. Выполните dvc pull.")

    tags = {
        "mlflow.source.name": Path(__file__).resolve().relative_to(PROJECT_ROOT).as_posix(),
        "data_version": DATA_VERSION,
        "data_md5": actual,
        "data_git_commit": git("rev-parse", f"{DATA_VERSION}^{{commit}}"),
        "git_commit": git("rev-parse", "HEAD"),
        "git_dirty": str(bool(git("status", "--porcelain", "--untracked-files=no"))).lower(),
    }
    return pd.read_csv(path), tags


def main() -> None:
    data, tags = load_dataset()
    x_train, x_test, y_train, y_test = train_test_split(
        data.drop(columns=TARGET),
        data[TARGET],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=data[TARGET],
    )
    splitter = StratifiedKFold(CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    cv = list(splitter.split(x_train, y_train))

    baseline = make_baseline()
    regularized = make_baseline().set_params(
        lgbmclassifier__num_leaves=7, lgbmclassifier__min_child_samples=30
    )
    logistic = make_pipeline(
        make_baseline()[0].set_params(remainder=StandardScaler()),
        LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
    )
    variants = (
        ("baseline", baseline, "one_hot"),
        ("lightgbm_regularized", regularized, "one_hot"),
        ("logistic_regression", logistic, "one_hot + standard_scaler"),
    )

    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", TRACKING_URI))
    mlflow.set_experiment(EXPERIMENT_NAME)
    scores = {}
    for name, model, preprocessing in variants:
        classifier = model[-1]
        with mlflow.start_run(run_name=name, tags=tags) as run:
            mlflow.log_params(
                {
                    "classifier": type(classifier).__name__,
                    "preprocessing": preprocessing,
                    "split_seed": RANDOM_STATE,
                    "test_size": TEST_SIZE,
                    "cv_folds": CV_FOLDS,
                    "train_rows": len(y_train),
                    "test_rows": len(y_test),
                    **classifier.get_params(),
                }
            )
            cv_scores = cross_validate(
                model, x_train, y_train, scoring=SCORING, cv=cv, error_score="raise"
            )
            metrics = {}
            for metric in SCORING:
                fold_scores = cv_scores[f"test_{metric}"]
                metrics[f"cv_{metric}_mean"] = float(fold_scores.mean())
                metrics[f"cv_{metric}_std"] = float(fold_scores.std())

            model.fit(x_train, y_train)
            predicted = model.predict(x_test)
            metrics.update(
                test_accuracy=accuracy_score(y_test, predicted),
                test_f1=f1_score(y_test, predicted),
                test_roc_auc=roc_auc_score(y_test, model.predict_proba(x_test)[:, 1]),
            )
            mlflow.log_metrics(metrics)
            with TemporaryDirectory() as temporary:
                model_path = Path(temporary) / "model"
                signature = infer_signature(x_train, model.predict(x_train))
                packages = ["cloudpickle", "numpy", "pandas", "scikit-learn"]
                if name != "logistic_regression":
                    packages.append("lightgbm")
                mlflow.sklearn.save_model(
                    model,
                    model_path,
                    signature=signature,
                    pip_requirements=[f"{package}=={version(package)}" for package in packages],
                    serialization_format="cloudpickle",
                )
                mlflow.log_artifacts(str(model_path), artifact_path="model")
            scores[name] = metrics["cv_roc_auc_mean"]
            print(f"{name}: CV ROC-AUC {scores[name]:.6f}, run {run.info.run_id}")

    print(f"Выбран по среднему CV ROC-AUC: {max(scores, key=scores.__getitem__)}")


if __name__ == "__main__":
    main()
