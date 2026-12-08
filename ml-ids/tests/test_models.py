import numpy as np
import pandas as pd
import pytest

from src.evaluate import cv_macro_f1, duplicate_groups, evaluate, per_class_f1
from src.models import (MODEL_NAMES, WEIGHTINGS, _raise_rare_classes, build_model,
                        class_weight_for, split_xy)


def _toy(n=120, seed=0):
    rng = np.random.default_rng(seed)
    df = pd.DataFrame({
        "proto": rng.choice(["tcp", "udp"], n),
        "service": rng.choice(["none", "http"], n),
        "state": rng.choice(["FIN", "INT"], n),
        "sbytes": rng.integers(0, 10_000, n),
        "dur": rng.random(n),
    })
    df["attack_cat"] = np.where(df.sbytes > 5000, "DoS", "Normal")
    df["label"] = (df.attack_cat != "Normal").astype(int)
    return df


def test_split_xy_removes_both_label_columns():
    X, y = split_xy(_toy(), target="attack_cat")
    assert "label" not in X.columns and "attack_cat" not in X.columns
    assert len(X) == len(y)


def test_split_xy_can_drop_extra_features():
    X, _ = split_xy(_toy(), target="label", drop=["dur"])
    assert "dur" not in X.columns


def test_split_xy_rejects_unknown_target():
    with pytest.raises(ValueError):
        split_xy(_toy(), target="nope")


@pytest.mark.parametrize("name", MODEL_NAMES)
def test_every_model_fits_and_predicts_known_labels(name):
    X, y = split_xy(_toy(), target="attack_cat")
    pred = build_model(name).fit(X, y).predict(X)
    assert set(pred) <= set(y)


def test_build_model_rejects_unknown_name():
    with pytest.raises(ValueError):
        build_model("svm")


def _rare_toy():
    """Toy data with one rare class, so weighting and SMOTE have something to do."""
    df = _toy(n=300)
    df.loc[df.index[:20], "attack_cat"] = "Worms"
    df["label"] = (df.attack_cat != "Normal").astype(int)
    return df


@pytest.mark.parametrize("weighting", WEIGHTINGS)
@pytest.mark.parametrize("name", ["forest", "xgboost"])
def test_tree_models_fit_with_every_weighting(name, weighting, monkeypatch):
    monkeypatch.setattr("src.models.SMOTE_TARGET", 100)
    X, y = split_xy(_rare_toy(), target="attack_cat")
    pred = build_model(name, weighting, y=y).fit(X, y).predict(X)
    assert set(pred) <= set(y)


def test_xgboost_returns_text_labels_not_numbers():
    X, y = split_xy(_toy(), target="attack_cat")
    pred = build_model("xgboost").fit(X, y).predict(X)
    assert set(pred) <= {"DoS", "Normal"}


def test_sqrt_weights_sit_between_none_and_balanced():
    y = pd.Series(["Normal"] * 90 + ["Worms"] * 10)
    w = class_weight_for("sqrt", y)
    # balanced would give Worms 5.0 and Normal 0.56; sqrt pulls both towards 1
    assert 1 < w["Worms"] < 5 and 0.56 < w["Normal"] < 1


def test_sqrt_weighting_needs_labels():
    with pytest.raises(ValueError):
        build_model("forest", "sqrt")


def test_unknown_weighting_is_rejected():
    with pytest.raises(ValueError):
        build_model("forest", "double")


def test_smote_only_tops_up_rare_classes(monkeypatch):
    monkeypatch.setattr("src.models.SMOTE_TARGET", 100)
    y = pd.Series(["Normal"] * 150 + ["Worms"] * 20)
    assert _raise_rare_classes(y) == {"Worms": 100}


def test_smote_does_not_touch_prediction_rows(monkeypatch):
    monkeypatch.setattr("src.models.SMOTE_TARGET", 100)
    X, y = split_xy(_rare_toy(), target="attack_cat")
    pred = build_model("forest", "smote").fit(X, y).predict(X)
    assert len(pred) == len(X)  # synthetic rows exist only inside .fit()


def test_evaluate_on_perfect_predictions():
    y = pd.Series(["Normal", "DoS", "DoS"])
    m = evaluate(y, y)
    assert m == {"accuracy": 1.0, "macro_f1": 1.0, "weighted_f1": 1.0}


def test_macro_f1_punishes_ignoring_a_rare_class():
    y = pd.Series(["Normal"] * 9 + ["Worms"])
    pred = pd.Series(["Normal"] * 10)
    m = evaluate(y, pred)
    assert m["accuracy"] == 0.9
    assert m["macro_f1"] < 0.5  # the whole point of using macro-F1


def test_per_class_f1_lists_every_class():
    y = pd.Series(["a", "b", "c"])
    assert list(per_class_f1(y, pd.Series(["a", "b", "b"])).index) == ["a", "b", "c"]


def test_duplicate_rows_share_a_group():
    X = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "x"]})
    g = duplicate_groups(X)
    assert g[0] == g[1] and g[0] != g[2]


def test_cv_macro_f1_returns_one_score_per_fold():
    X, y = split_xy(_toy(n=300), target="attack_cat")
    scores = cv_macro_f1(build_model("tree"), X, y, n_splits=3)
    assert len(scores) == 3 and all(0 <= s <= 1 for s in scores)


def test_xgboost_accepts_tuning_settings():
    X, y = split_xy(_toy(), target="attack_cat")
    pipe = build_model("xgboost").set_params(clf__max_depth=3, clf__subsample=0.8,
                                             clf__colsample_bytree=0.8, clf__min_child_weight=3)
    assert set(pipe.fit(X, y).predict(X)) <= set(y)
