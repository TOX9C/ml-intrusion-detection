import pandas as pd
import pytest

from src.clean import CategoryVocabulary, clean_frame, drop_exact_duplicates


def _frame(**overrides):
    base = {
        "id": [1, 2, 3],
        "proto": ["tcp", "udp", "tcp"],
        "service": ["-", "http", "dns"],
        "state": ["FIN", "INT", "FIN"],
        "is_ftp_login": [0, 2, 4],
        "sbytes": [100, 200, 300],
        "label": [0, 1, 1],
        "attack_cat": ["Normal", "DoS", "DoS"],
    }
    base.update(overrides)
    return pd.DataFrame(base)


def test_clean_drops_id_column():
    assert "id" not in clean_frame(_frame()).columns


def test_clean_binarizes_is_ftp_login():
    assert clean_frame(_frame())["is_ftp_login"].tolist() == [0, 1, 1]


def test_clean_renames_dash_service_to_none():
    assert clean_frame(_frame())["service"].tolist() == ["none", "http", "dns"]


def test_clean_strips_whitespace_in_labels():
    df = _frame(attack_cat=[" Normal", "DoS ", "DoS"])
    assert clean_frame(df)["attack_cat"].tolist() == ["Normal", "DoS", "DoS"]


def test_clean_does_not_mutate_input():
    df = _frame()
    before = df.copy()
    clean_frame(df)
    pd.testing.assert_frame_equal(df, before)


def test_clean_rejects_inconsistent_labels():
    df = _frame(label=[1, 1, 1])  # row 0 says attack but category says Normal
    with pytest.raises(ValueError, match="label"):
        clean_frame(df)


def test_vocabulary_keeps_frequent_and_maps_rare_and_unseen_to_other():
    train = pd.DataFrame({"proto": ["tcp"] * 5 + ["udp"] * 5 + ["gre"], "state": ["FIN"] * 11})
    test = pd.DataFrame({"proto": ["tcp", "gre", "sctp"], "state": ["FIN", "FIN", "ACC"]})
    vocab = CategoryVocabulary(min_count=2, columns=["proto", "state"]).fit(train)
    out = vocab.transform(test)
    assert out["proto"].tolist() == ["tcp", "other", "other"]  # gre rare in train, sctp unseen
    assert out["state"].tolist() == ["FIN", "FIN", "other"]
    assert test["proto"].tolist() == ["tcp", "gre", "sctp"]  # input untouched


def test_vocabulary_must_be_fitted_before_transform():
    with pytest.raises(RuntimeError):
        CategoryVocabulary(min_count=2, columns=["proto"]).transform(pd.DataFrame({"proto": ["tcp"]}))


def test_drop_exact_duplicates_keeps_first_and_ignores_nothing_else():
    df = pd.DataFrame({"a": [1, 1, 1, 2], "attack_cat": ["DoS", "DoS", "Normal", "DoS"]})
    out = drop_exact_duplicates(df)
    # rows 0 and 1 are identical -> one removed; row 2 has same features but a different label -> kept
    assert out["attack_cat"].tolist() == ["DoS", "Normal", "DoS"]
