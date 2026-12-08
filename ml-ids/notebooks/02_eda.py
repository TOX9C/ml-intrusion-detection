# %% [markdown]
# # 02 — Exploratory Data Analysis (EDA): what is wrong with this data?
#
# **EDA** = looking at the data carefully *before* modelling. The rule from START-HERE: never train a
# model on data you haven't looked at. In this notebook we found **six things** worth knowing.
# Each one turns into a cleaning decision (notebook 03) or a slide for the supervisor.
#
# | # | Finding | Why it matters |
# |---|---|---|
# | 1 | Classes are extremely uneven | accuracy will lie; we use macro-F1 |
# | 2 | **39% of training rows are exact duplicates** | the model "studies" some rows 10× |
# | 3 | **Identical rows with different labels** | some mistakes are impossible to avoid |
# | 4 | One feature (`sttl`) almost gives away the answer | the model may cheat ("shortcut learning") |
# | 5 | Some numbers are extremely skewed | matters for some models, not for trees |
# | 6 | Small format problems (BOM, `-`, bad 0/1 column, unseen categories) | easy fixes |
#
# Every chart is saved to `figures/` so it can go straight into the slides.

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data import load_split
from src.plots import BLUE, GRAY, ORANGE, TEXT_2, save, use_style

use_style()
train = load_split("train")
test = load_split("test")
FEATURES = [c for c in train.columns if c not in ("id", "label", "attack_cat")]
print(f"{len(FEATURES)} features; train {len(train):,} rows; test {len(test):,} rows")

# %% [markdown]
# ## Basic health check
# First, the boring-but-necessary checks: missing values, infinite numbers, and whether the two
# label columns agree with each other (`label = 0` should mean exactly `attack_cat = Normal`).

# %%
numeric = train[FEATURES].select_dtypes("number")
print("missing values (train, test):", int(train.isna().sum().sum()), int(test.isna().sum().sum()))
print("infinite values (train):     ", int(np.isinf(numeric).sum().sum()))
print("negative values (train):     ", int((numeric < 0).sum().sum()))
for name, df in (("train", train), ("test", test)):
    agree = ((df.label == 0) == (df.attack_cat == "Normal")).all()
    print(f"label agrees with attack_cat ({name}):", agree)

# %% [markdown]
# **Good news:** zero missing values, zero infinities, no negative numbers, labels consistent.
# Unlike CIC-IDS2017 (which has `Infinity` values and broken label spellings), the *format* of
# UNSW-NB15 is clean. The problems are in the *content*, as the next sections show.
#
# ---
# ## Finding 1 — Classes are extremely uneven
#
# The chart uses a **log scale** (each gridline is 10× the previous one). Without it, Worms (130 rows)
# would be invisible next to Normal (56,000).

# %%
order = train.attack_cat.value_counts().index
tr_counts = train.attack_cat.value_counts().reindex(order)
te_counts = test.attack_cat.value_counts().reindex(order)

fig, ax = plt.subplots(figsize=(8, 4.6))
y = np.arange(len(order))
ax.barh(y - 0.2, tr_counts, height=0.38, color=BLUE, label="train (175,341 rows)")
ax.barh(y + 0.2, te_counts, height=0.38, color=ORANGE, label="test (82,332 rows)")
ax.set_xscale("log")
ax.set_yticks(y, order)
ax.invert_yaxis()
for yi, v in zip(y, tr_counts):
    ax.text(v * 1.08, yi - 0.2, f"{v:,}", va="center", fontsize=8, color=TEXT_2)
ax.set_xlabel("number of rows (log scale)")
ax.set_title("UNSW-NB15: rows per class — 300× gap between largest and smallest")
ax.legend(loc="lower right")
save(fig, "01_class_distribution")
plt.show()

# %% [markdown]
# **How to explain this slide:** "If our model simply ignored Worms, Shellcode, Backdoor and Analysis
# completely, it would still be right on more than 97% of training rows. So a high accuracy
# tells you nothing about the rare attacks. That's why our headline metric is **macro-F1**, which
# gives every class an equal vote, however small it is."
#
# ---
# ## Finding 2 — 39% of the training rows are exact duplicates
#
# A **duplicate** is a row that is identical to another row in every column, label included. Let's
# count them per class.

# %%
dedup = train.drop(columns="id").drop_duplicates()
dup_table = pd.DataFrame({
    "rows": train.attack_cat.value_counts(),
    "unique rows": dedup.attack_cat.value_counts(),
})
dup_table["duplicates"] = dup_table["rows"] - dup_table["unique rows"]
dup_table["% duplicate"] = (100 * dup_table["duplicates"] / dup_table["rows"]).round(1)
dup_table = dup_table.sort_values("rows", ascending=False)
print(f"total duplicates: {dup_table.duplicates.sum():,} of {len(train):,} "
      f"({100 * dup_table.duplicates.sum() / len(train):.1f}%)")
