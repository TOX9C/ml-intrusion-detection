"""Experiment: tune XGBoost's own settings (used by notebook 07).

The pipeline is fixed from earlier decisions: top-30 features (D8) -> XGBoost with square-root
class weights (D10). Here we search XGBoost's knobs (its "hyper-parameters"). The default
settings are candidate #0, so we can see whether tuning helped at all. Same fair method as
D8 and D10: cross-validation on the training data picks, the test set only reports.

Cached in results/. Run directly to (re)compute:  python -m src.tuning
"""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import ParameterSampler

from src.evaluate import cv_macro_f1, duplicate_groups, evaluate
from src.features import build_selected_model
from src.models import SEED, split_xy

ROOT = Path(__file__).resolve().parents[1]
SCORES_FILE = ROOT / "results" / "tuning_xgboost.csv"
FEATURE_SET = "top30"
N_RANDOM = 15

DEFAULTS = {"n_estimators": 300, "max_depth": 8, "learning_rate": 0.1,
            "min_child_weight": 1.0, "subsample": 1.0, "colsample_bytree": 1.0}
SEARCH_SPACE = {
    "n_estimators": [150, 300, 600],        # how many trees
    "max_depth": [4, 6, 8, 10, 12],         # how many questions each tree may ask in a row
    "learning_rate": [0.03, 0.05, 0.1, 0.2],  # how big a correction each new tree makes
    "min_child_weight": [1, 3, 10],         # minimum evidence before a tree may split
    "subsample": [0.7, 0.85, 1.0],          # share of rows each tree sees
    "colsample_bytree": [0.6, 0.8, 1.0],    # share of features each tree sees
}


def candidates() -> list[dict]:
    sampled = list(ParameterSampler(SEARCH_SPACE, n_iter=N_RANDOM, random_state=SEED))
    return [DEFAULTS, *[{k: v.item() if hasattr(v, "item") else v for k, v in c.items()}
                        for c in sampled]]


def build_tuned_model(params: dict, y):
    pipe = build_selected_model(FEATURE_SET, y=y)
    return pipe.set_params(**{f"clf__{k}": v for k, v in params.items()})


def fair_groups(X: pd.DataFrame, y) -> pd.Series:
    """Same folds as D8: rows identical in the 10 most important columns stay together."""
    from src.d8 import _kept_features
    top10 = _kept_features(build_selected_model("top10", y=y).fit(X, y), list(X.columns))
    return duplicate_groups(X[top10])


def run(force: bool = False) -> pd.DataFrame:
    if SCORES_FILE.exists() and not force:
        return pd.read_csv(SCORES_FILE)
    train = pd.read_parquet(ROOT / "data/processed/train_clean.parquet")
    test = pd.read_parquet(ROOT / "data/processed/test_clean.parquet")
    X, y = split_xy(train, "attack_cat")
    X_test, y_test = split_xy(test, "attack_cat")
    groups = fair_groups(X, y)

    rows = []
    for i, params in enumerate(candidates()):
        start = time.time()
        cv = cv_macro_f1(build_tuned_model(params, y), X, y, groups=groups)
        rows.append({"candidate": i, **params,
                     "cv_macro_f1": round(float(np.mean(cv)), 4),
                     "cv_spread": round(float(np.max(cv) - np.min(cv)), 4),
                     "seconds": round(time.time() - start)})
        print(rows[-1], flush=True)
    scores = pd.DataFrame(rows).sort_values("cv_macro_f1", ascending=False)

    # The test set is used for exactly two models: the default and the CV winner.
    for idx in {0, int(scores.iloc[0].candidate)}:
        params = {k: scores.set_index("candidate").loc[idx, k] for k in DEFAULTS}
        params = {k: (int(v) if k in ("n_estimators", "max_depth") else float(v))
                  for k, v in params.items()}
        pred = build_tuned_model(params, y).fit(X, y).predict(X_test)
        for k, v in evaluate(y_test, pred).items():
            scores.loc[scores.candidate == idx, f"test_{k}"] = v
    scores.to_csv(SCORES_FILE, index=False)
    return scores


def best_params(scores: pd.DataFrame | None = None) -> dict:
    scores = run() if scores is None else scores
    top = scores.sort_values("cv_macro_f1", ascending=False).iloc[0]
    return {k: (int(top[k]) if k in ("n_estimators", "max_depth") else float(top[k]))
            for k in DEFAULTS}


if __name__ == "__main__":
    print(run(force=True).to_string(index=False))
