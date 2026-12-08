"""Two sanity checks on the suspiciously high CIC-IDS2017 scores (used by notebook 09).

1. Port shortcut: retrain without `Dst Port`. Many attacks in the lab hit one fixed port, so the
   port number alone can give the answer away.
2. Zero-day test: train WITHOUT one attack family, then show the model that family's test flows.
   A misuse detector has never seen it, so does it at least raise *an* alarm (any non-Benign label)?

Cached in results/. Run directly to (re)compute:  python -m src.d2_checks
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

from src import cicids
from src.evaluate import evaluate
from src.features import DropColumns
from src.tuning import best_params, build_tuned_model

ROOT = Path(__file__).resolve().parents[1]
CHECKS_FILE = ROOT / "results" / "d2_cicids_checks.json"
HIDDEN_FAMILIES = ("DDoS", "PortScan", "BruteForce", "Bot")


def run(force: bool = False) -> dict:
    if CHECKS_FILE.exists() and not force:
        return json.loads(CHECKS_FILE.read_text())
    train, test = cicids.load()
    X, y = train.drop(columns=[cicids.TARGET]), train[cicids.TARGET]
    X_test, y_test = test.drop(columns=[cicids.TARGET]), test[cicids.TARGET]
    params = best_params()
    out: dict = {}

    start = time.time()
    model = build_tuned_model(params, y)
    no_port = Pipeline([("drop_port", DropColumns(("Dst Port",))), *model.steps])
    pred = no_port.fit(X, y).predict(X_test)
    out["no_port"] = {**evaluate(y_test, pred), "seconds": round(time.time() - start)}
    print("no port:", out["no_port"], flush=True)

    out["zero_day"] = {}
    for family in HIDDEN_FAMILIES:
        start = time.time()
        keep = y != family
        model = build_tuned_model(params, y[keep]).fit(X[keep], y[keep])
        hidden = y_test == family
        labels = pd.Series(model.predict(X_test[hidden]))
        out["zero_day"][family] = {
            "test_rows": int(hidden.sum()),
            "share_flagged_as_attack": round(float((labels != "Benign").mean()), 4),
            "labels_given": {k: int(v) for k, v in labels.value_counts().items()},
            "seconds": round(time.time() - start),
        }
        print(family, out["zero_day"][family], flush=True)

    CHECKS_FILE.write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    print(json.dumps(run(force=True), indent=1))
