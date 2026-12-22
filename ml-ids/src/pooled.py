"""Extra check: our final recipe under another paper's protocol, for a direct comparison.

Mezher et al. (2026, doi:10.18280/ijsse.160714) join the official train and test files and
re-split them 80/20 at random (stratified, seed 42). Their XGBoost reports accuracy 0.8343 and
macro-F1 0.5916. That split is EASIER than the official one: train and test come from the same
mix, and copies of a row can land on both sides. So this number is only for comparing with that
paper. Our headline stays the official split.

Caveat: our settings were chosen on the official training file, and part of that file is in this
test split. Nothing was re-tuned here.

Cached in results/. Run directly to (re)compute:  python -m src.pooled
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from src.evaluate import evaluate, per_class_f1
from src.models import SEED, split_xy
from src.tuning import best_params, build_tuned_model

ROOT = Path(__file__).resolve().parents[1]
RESULTS_FILE = ROOT / "results" / "pooled_split_comparison.json"
PAPER = {"accuracy": 0.8343, "macro_f1": 0.5916, "weighted_f1": 0.8161}


def pooled_split(train: pd.DataFrame, test: pd.DataFrame):
    pooled = pd.concat([train, test], ignore_index=True)
    X, y = split_xy(pooled, "attack_cat")
    return train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)


def run(force: bool = False) -> dict:
    if RESULTS_FILE.exists() and not force:
        return json.loads(RESULTS_FILE.read_text())
    X_train, X_test, y_train, y_test = pooled_split(
        pd.read_parquet(ROOT / "data/processed/train_clean.parquet"),
        pd.read_parquet(ROOT / "data/processed/test_clean.parquet"))
    pred = build_tuned_model(best_params(), y_train).fit(X_train, y_train).predict(X_test)
    result = {"test_rows": len(y_test), "ours": evaluate(y_test, pred), "paper": PAPER,
              "ours_per_class_f1": per_class_f1(y_test, pred).to_dict()}
    RESULTS_FILE.write_text(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    print(json.dumps(run(force=True), indent=1))