dup_table

# %%
fig, ax = plt.subplots(figsize=(8, 4.6))
y = np.arange(len(dup_table))
ax.barh(y, dup_table["rows"], color=GRAY, height=0.6, label="all rows")
ax.barh(y, dup_table["unique rows"], color=BLUE, height=0.6, label="unique rows")
ax.set_yticks(y, dup_table.index)
ax.invert_yaxis()
for yi, (_, r) in zip(y, dup_table.iterrows()):
    if r["% duplicate"] >= 30:
        ax.text(r["rows"] + 500, yi, f"{r['% duplicate']:.0f}% duplicates", va="center",
                fontsize=8, color=TEXT_2)
ax.set_xlabel("training rows")
ax.set_title("Generic: 40,000 rows, but only 4,181 are different")
ax.legend(loc="lower right")
save(fig, "02_duplicates_per_class")
plt.show()

# %% [markdown]
# ### Why this matters
# * **Generic is 90% copies.** It *looks* like the second-biggest class, but it really holds only
#   4,181 distinct examples, fewer than Reconnaissance.
# * Duplicates act like **extra weight**: when the model trains, a row that appears 50 times counts
#   50 times. The model ends up very sure about Generic and DoS, the classes with the most copies.
# * Why do they exist? Attack tools send the *same* packets over and over, so many flows come out
#   identical. That's realistic, which is why this is a **judgement call**, not an obvious error.
#
# **Decision (notebook 03):** we save two versions of the training set, *with* and *without*
# duplicates, and compare them in experiments. We never touch the test set (more on that in 03).
#
# ---
# ## Finding 3 — Identical rows with *different* labels
#
# This one is subtle. Some rows have **exactly the same 42 feature values** but a different label.
# If two rows look identical to the model and one says "DoS" and the other says "Exploits", **no
# model in the world can get both right**.

# %%
groups = train.groupby(FEATURES, dropna=False)["attack_cat"]
n_labels = groups.transform("nunique")
conflicted = train[n_labels > 1]
print(f"rows whose exact features also appear with another label: {len(conflicted):,} "
      f"({100 * len(conflicted) / len(train):.1f}% of train)")

pd.set_option("display.max_colwidth", None)  # show the full label lists
label_sets = conflicted.groupby(FEATURES, dropna=False)["attack_cat"].agg(
    lambda s: " / ".join(sorted(set(s))))
label_sets.value_counts().head(10).rename("number of distinct feature-vectors").to_frame()

# %% [markdown]
# ### Why this matters
# * About **17% of training rows** sit in these "impossible" groups. Most groups mix several
#   **attack** families (Analysis / Backdoor / DoS / Exploits / Fuzzers / Reconnaissance): the same
#   classes our first baseline did worst on (TEAM-PLAN §6: DoS F1 0.25, Backdoor 0.09, Analysis 0.01).
# * 228 groups mix **Fuzzers and Normal**, which helps explain why some Normal traffic gets flagged as
#   an attack (false alarms).
# * So the poor scores on those classes are **partly a property of the dataset, not of our model**.
#   That's a strong, honest point for the defense: *"we measured how much of the error is
#   unavoidable."*
# * Published research reports the same: Zoghi & Serpen (2021) found that UNSW-NB15's classes overlap.
#
# ---
# ## Finding 4 — `sttl` nearly gives the answer away (shortcut learning)
#
# `sttl` = "source time-to-live", a counter in every packet that depends mostly on *which operating
# system* sent it and how many routers it crossed. It says nothing about whether the traffic is
# malicious. But look at the values by class:

# %%
top_ttl = [0, 31, 62, 254]
ttl = (pd.crosstab(train.sttl.where(train.sttl.isin(top_ttl), -1), train.label, normalize="columns")
       .rename(index={-1: "other"}, columns={0: "normal", 1: "attack"}) * 100).round(1)
ttl

# %%
fig, ax = plt.subplots(figsize=(7, 3.8))
x = np.arange(len(ttl.index))
ax.bar(x - 0.2, ttl["normal"], width=0.38, color=BLUE, label="normal flows")
ax.bar(x + 0.2, ttl["attack"], width=0.38, color=ORANGE, label="attack flows")
ax.set_xticks(x, [f"sttl = {v}" for v in ttl.index])
ax.set_ylabel("% of flows")
ax.set_title("Attack flows almost all have sttl = 254 or 62: a lab artefact")
ax.legend()
save(fig, "03_sttl_shortcut")
plt.show()

