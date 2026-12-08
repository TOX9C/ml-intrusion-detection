"""Model definitions. Each model is a Pipeline: preprocessing + classifier.

Putting the preprocessing INSIDE the pipeline means `.fit(train)` learns scaling/encoding
from the training data only, and `.predict(test)` just applies it. No leakage by construction.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTENC
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import (FunctionTransformer, LabelEncoder, OneHotEncoder,
                                   OrdinalEncoder, StandardScaler)
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils.class_weight import compute_class_weight, compute_sample_weight
from xgboost import XGBClassifier

from src.data import CATEGORICAL, TARGET_BINARY, TARGET_MULTI

SEED = 42
MODEL_NAMES = ("logreg", "tree", "forest", "xgboost")

# How to deal with rare classes (TEAM-PLAN decision D10):
#   none     - every row counts the same
#   balanced - a mistake on a class costs 1 / (its share of rows): rare mistakes cost a lot
#   sqrt     - halfway: the square root of the balanced weights
#   smote    - no weights, but create synthetic rows for rare classes (training data only)
WEIGHTINGS = ("none", "balanced", "sqrt", "smote")
SMOTE_TARGET = 10_000  # SMOTE raises every class smaller than this up to this many rows


def split_xy(df: pd.DataFrame, target: str, drop: list[str] | None = None):
    """Separate features (X) from the answer (y). Both label columns leave X."""
    if target not in (TARGET_BINARY, TARGET_MULTI):
        raise ValueError(f"target must be {TARGET_BINARY!r} or {TARGET_MULTI!r}")
    X = df.drop(columns=[TARGET_BINARY, TARGET_MULTI, *(drop or [])])
    return X, df[target]


def _categorical(X: pd.DataFrame) -> list[str]:
    return [c for c in CATEGORICAL if c in X.columns]


def _numeric(X: pd.DataFrame) -> list[str]:
    return [c for c in X.columns if c not in CATEGORICAL]


def _tree_preprocessor() -> ColumnTransformer:
    # Trees only ask "is value > threshold?", so categories just need a number and
    # numeric columns need no scaling. Output order: the categorical columns first.
    return ColumnTransformer(
        [("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1),
          _categorical)],
        remainder="passthrough",
    )


def _linear_preprocessor() -> ColumnTransformer:
    # Logistic regression multiplies each feature by a weight, so it needs:
    # one column per category (one-hot), and numbers squashed (log) and put on the same scale.
    numeric = make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
    return ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), _categorical),
         ("num", numeric, _numeric)],
    )


def class_weight_for(weighting: str, y=None):
    """Translate a weighting name into the `class_weight` value the classifiers accept."""
    if weighting not in WEIGHTINGS:
        raise ValueError(f"unknown weighting {weighting!r}; choose from {WEIGHTINGS}")
    if weighting in ("none", "smote"):
        return None
    if weighting == "balanced":
        return "balanced"
    if y is None:
        raise ValueError("weighting 'sqrt' needs the training labels y")
    classes = np.unique(y)
    balanced = compute_class_weight("balanced", classes=classes, y=np.asarray(y))
    return dict(zip(classes, np.sqrt(balanced)))


def _raise_rare_classes(y) -> dict:
    """SMOTE target: every class below SMOTE_TARGET rows is topped up to SMOTE_TARGET."""
    counts = pd.Series(y).value_counts()
    return {cls: SMOTE_TARGET for cls, n in counts.items() if n < SMOTE_TARGET}


class XGBWithLabels(ClassifierMixin, BaseEstimator):
    """XGBoost made to behave like the scikit-learn models.

    XGBoost wants labels as numbers 0..k-1 and has no `class_weight` option, so this wrapper
    turns text labels into numbers (and back) and turns class weights into per-row weights.
    """

    def __init__(self, class_weight=None, n_estimators=300, max_depth=8,
                 learning_rate=0.1, min_child_weight=1.0, subsample=1.0,
                 colsample_bytree=1.0, random_state=SEED, n_jobs=-1):
        self.class_weight = class_weight
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.min_child_weight = min_child_weight
        self.subsample = subsample
        self.colsample_bytree = colsample_bytree
        self.random_state = random_state
        self.n_jobs = n_jobs

    def fit(self, X, y):
        self.encoder_ = LabelEncoder().fit(y)
        self.classes_ = self.encoder_.classes_
        weights = (None if self.class_weight is None
                   else compute_sample_weight(self.class_weight, np.asarray(y)))
        self.model_ = XGBClassifier(
            n_estimators=self.n_estimators, max_depth=self.max_depth,
            learning_rate=self.learning_rate, min_child_weight=self.min_child_weight,
            subsample=self.subsample, colsample_bytree=self.colsample_bytree, tree_method="hist",
            random_state=self.random_state, n_jobs=self.n_jobs,
        )
        self.model_.fit(X, self.encoder_.transform(y), sample_weight=weights)
        return self

    def predict(self, X):
        return self.encoder_.inverse_transform(self.model_.predict(X))


def _classifier(name: str, class_weight):
    if name == "logreg":
        return LogisticRegression(max_iter=2000, class_weight=class_weight)
    if name == "tree":
        return DecisionTreeClassifier(class_weight=class_weight, random_state=SEED)
    if name == "forest":
        return RandomForestClassifier(n_estimators=200, class_weight=class_weight,
                                      n_jobs=-1, random_state=SEED)
    if name == "xgboost":
        return XGBWithLabels(class_weight=class_weight)
    raise ValueError(f"unknown model {name!r}; choose from {MODEL_NAMES}")


def build_model(name: str, weighting: str = "balanced", y=None):
    """A ready-to-fit pipeline. `y` (training labels) is only needed for weighting='sqrt'."""
    clf = _classifier(name, class_weight_for(weighting, y))
    prep = _linear_preprocessor() if name == "logreg" else _tree_preprocessor()
    if weighting != "smote":
        return Pipeline([("prep", prep), ("clf", clf)])
    if name == "logreg":
        raise ValueError("smote is only set up for the tree models")
    # imblearn's Pipeline runs SMOTE during .fit() only, never during .predict(),
    # so synthetic rows can never reach the test set.
    smote = SMOTENC(categorical_features=list(range(len(CATEGORICAL))),
                    sampling_strategy=_raise_rare_classes, random_state=SEED)
    return ImbPipeline([("prep", prep), ("smote", smote), ("clf", clf)])
