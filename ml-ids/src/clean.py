"""Cleaning rules for UNSW-NB15. Each rule is backed by a finding in notebooks/02_eda.

Two kinds of steps live here:
  * clean_frame()            - fixed rules, safe to apply to train and test alike
  * CategoryVocabulary       - LEARNS from the training set, then applies to test
                               (fit on train only, so the test set never influences us)
Scaling / log transforms are NOT here on purpose: they belong to the model pipeline,
fitted inside cross-validation (see TEAM-PLAN decision D6).
"""

from __future__ import annotations

import pandas as pd

from src.data import CATEGORICAL, TARGET_BINARY, TARGET_MULTI

DROP_COLUMNS = ["id"]  # row number; the file is ordered by class, so it leaks the answer
LABEL_COLUMNS = [TARGET_BINARY, TARGET_MULTI]
OTHER = "other"


def clean_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Apply the fixed cleaning rules. Returns a new DataFrame; the input is untouched."""
    out = df.drop(columns=[c for c in DROP_COLUMNS if c in df.columns])
    out = out.assign(**{TARGET_MULTI: out[TARGET_MULTI].str.strip()})
    for col in CATEGORICAL:
        if col in out.columns:
            out[col] = out[col].astype(str).str.strip().str.lower()
    if "service" in out.columns:
        # '-' is not "missing": it means no application protocol was recognised.
        out["service"] = out["service"].replace("-", "none")
    if "state" in out.columns:
        out["state"] = out["state"].str.upper()
    if "is_ftp_login" in out.columns:
        # documented as 0/1 but contains 2 and 4 -> any login counts as 1
        out["is_ftp_login"] = (out["is_ftp_login"] > 0).astype("int64")
    _check_labels(out)
    return out


def _check_labels(df: pd.DataFrame) -> None:
    normal = df[TARGET_MULTI] == "Normal"
    inconsistent = normal != (df[TARGET_BINARY] == 0)
    if inconsistent.any():
        raise ValueError(f"{int(inconsistent.sum())} rows where label and attack_cat disagree")


def drop_exact_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows identical in every column (features AND label). Keeps the first copy.

    Rows with identical features but DIFFERENT labels are kept: they are genuine
    ambiguity in the data, and deleting them would hide it.
    """
    return df.drop_duplicates(keep="first").reset_index(drop=True)


class CategoryVocabulary:
    """Learn which category values are common enough in TRAIN; map the rest to 'other'.

    Why: 'proto' has 133 values, most seen a handful of times. A model can't learn
    anything from a value it saw 3 times, and the test set has values ('ACC', 'CLO'
    in 'state') that never appear in training. Grouping them is honest and stable.
    """

    def __init__(self, min_count: int = 100, columns: list[str] | None = None):
        self.min_count = min_count
        self.columns = list(columns) if columns is not None else list(CATEGORICAL)
        self.vocab_: dict[str, frozenset[str]] | None = None

    def fit(self, train: pd.DataFrame) -> "CategoryVocabulary":
        counts = {c: train[c].value_counts() for c in self.columns}
        self.vocab_ = {c: frozenset(v[v >= self.min_count].index) for c, v in counts.items()}
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.vocab_ is None:
            raise RuntimeError("call fit(train) before transform()")
        replaced = {
            c: df[c].where(df[c].isin(self.vocab_[c]), OTHER) for c in self.columns
        }
        return df.assign(**replaced)
