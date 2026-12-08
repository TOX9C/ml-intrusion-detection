# %% [markdown]
# # 03 — Cleaning: apply the fixes and save clean data
#
# **Goal:** turn the raw files into clean files every later notebook can load in one line.
# Every rule here comes from a finding in notebook 02. The rules live in `src/clean.py`, and
# `tests/test_clean.py` checks each one (run `pytest` to check them).
#
# ### The golden rule: the test set is a sealed exam
# Anything we **learn from data** (which categories are common, averages, scales...) we learn
# from the **training set only**, then apply it unchanged to the test set. If we peeked at the test set
# while preparing, our final score would be like a student who saw the exam paper beforehand. This
# mistake is called **data leakage**, and it is the #1 reason ML projects lose marks.
#
# | Step | Rule | Learns from data? | Applied to |
# |---|---|---|---|
# | A | drop `id` | no | train + test |
# | B | tidy text (`-` → `none`, trim spaces, consistent case) | no | train + test |
# | C | `is_ftp_login`: 2 and 4 → 1 | no | train + test |
# | D | check `label` agrees with `attack_cat` | no | train + test |
# | E | rare / unseen categories → `other` | **yes, from train only** | train + test |
# | F | remove exact duplicates | no | **train only** (second version) |

# %%
import json
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

from pathlib import Path

import pandas as pd

from src.clean import CategoryVocabulary, clean_frame, drop_exact_duplicates
from src.data import load_split

raw_train = load_split("train")
raw_test = load_split("test")

# %% [markdown]
# ## Steps A–D: fixed rules
#
# **A. Drop `id`.** It's just the row number. Worse, the file is *sorted by class* (Normal rows
# first, Generic last), so the row number secretly tells you the class. Keeping it would let the model
# cheat. Let's prove it:

# %%
for cls in ["Normal", "Generic"]:
    ids = raw_train.loc[raw_train.attack_cat == cls, "id"]
    print(f"{cls:8s}: median id = {int(ids.median()):>7,}")

# %% [markdown]
# Normal rows sit at the start of the file and Generic at the end. A model could learn "big id →
# Generic". So `id` goes.
#
# **B, C, D** are the format fixes from Finding 6. `clean_frame` applies all four and returns a
# *new* table, leaving the raw data untouched, so we can always compare before and after.

# %%
train = clean_frame(raw_train)
test = clean_frame(raw_test)
print("columns now:", train.shape[1], "(was", raw_train.shape[1], ")")
print("service values:", train.service.value_counts().head(4).to_dict())
print("is_ftp_login values:", sorted(train.is_ftp_login.unique()))

# %% [markdown]
# ## Step E: rare and unseen categories → `other` (learned from train only)
#
# `CategoryVocabulary` looks at the **training set** and keeps a category value only if it
# appears at least 100 times. Everything else, including values that only exist in the test set,
# becomes `other`. Notice: `.fit(train)` and then `.transform(...)` on both. **We never call
# `.fit(test)`.**

# %%
vocab = CategoryVocabulary(min_count=100).fit(train)
for col, kept in vocab.vocab_.items():
    shown = sorted(kept) if len(kept) <= 15 else sorted(kept)[:8] + ["..."]
    print(f"{col:8s}: keeps {len(kept):>3} values -> {shown}")

before = {c: train[c].nunique() for c in vocab.columns}
train = vocab.transform(train)
test = vocab.transform(test)
for c in vocab.columns:
    moved = int((test[c] == "other").sum())
    print(f"{c:8s}: {before[c]:>3} values -> {train[c].nunique():>2};  test rows now 'other': {moved:,}")

# %% [markdown]
# `proto` goes from 133 values to 103 (102 common ones + `other`), `service` from 13 to 9, `state`
# from 9 to 5. The test rows with `state = ACC/CLO` (never seen in training) are now `other`, so
# the model won't crash or guess on them. Want fewer `proto` values? Raise `min_count`; that's a
# tuning choice we can revisit in feature selection.
#
# ## Step F: a second training set without duplicates
#
# From notebook 02: 39% of training rows are exact copies. We keep **both** versions:
#
# * `train_clean`: all rows. This is what most papers use, so it's the version to compare with the literature.
# * `train_clean_dedup`: copies removed. Better to experiment with: every distinct example counts once.
#
# **Why not remove duplicates from the test set too?** The test set is the official benchmark. If we
# changed it, our numbers would no longer be comparable with any published paper. We report a note
# about it instead.
#
# ⚠️ **Order matters:** we deduplicate *after* steps A–E. Two rows that only differed in `id` are real
# duplicates; two protocols that both became `other` are now also identical. That's intended,
# because they look the same to the model.

