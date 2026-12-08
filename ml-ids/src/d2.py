"""Experiment D2: does our recipe work on a second dataset, CIC-IDS2017? (used by notebook 09)

We don't re-tune anything on CIC-IDS2017. We apply the exact recipe chosen on UNSW-NB15:
  * baseline: Random Forest + balanced weights, all features   (notebook 04's setup)
  * our recipe: top-30 features -> XGBoost + square-root weights + the tuned settings (notebooks 05-07)
If the recipe only worked because we tuned it to UNSW-NB15, it would fall apart here.

Cached in results/. Run directly to (re)compute:  python -m src.d2
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd

from src import cicids
from src.evaluate import best_possible_predictions, evaluate
from src.models import build_model
from src.tuning import best_params, build_tuned_model

ROOT = Path(__file__).resolve().parents[1]
SCORES_FILE = ROOT / "results" / "d2_cicids_scores.csv"
PREDICTIONS_FILE = ROOT / "results" / "d2_cicids_test_predictions.parquet"


def run(force: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    if SCORES_FILE.exists() and PREDICTIONS_FILE.exists() and not force:
        return pd.read_csv(SCORES_FILE), pd.read_parquet(PREDICTIONS_FILE)
    train, test = cicids.load()
    X, y = train.drop(columns=[cicids.TARGET]), train[cicids.TARGET]
    X_test, y_test = test.drop(columns=[cicids.TARGET]), test[cicids.TARGET]

    models = {
        "Random Forest / balanced (baseline)": build_model("forest", "balanced"),
        "our recipe (top30 + tuned XGBoost / sqrt)": build_tuned_model(best_params(), y),
    }
    rows, preds = [], {"true": y_test.to_numpy()}
    for name, model in models.items():
        start = time.time()
        pred = model.fit(X, y).predict(X_test)
        preds[name] = pred
        rows.append({"model": name, **evaluate(y_test, pred), "seconds": round(time.time() - start)})
        print(rows[-1], flush=True)
    preds["ceiling"] = best_possible_predictions(X_test, y_test).to_numpy()
    rows.append({"model": "ceiling (perfect model)", **evaluate(y_test, preds["ceiling"]), "seconds": 0})

    scores, preds = pd.DataFrame(rows), pd.DataFrame(preds)
    scores.to_csv(SCORES_FILE, index=False)
    preds.to_parquet(PREDICTIONS_FILE, index=False)
    return scores, preds


if __name__ == "__main__":
    print(run(force=True)[0].to_string(index=False))
