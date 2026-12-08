"""Experiment D10: which way of handling rare classes works best? (used by notebook 05)

For each model x weighting:
  1. score it with 3-fold cross-validation on the TRAINING data (this is what picks the winner)
  2. train it on all training data and predict the test set once (this is what we report)

Results are cached in results/ so the notebook doesn't retrain every time it is opened.
Run directly to (re)compute:  python -m src.d10
"""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluate import cv_macro_f1, evaluate
from src.models import WEIGHTINGS, build_model, split_xy

RESULTS = Path(__file__).resolve().parents[1] / "results"
PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"
SCORES_FILE = RESULTS / "d10_imbalance_experiment.csv"
PREDICTIONS_FILE = RESULTS / "d10_test_predictions.parquet"
MODELS = ("forest", "xgboost")


def setting_name(model: str, weighting: str) -> str:
    return f"{model} / {weighting}"


def run(force: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (scores table, test predictions per setting), computing them only if needed."""
    if SCORES_FILE.exists() and PREDICTIONS_FILE.exists() and not force:
        return pd.read_csv(SCORES_FILE), pd.read_parquet(PREDICTIONS_FILE)

    train = pd.read_parquet(PROCESSED / "train_clean.parquet")
    test = pd.read_parquet(PROCESSED / "test_clean.parquet")
    X, y = split_xy(train, "attack_cat")
    X_test, y_test = split_xy(test, "attack_cat")

    rows, predictions = [], {"true": y_test.to_numpy()}
    for model in MODELS:
        for weighting in WEIGHTINGS:
            name = setting_name(model, weighting)
            start = time.time()
            cv = cv_macro_f1(build_model(model, weighting, y=y), X, y)
            pred = build_model(model, weighting, y=y).fit(X, y).predict(X_test)
            predictions[name] = pred
            rows.append({"model": model, "weighting": weighting,
                         "cv_macro_f1": round(float(np.mean(cv)), 4),
                         "cv_spread": round(float(np.max(cv) - np.min(cv)), 4),
                         **{f"test_{k}": v for k, v in evaluate(y_test, pred).items()},
                         "seconds": round(time.time() - start)})
            print(f"{name:22s} cv={rows[-1]['cv_macro_f1']:.3f} "
                  f"test={rows[-1]['test_macro_f1']:.3f} ({rows[-1]['seconds']}s)", flush=True)

    scores, preds = pd.DataFrame(rows), pd.DataFrame(predictions)
    RESULTS.mkdir(exist_ok=True)
    scores.to_csv(SCORES_FILE, index=False)
    preds.to_parquet(PREDICTIONS_FILE, index=False)
    return scores, preds


if __name__ == "__main__":
    print(run(force=True)[0].to_string(index=False))
