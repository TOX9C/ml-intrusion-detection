"""CIC-IDS2017, corrected version (Engelen et al. 2021), as our comparison dataset (decision D2).

What this module does, step by step:
1. read the 5 day files (Monday..Friday), about 2.1M flows
2. drop identifier columns (IPs, ports of the client side, timestamps, flow ids): they name
   *machines and moments*, not *behaviour*, and would let a model memorise the lab
3. drop the "Attempted" rows: attacks that failed and carry no attack payload. The authors of the
   corrected dataset label them separately because they look like normal traffic
4. group the 14 attack labels into 8 families, like UNSW-NB15's families
5. fix infinities (division by zero in rate columns) and store as float32 to save memory
6. split train/test: CIC-IDS2017 has NO official split, so we make one: 2/3 train, 1/3 test,
   stratified by class and GROUPED so identical rows never land on both sides

Run directly to build the cached files:  python -m src.cicids
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.evaluate import duplicate_groups

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "cicids2017" / "csv"
TRAIN_FILE = ROOT / "data" / "processed" / "cicids_train.parquet"
TEST_FILE = ROOT / "data" / "processed" / "cicids_test.parquet"
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday")
TARGET = "family"
SEED = 42

IDENTIFIERS = ["id", "Flow ID", "Src IP", "Src Port", "Dst IP", "Timestamp", "Attempted Category"]

FAMILIES = {
    "BENIGN": "Benign",
    "FTP-Patator": "BruteForce", "SSH-Patator": "BruteForce",
    "DoS Hulk": "DoS", "DoS GoldenEye": "DoS", "DoS Slowloris": "DoS", "DoS Slowhttptest": "DoS",
    "DDoS": "DDoS",
    "Heartbleed": "Heartbleed",
    "Portscan": "PortScan",
    "Infiltration - Portscan": "PortScan",  # a port scan launched from the infiltrated machine
    "Infiltration": "Infiltration",
    "Web Attack - Brute Force": "WebAttack", "Web Attack - XSS": "WebAttack",
    "Web Attack - SQL Injection": "WebAttack",
    "Botnet": "Bot",
}


def family_of(label: str) -> str | None:
    """Family for a raw label; None for 'Attempted' rows (dropped). Unknown labels raise."""
    if label.endswith(" - Attempted"):
        return None
    if label not in FAMILIES:
        raise ValueError(f"unknown CIC-IDS2017 label {label!r}")
    return FAMILIES[label]


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.drop(columns=[c for c in IDENTIFIERS if c in raw.columns])
    families = df.pop("Label").map(family_of)
    keep = families.notna()
    df = df.loc[keep].replace([np.inf, -np.inf], np.nan).fillna(-1)
    df = df.astype("float32")
    df.columns = [c.strip() for c in df.columns]
    df[TARGET] = families[keep].to_numpy()
    return df.reset_index(drop=True)


def load_all() -> pd.DataFrame:
    frames = [clean(pd.read_csv(RAW / f"{day}.csv")) for day in DAYS]
    return pd.concat(frames, ignore_index=True)


def split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    X = df.drop(columns=[TARGET])
    folds = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=SEED)
    train_idx, test_idx = next(folds.split(X, df[TARGET], groups=duplicate_groups(X)))
    return df.iloc[train_idx].reset_index(drop=True), df.iloc[test_idx].reset_index(drop=True)


def load(force: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    if TRAIN_FILE.exists() and TEST_FILE.exists() and not force:
        return pd.read_parquet(TRAIN_FILE), pd.read_parquet(TEST_FILE)
    train, test = split(load_all())
    TRAIN_FILE.parent.mkdir(parents=True, exist_ok=True)
    train.to_parquet(TRAIN_FILE, index=False)
    test.to_parquet(TEST_FILE, index=False)
    return train, test


if __name__ == "__main__":
    tr, te = load(force=True)
    print(f"train {tr.shape}, test {te.shape}")
    print(pd.DataFrame({"train": tr[TARGET].value_counts(), "test": te[TARGET].value_counts()}))