# %% [markdown]
# ### Why this matters
# * In this lab, the attack generator's machines happened to send packets with TTL 254 or 62, and
#   normal machines mostly 31. A model can learn **"TTL 254 → attack"** and score highly without
#   learning anything about attacks. On a real network that rule is meaningless.
# * This is called **shortcut learning**. The feature `ct_state_ttl` is built from TTL too, so it has
#   the same problem.
# * **Decision:** we do NOT delete them now (most papers keep them, and we want comparable numbers).
#   Instead we plan an **experiment with and without the TTL features** after the meeting. If
#   accuracy drops a lot without them, we've shown how much of the "performance" was the shortcut.
#   That's exactly the kind of honesty the expert brief recommends (§7).
#
# ---
# ## Finding 5 — Very skewed numbers

# %%
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
axes[0].hist(train.sbytes, bins=60, color=BLUE)
axes[0].set_title("sbytes (raw)")
axes[0].set_yscale("log")
axes[0].set_xlabel("bytes sent by source")
axes[1].hist(np.log1p(train.sbytes), bins=60, color=BLUE)
axes[1].set_title("log(1 + sbytes)")
axes[1].set_xlabel("log of bytes sent by source")
fig.suptitle("Most flows are tiny, a few are huge", x=0.01, ha="left", fontweight="bold")
save(fig, "04_skew_sbytes")
plt.show()
print("most skewed features:", numeric.skew().abs().sort_values(ascending=False).head(6).round(0).to_dict())

# %% [markdown]
# Most flows send a few hundred bytes; a few send millions. **Tree models (Decision Tree, Random
# Forest, XGBoost) don't care**: they only ask "is it bigger than X?". **Logistic Regression does
# care**, so for it we'll apply `log(1+x)` and scaling *inside the model pipeline*, fitted on training
# data only. We don't do it in cleaning, so we never accidentally learn from the test set.
#
# ---
# ## Finding 6 — Small format problems (easy fixes)

# %%
print("columns read WITHOUT the BOM fix would start with:", repr("﻿id"))
print("service values:", train.service.value_counts().head(4).to_dict(), "...")
print("is_ftp_login values (should be 0/1):", sorted(train.is_ftp_login.unique()))
print("proto: number of different values:", train.proto.nunique(),
      "| values seen < 100 times:", int((train.proto.value_counts() < 100).sum()))
print("state values in test but never in train:", sorted(set(test.state) - set(train.state)))

# %% [markdown]
# * **BOM:** an invisible character at the very start of the file. Without `encoding="utf-8-sig"`
#   the first column would be called `﻿id`, and code looking for `id` breaks.
#   (Already handled in `src/data.py`.)
# * **`service = "-"`:** 54% of rows. It does **not** mean "missing". It means no known application
#   protocol was recognised. We rename it to `none` so nobody mistakes it for missing data.
# * **`is_ftp_login`** is documented as yes/no (0/1) but contains 2 and 4: a data error. Fix: anything
#   above 0 becomes 1.
# * **`proto`** has 133 different values; 31 of them appear fewer than 100 times. (The attack generator
#   cycled through about 100 obscure protocols, so most of them show up a few hundred times.) A model
#   can't learn much from a value it has seen 3 times. Fix: keep values seen ≥100 times in
#   *training*, group the rest as `other`.
# * **`state`** has values in the test set (`ACC`, `CLO`) that never occur in training. The same
#   `other` bucket handles them.
#
# ---
# ## Finding 7 (bonus) — Highly correlated feature pairs

# %%
corr = numeric.corr().abs()
upper = corr.where(np.triu(np.ones(corr.shape), 1).astype(bool))
pairs = upper.stack()[lambda s: s > 0.95].sort_values(ascending=False).round(3)
pairs.rename("correlation").to_frame()

# %% [markdown]
# 12 pairs of features carry nearly the same information (e.g. `sbytes` and `sloss`, `dpkts` and
# `dbytes`). This doesn't break anything, but it makes feature-importance charts confusing and
# models slower. Removing them is part of **feature selection** (step 7 in the plan), not
# cleaning, so we only record it here.
#
# ---
# ## Summary for the slides
# 1. Clean format: no missing values, no infinities, labels consistent.
# 2. Very imbalanced, so we report **macro-F1** rather than accuracy.
# 3. **39% duplicates** (Generic 90%), so we keep two training versions and compare them.
# 4. **17% of rows are "impossible"** (same features, different label), which explains the weak
#    DoS/Exploits/Analysis/Backdoor scores.
# 5. **TTL shortcut**, so we plan a with/without experiment.
#
# **Next: notebook 03 applies the fixes and saves the cleaned data.**
