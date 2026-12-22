import pandas as pd

from src.pooled import pooled_split


def test_pooled_split_uses_every_row_once_and_keeps_class_shares():
    def frame(n, start):
        return pd.DataFrame({"dur": range(start, start + n), "label": 0,
                             "attack_cat": ["Normal"] * (n // 2) + ["DoS"] * (n // 2)})
    X_train, X_test, _, y_test = pooled_split(frame(60, 0), frame(40, 60))
    assert len(X_test) == 20
    assert sorted([*X_train.dur, *X_test.dur]) == list(range(100))
    assert y_test.value_counts().to_dict() == {"Normal": 10, "DoS": 10}
    assert not {"label", "attack_cat"} & set(X_train.columns)
