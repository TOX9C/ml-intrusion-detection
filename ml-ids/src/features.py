"""Feature selection (TEAM-PLAN decision D8). Every selector lives INSIDE the pipeline,
so it is re-learned on each cross-validation fold and on the full training set: the rows
used to score a choice never helped make that choice.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectFromModel
from sklearn.pipeline import Pipeline

from src.data import CATEGORICAL
from src.models import SEED, build_model

FEATURE_SETS = ("all", "decorrelated", "top30", "top20", "top10")
TTL_FEATURES = ("sttl", "dttl", "ct_state_ttl")  # the lab-giveaway columns (notebooks 02 and 04)
CORRELATION_LIMIT = 0.95


class DropCorrelated(TransformerMixin, BaseEstimator):
    """Drop one column of every numeric pair whose correlation is above `limit`.

    Columns are checked left to right; a column is dropped if it is a near-copy of a column
    that is being kept. Learned in .fit() (training data only), applied in .transform().
    """

    def __init__(self, limit: float = CORRELATION_LIMIT):
        self.limit = limit

    def fit(self, X: pd.DataFrame, y=None):
        numeric = [c for c in X.columns if c not in CATEGORICAL]
        corr = X[numeric].corr().abs().fillna(0)
        kept: list[str] = []
        self.dropped_ = []
        for col in numeric:
            if any(corr.loc[col, k] > self.limit for k in kept):
                self.dropped_.append(col)
            else:
                kept.append(col)
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        return X.drop(columns=self.dropped_)


class DropColumns(TransformerMixin, BaseEstimator):
    """Remove fixed columns, e.g. the TTL features for the shortcut check."""

    def __init__(self, columns=()):
        self.columns = columns

    def fit(self, X, y=None):
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        return X.drop(columns=[c for c in self.columns if c in X.columns])


def _top_k_selector(k: int) -> SelectFromModel:
    # A small, fast forest ranks the features; only the k most important are passed on.
    ranker = RandomForestClassifier(n_estimators=50, n_jobs=-1, random_state=SEED)
    return SelectFromModel(ranker, max_features=k, threshold=-np.inf)


def build_selected_model(feature_set: str, y=None, model: str = "xgboost",
                         weighting: str = "sqrt", drop_ttl: bool = False) -> Pipeline:
    """The D10 winner (XGBoost + sqrt weights) with a feature-selection step added.
    drop_ttl=True removes the TTL features first, so selection picks from the rest."""
    pipe = _build_selected(feature_set, y, model, weighting)
    if not drop_ttl:
        return pipe
    return Pipeline([("drop_ttl", DropColumns(TTL_FEATURES)), *pipe.steps])


def _build_selected(feature_set: str, y, model: str, weighting: str) -> Pipeline:
    if feature_set not in FEATURE_SETS:
        raise ValueError(f"unknown feature set {feature_set!r}; choose from {FEATURE_SETS}")
    base = build_model(model, weighting, y=y)
    if feature_set == "all":
        return base
    if feature_set == "decorrelated":
        return Pipeline([("decorrelate", DropCorrelated()), *base.steps])
    k = int(feature_set.removeprefix("top"))
    prep, clf = base.steps[0], base.steps[-1]
    return Pipeline([prep, ("select", _top_k_selector(k)), clf])
