"""The fixed metric set (TEAM-PLAN decision D5). Declared once, used for every model."""

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score


def evaluate(y_true, y_pred) -> dict[str, float]:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
    }


def per_class_f1(y_true, y_pred) -> pd.Series:
    labels = sorted(set(y_true))
    scores = f1_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    return pd.Series(scores, index=labels, name="f1").round(3)


def duplicate_groups(X: pd.DataFrame) -> pd.Series:
    """One group id per distinct row: identical rows share an id."""
    return pd.util.hash_pandas_object(X, index=False)


def cv_macro_f1(model, X: pd.DataFrame, y: pd.Series, n_splits: int = 3, seed: int = 42,
                groups=None) -> list[float]:
    """Macro-F1 on n_splits folds of the TRAINING data (the test set is never touched).

    Folds keep every class's share (stratified) and keep identical rows together (grouped),
    so a duplicated row can't sit in both the study half and the quiz half of a fold.
    `groups` overrides what counts as identical (default: identical in every column of X).
    """
    from sklearn.model_selection import StratifiedGroupKFold, cross_val_score

    folds = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    scores = cross_val_score(model, X, y, groups=duplicate_groups(X) if groups is None else groups, cv=folds, scoring="f1_macro")
    return [round(float(s), 4) for s in scores]


def best_possible_predictions(X: pd.DataFrame, y: pd.Series) -> pd.Series:
    """What a perfect model could do at best: answer every group of identical rows with the
    group's most common label. Rows whose features are identical can't be told apart by ANY
    model, so the minority labels in such a group are unavoidable mistakes.
    (It peeks at the answers, so it is a ceiling to compare against, never a real model.)
    """
    groups = duplicate_groups(X).to_numpy()
    frame = pd.DataFrame({"group": groups, "label": np.asarray(y)})
    majority = frame.groupby("group")["label"].agg(lambda s: s.value_counts().index[0])
    return pd.Series(frame["group"].map(majority).to_numpy(), index=y.index, name=y.name)
