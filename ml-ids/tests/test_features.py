import numpy as np
import pandas as pd
import pytest

from src.evaluate import best_possible_predictions
from src.features import FEATURE_SETS, DropCorrelated, build_selected_model
from src.models import split_xy


def _toy(n=300, seed=0):
    rng = np.random.default_rng(seed)
    sbytes = rng.integers(0, 10_000, n)
    df = pd.DataFrame({
        "proto": rng.choice(["tcp", "udp"], n),
        "service": rng.choice(["none", "http"], n),
        "state": rng.choice(["FIN", "INT"], n),
        "sbytes": sbytes,
        "sbytes_copy": sbytes * 2 + 1,          # a near-copy that should be dropped
        "dur": rng.random(n),
    })
    df["attack_cat"] = np.where(df.sbytes > 5000, "DoS", "Normal")
    df["label"] = (df.attack_cat != "Normal").astype(int)
    return df


def test_drop_correlated_removes_the_near_copy_only():
    X, _ = split_xy(_toy(), "attack_cat")
    out = DropCorrelated().fit(X).transform(X)
    assert "sbytes_copy" not in out.columns
    assert {"sbytes", "dur", "proto"} <= set(out.columns)


def test_drop_correlated_learns_from_fit_data_only():
    X, _ = split_xy(_toy(), "attack_cat")
    d = DropCorrelated().fit(X)
    other = X.assign(dur=X.sbytes)  # in new data dur copies sbytes, but fit didn't see that
    assert "dur" in d.transform(other).columns


@pytest.mark.parametrize("feature_set", FEATURE_SETS)
def test_every_feature_set_fits_and_predicts(feature_set):
    X, y = split_xy(_toy(), "attack_cat")
    pred = build_selected_model(feature_set, y=y).fit(X, y).predict(X)
    assert set(pred) <= set(y)


def test_unknown_feature_set_is_rejected():
    with pytest.raises(ValueError):
        build_selected_model("top999x")


def test_best_possible_uses_the_majority_of_identical_rows():
    X = pd.DataFrame({"a": [1, 1, 1, 2]})
    y = pd.Series(["DoS", "DoS", "Backdoor", "Normal"])
    assert list(best_possible_predictions(X, y)) == ["DoS", "DoS", "DoS", "Normal"]


def test_drop_ttl_removes_ttl_columns_before_anything_else():
    df = _toy().assign(sttl=1, dttl=2, ct_state_ttl=3)
    X, y = split_xy(df, "attack_cat")
    pipe = build_selected_model("all", y=y, drop_ttl=True)
    assert pipe.steps[0][0] == "drop_ttl"
    assert not {"sttl", "dttl", "ct_state_ttl"} & set(pipe.steps[0][1].transform(X).columns)
    assert set(pipe.fit(X, y).predict(X)) <= set(y)


def test_cv_accepts_custom_groups():
    from src.evaluate import cv_macro_f1
    X, y = split_xy(_toy(), "attack_cat")
    groups = pd.Series(np.arange(len(X)) % 30)
    assert len(cv_macro_f1(build_selected_model("all", y=y), X, y, groups=groups)) == 3
