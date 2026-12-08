"""Experiment D8: how many features do we need? (used by notebook 06)

The D10 winner (XGBoost + sqrt weights) is trained with 5 feature sets: all 42, near-copies
removed, and the top 30 / 20 / 10 by importance; each once WITH and once WITHOUT the TTL
features (the lab shortcut). Same fair method as D10: cross-validation on training data
decides, the test set only reports.

Fair folds for small feature sets: a model that sees only 10 columns treats rows as identical
when those 10 columns match. So the folds group rows that are identical in the 10 most
important columns, the strictest grouping any of the sets needs, and every set uses the
same folds.

Results are cached in results/. Run directly to (re)compute:  python -m src.d8
"""

from __future__ import annotations

import json
import time
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from src.evaluate import cv_macro_f1, duplicate_groups, evaluate
from src.features import FEATURE_SETS, TTL_FEATURES, build_selected_model
from src.models import split_xy

ROOT = Path(__file__).resolve().parents[1]
SCORES_FILE = ROOT / "results" / "d8_feature_selection.csv"
FEATURES_FILE = ROOT / "results" / "d8_selected_features.json"


def _kept_features(pipe, all_features: list[str]) -> list[str]:
    """Names of the columns that reach the classifier, after a full-train fit."""
    steps = dict(pipe.steps)
    if "drop_ttl" in steps:
        all_features = [c for c in all_features if c not in TTL_FEATURES]
    if "decorrelate" in steps:
        return [c for c in all_features if c not in steps["decorrelate"].dropped_]
    if "select" in steps:
        names = steps["prep"].get_feature_names_out()
        kept = names[steps["select"].get_support()]
        return [n.split("__", 1)[1] for n in kept]
    return all_features


def run(force: bool = False) -> tuple[pd.DataFrame, dict]:
    if SCORES_FILE.exists() and FEATURES_FILE.exists() and not force:
        return pd.read_csv(SCORES_FILE), json.loads(FEATURES_FILE.read_text())

    train = pd.read_parquet(ROOT / "data/processed/train_clean.parquet")
    test = pd.read_parquet(ROOT / "data/processed/test_clean.parquet")
    X, y = split_xy(train, "attack_cat")
    X_test, y_test = split_xy(test, "attack_cat")

    top10 = _kept_features(build_selected_model("top10", y=y).fit(X, y), list(X.columns))
    groups = duplicate_groups(X[top10])

    rows, kept = [], {}
    for drop_ttl, feature_set in product((False, True), FEATURE_SETS):
        start = time.time()
        name = feature_set + (" no TTL" if drop_ttl else "")
        cv = cv_macro_f1(build_selected_model(feature_set, y=y, drop_ttl=drop_ttl), X, y,
                         groups=groups)
        pipe = build_selected_model(feature_set, y=y, drop_ttl=drop_ttl).fit(X, y)
        kept[name] = _kept_features(pipe, list(X.columns))
        rows.append({"feature_set": feature_set, "ttl": "without" if drop_ttl else "with",
                     "n_features": len(kept[name]),
                     "cv_macro_f1": round(float(np.mean(cv)), 4),
                     "cv_spread": round(float(np.max(cv) - np.min(cv)), 4),
                     **{f"test_{k}": v for k, v in evaluate(y_test, pipe.predict(X_test)).items()},
                     "seconds": round(time.time() - start)})
        print(rows[-1], flush=True)

    scores = pd.DataFrame(rows)
    scores.to_csv(SCORES_FILE, index=False)
    FEATURES_FILE.write_text(json.dumps(kept, indent=1))
    return scores, kept


if __name__ == "__main__":
    print(run(force=True)[0].to_string(index=False))
