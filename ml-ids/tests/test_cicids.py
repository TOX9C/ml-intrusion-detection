import numpy as np
import pandas as pd
import pytest

from src.cicids import TARGET, clean, family_of, split


def test_attempted_rows_get_no_family():
    assert family_of("DoS Hulk - Attempted") is None


def test_labels_map_to_families():
    assert family_of("SSH-Patator") == "BruteForce"
    assert family_of("Web Attack - XSS") == "WebAttack"


def test_unknown_label_is_an_error():
    with pytest.raises(ValueError):
        family_of("Totally New Attack")


def _raw():
    return pd.DataFrame({
        "id": [1, 2, 3], "Flow ID": ["a", "b", "c"], "Src IP": ["x"] * 3, "Src Port": [1, 2, 3],
        "Dst IP": ["y"] * 3, "Timestamp": ["t"] * 3, "Attempted Category": [-1, 2, -1],
        "Dst Port": [80, 80, 22], "Flow Bytes/s": [1.0, np.inf, 3.0],
        "Label": ["BENIGN", "DDoS - Attempted", "DDoS"],
    })


def test_clean_drops_identifiers_attempted_rows_and_infinities():
    out = clean(_raw())
    assert list(out[TARGET]) == ["Benign", "DDoS"]
    assert "Src IP" not in out.columns and "Timestamp" not in out.columns
    assert np.isfinite(out.drop(columns=[TARGET]).to_numpy()).all()


def test_split_keeps_identical_rows_on_one_side():
    rng = np.random.default_rng(0)
    df = pd.DataFrame({"a": rng.integers(0, 20, 600).astype("float32"),
                       TARGET: rng.choice(["Benign", "DoS"], 600)})
    train, test = split(df)
    key = lambda d: set(map(tuple, d.drop(columns=[TARGET]).to_numpy()))
    assert not key(train) & key(test)