# %%
train_dedup = drop_exact_duplicates(train)
print(f"train_clean      : {len(train):,} rows")
print(f"train_clean_dedup: {len(train_dedup):,} rows  ({len(train) - len(train_dedup):,} copies removed)")
pd.DataFrame({"all rows": train.attack_cat.value_counts(),
              "after dedup": train_dedup.attack_cat.value_counts()})

# %% [markdown]
# ### A fact to report honestly: train and test overlap
# Some test rows are exact copies of training rows. The model has, in effect, seen those exam
# questions. We don't change the official test set, but we measure the overlap and state it in the report.

# %%
feature_cols = [c for c in train.columns if c not in ("label", "attack_cat")]
seen = set(map(tuple, train[feature_cols].drop_duplicates().itertuples(index=False)))
in_train = test[feature_cols].apply(tuple, axis=1).isin(seen)
print(f"test rows whose features also appear in train: {int(in_train.sum()):,} ({in_train.mean():.1%})")
test.loc[in_train, "attack_cat"].value_counts().rename("overlapping test rows").to_frame()

# %% [markdown]
# ## Save
#
# We save in **Parquet** format, not CSV. Parquet is smaller, loads ~10× faster, and remembers
# column types (CSV forgets that `proto` is text and `sbytes` is an integer). The next notebooks just do
# `pd.read_parquet("data/processed/train_clean.parquet")`.
#
# We also write `results/cleaning_report.json`, a record of exactly what changed, for the report's
# methodology chapter.

# %%
out = Path("data/processed")
out.mkdir(parents=True, exist_ok=True)
train.to_parquet(out / "train_clean.parquet", index=False)
train_dedup.to_parquet(out / "train_clean_dedup.parquet", index=False)
test.to_parquet(out / "test_clean.parquet", index=False)

report = {
    "source": "UNSW-NB15 official split (Nir-J mirror, per-class counts verified)",
    "rows": {"train_raw": len(raw_train), "test_raw": len(raw_test),
             "train_clean": len(train), "train_clean_dedup": len(train_dedup),
             "test_clean": len(test)},
    "columns": {"raw": raw_train.shape[1], "clean": train.shape[1],
                "features": len(feature_cols), "dropped": ["id"]},
    "category_vocabulary_min_count": vocab.min_count,
    "category_values_kept": {c: sorted(v) for c, v in vocab.vocab_.items()},
    "fixes": ["drop id (row order leaks class)", "service '-' -> 'none'",
              "is_ftp_login binarised (had 2 and 4)", "rare/unseen categories -> 'other' (fit on train)",
              "exact duplicates removed in train_clean_dedup only; test untouched"],
    "test_rows_also_in_train": int(in_train.sum()),
}
Path("results").mkdir(exist_ok=True)
Path("results/cleaning_report.json").write_text(json.dumps(report, indent=2))
for f in sorted(out.glob("*.parquet")):
    print(f"{f}  {f.stat().st_size / 1e6:.1f} MB")

# %% [markdown]
# ## Sanity check: reload and confirm

# %%
check = pd.read_parquet(out / "train_clean.parquet")
assert len(check) == len(raw_train)
assert "id" not in check.columns
assert check.isna().sum().sum() == 0
assert set(check.is_ftp_login.unique()) <= {0, 1}
print("all checks passed:", check.shape)

# %% [markdown]
# ## What we have now
# * `data/processed/train_clean.parquet`: 175,341 rows, 44 columns (42 features + 2 labels)
# * `data/processed/train_clean_dedup.parquet`: the same without exact copies
# * `data/processed/test_clean.parquet`: 82,332 rows, the sealed exam
# * `results/cleaning_report.json`: what we changed, for the report
#
# **Next (notebook 04, baselines):** train Decision Tree / Logistic Regression / Random Forest on
# both training versions and compare per-class F1 on the test set.
