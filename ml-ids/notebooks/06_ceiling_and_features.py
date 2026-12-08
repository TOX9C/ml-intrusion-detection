# %% [markdown]
# # 06 — The ceiling, and how many features we need (decision D8)
#
# Two questions:
# * **Part A, the ceiling:** some rows have identical numbers but different labels. No model can
#   get all of them right. So what is the **best score any model could possibly reach**, and how
#   far are we from it, class by class?
# * **Part B, feature selection (D8):** do we need all 42 features, or do 10–20 well-chosen ones
#   work as well? And when we shrink the list, does the model start leaning on the TTL shortcut?

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import d8, d10
from src.evaluate import best_possible_predictions, evaluate, per_class_f1
from src.features import build_selected_model
from src.models import split_xy
from src.plots import BLUE, GRAY, ORANGE, TEXT, TEXT_2, save, use_style

use_style()
pd.set_option("display.width", 140)
test = pd.read_parquet("data/processed/test_clean.parquet")
X_test, y_test = split_xy(test, "attack_cat")

# %% [markdown]
# ## Part A — The ceiling
#
# **The idea.** Group the test rows that have *exactly the same* 42 numbers. Inside a group, a model
# sees the same input, so it must give the same answer to all of them. The best it can do is pick the
# group's most common label. Every other row in that group is an **unavoidable mistake**.
#
# Doing that for every group gives the **ceiling**: the score of a perfect model on these features.
# (It "peeks" at the test answers to find each group's majority, so it's a yardstick, not a model.)

# %%
best = best_possible_predictions(X_test, y_test)
unavoidable = best != y_test
print(f"Unavoidable mistakes on the test set: {unavoidable.sum():,} of {len(y_test):,} rows "
      f"({unavoidable.mean():.1%})")
pd.DataFrame({"ceiling (perfect model)": evaluate(y_test, best),
              "our model (notebook 05 winner)": evaluate(y_test, d10.run()[1]["xgboost / sqrt"])})

# %% [markdown]
# **Even a perfect model would score macro-F1 0.765, not 1.0.** 6.4% of test rows are identical
# to rows of another class. Our 0.525 is not "52.5% of perfect". It's 0.525 out of a possible 0.765.

# %%
ours = per_class_f1(y_test, d10.run()[1]["xgboost / sqrt"])
ceiling = per_class_f1(y_test, best)
gap = pd.DataFrame({"ceiling": ceiling, "ours": ours, "room left": (ceiling - ours).round(3)})
gap = gap.sort_values("room left", ascending=False)
gap

# %%
fig, ax = plt.subplots(figsize=(8, 4.8))
classes = gap.index[::-1]
yy = np.arange(len(classes))
ax.hlines(yy, gap.loc[classes, "ours"], gap.loc[classes, "ceiling"], color="#d0d0d0", lw=3, zorder=1)
ax.scatter(gap.loc[classes, "ceiling"], yy, s=50, color=GRAY, label="ceiling (perfect model)", zorder=3)
ax.scatter(gap.loc[classes, "ours"], yy, s=50, color=BLUE, label="our model", zorder=3)
ax.set_yticks(yy, classes)
ax.set_xlim(0, 1.05)
ax.set_xlabel("F1 on the test set")
ax.set_title("How far each class is from the best possible score")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
save(fig, "11_ceiling_per_class")

# %% [markdown]
# **The chart changes where we should spend effort:**
# * **Analysis (ceiling 0.16) and Backdoor (ceiling 0.19)** are impossible classes. Most of their
#   rows are identical to rows of other classes, mainly Exploits and DoS. Our Analysis score (0.12) is
#   already close to its ceiling. No model or tuning can fix these two on this dataset.
# * **DoS (ceiling 0.68):** thousands of DoS and Exploits rows are identical to each other, which caps
#   it at 0.68. But we're at 0.35, so there's still real room.
# * **Shellcode, Fuzzers and Worms have the most room left** (0.41–0.58 of F1), then DoS and Normal.
#   Their errors are **learnable**. In particular, **Normal → Fuzzers is NOT an identical-rows problem** (only
#   5 normal test rows are unavoidable). Lesson 7 guessed that some of that error was unavoidable.
#   This check shows it isn't. Better models or features can still reduce those false alarms.
#
# **What to say in the meeting:** "Our macro-F1 is 0.525. A perfect model on these features would
# reach 0.765, because 6.4% of test rows are identical to rows of a different class. The remaining gap
# is concentrated in Shellcode, Fuzzers, Worms, DoS and Normal. That's where future work should go."

# %% [markdown]
# ## Part B — Feature selection (D8)
#
# **Why fewer features?** The model trains faster, it's easier to explain ("it looks at these 10
# things"), and there's less chance of quietly relying on a lab giveaway.
#
# **The candidates** (all use the notebook 05 winner, XGBoost + square-root weights):
# | Set | How it's made |
# |---|---|
# | all | all 42 features |
# | decorrelated | for every pair of columns that are >95% correlated (near-copies), drop one |
# | top30 / top20 / top10 | a quick Random Forest ranks the features by importance; keep the top k |
#
# Each one is also run **without the 3 TTL features** (`sttl`, `dttl`, `ct_state_ttl`), the lab
# shortcut from notebooks 02 and 04, so we can see whether a small model depends on it.
#
# **Fair method (same as D10):**
# * The selection step is **inside the pipeline**: on every cross-validation fold it ranks
#   features using only that fold's training part.
# * **The rule, fixed before running:** choose the **smallest** set whose cross-validation
#   macro-F1 is within **0.01** of the best one.
#
# > **A mistake we caught in our own first run.** We first grouped the folds by rows that are
# > identical in all 42 columns. But a model that sees only 10 columns treats many more rows as
# > identical. Rows that differed only in the *dropped* columns were landing in both the study part
# > and the quiz part of a fold. That flattered the small sets: top10 scored 0.637 that way and
# > 0.594 when grouped fairly. Now every set uses the same, stricter folds: rows identical in the
# > top-10 columns always stay together.

# %%
scores, kept = d8.run()
scores["set"] = scores.feature_set + np.where(scores.ttl == "without", " (no TTL)", "")
scores.set_index("set")[["n_features", "cv_macro_f1", "cv_spread", "test_macro_f1",
                         "test_accuracy", "seconds"]]

# %%
with_ttl = scores[scores.ttl == "with"].set_index("feature_set")
best_cv = with_ttl.cv_macro_f1.max()
eligible = with_ttl[with_ttl.cv_macro_f1 >= best_cv - 0.01]
chosen = eligible.sort_values("n_features").index[0]
print(f"best CV macro-F1: {best_cv:.3f}")
print(f"sets within 0.01 of it: {list(eligible.index)}")
print(f"rule picks the smallest: {chosen} ({with_ttl.loc[chosen, 'n_features']} features)")

# %%
order = ["all", "decorrelated", "top30", "top20", "top10"]
pivot = scores.pivot(index="feature_set", columns="ttl", values="cv_macro_f1").loc[order]
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(order))
ax.bar(x - 0.2, pivot["with"], width=0.38, color=BLUE, label="with TTL features")
ax.bar(x + 0.2, pivot["without"], width=0.38, color=ORANGE, label="without TTL features")
for xi, (a, b) in enumerate(zip(pivot["with"], pivot["without"])):
    ax.text(xi - 0.2, a + 0.006, f"{a:.3f}", ha="center", fontsize=8, color=TEXT)
    ax.text(xi + 0.2, b + 0.006, f"{b:.3f}", ha="center", fontsize=8, color=TEXT_2)
labels = [f"{s}\n({int(with_ttl.loc[s, 'n_features'])} features)" for s in order]
ax.set_xticks(x, labels)
ax.set_ylim(0.4, max(pivot.max()) + 0.05)
ax.set_ylabel("cross-validation macro-F1")
ax.set_title("Fewer features: how much do we lose, and how much does TTL matter?")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
save(fig, "12_feature_selection")

# %% [markdown]
# **The rule picks top30.** It scores 0.628 on cross-validation, the same as all 42 features
# (0.628), using 12 fewer features. **top20 just misses** (0.617, 0.011 below the best). That's
# close, but the rule was fixed before we ran anything, and we keep it.
#
# > Notice the test set would have chosen differently: top20 scores the highest *test* macro-F1
# > (0.554). That's exactly the temptation the rule protects us from. Choosing top20 *because* of
# > its test score would make 0.554 an optimistic number.
#
# **What each result teaches:**
# * **Removing near-copies ("decorrelated") is the worst option** (0.611). Two columns can be 95%
#   correlated overall and still differ in the few cases that matter. For example, packets and bytes
#   usually rise together, but an attack with few huge packets breaks the pattern. Trees can use that
#   difference. Correlation alone is not a good reason to drop a column.
# * **Going from 42 to 30 features costs nothing.** 12 features carried no extra information.
# * **Below 20 the score starts to drop:** 0.617 at 20, 0.599 at 10.
# * **The TTL check:** without the TTL features every set loses only 0.010–0.017. That's a small loss,
#   so no set *depends* on the shortcut. Smaller sets lean on it a bit more (top10 loses 0.017, all
#   loses 0.011): with fewer columns, the shortcut is a bigger share of what's left.

# %% [markdown]
# ## What the chosen model looks at

# %%
train = pd.read_parquet("data/processed/train_clean.parquet")
X, y = split_xy(train, "attack_cat")
final = build_selected_model(chosen, y=y).fit(X, y)
names = kept[chosen]
importance = pd.Series(final.named_steps["clf"].model_.feature_importances_, index=names)
importance = importance.sort_values(ascending=False)

PLAIN = {
    "sttl": "TTL of the starter's packets (lab giveaway)",
    "dttl": "TTL of the answering side's packets",
    "ct_state_ttl": "connection state combined with TTL range",
    "service": "application: http, dns, ftp ...",
    "sbytes": "bytes sent by the starter",
    "dbytes": "bytes sent back",
    "smean": "average packet size sent by the starter",
    "dmean": "average packet size sent back",
    "ct_srv_src": "recent connections: same service + same source",
    "ct_srv_dst": "recent connections: same service + same destination",
    "ct_dst_src_ltm": "recent connections: same source + same destination",
    "ct_src_dport_ltm": "recent connections: same source + same destination port",
    "ct_dst_sport_ltm": "recent connections: same destination + same source port",
    "ct_dst_ltm": "recent connections: same destination",
    "ct_src_ltm": "recent connections: same source",
    "dur": "how long the conversation lasted",
    "rate": "packets per second",
    "sload": "bits per second sent by the starter",
    "dload": "bits per second sent back",
    "sinpkt": "time between the starter's packets",
    "tcprtt": "TCP handshake round-trip time",
    "synack": "time from SYN to SYN-ACK",
    "ackdat": "time from SYN-ACK to ACK",
    "proto": "transport protocol: tcp, udp ...",
    "spkts": "packets sent by the starter",
    "dpkts": "packets sent back",
    "sloss": "starter's packets re-sent or dropped",
    "dloss": "answering side's packets re-sent or dropped",
    "dinpkt": "time between the answering side's packets",
    "sjit": "jitter (timing wobble) of the starter's packets",
    "djit": "jitter of the answering side's packets",
}
top = importance.head(15)[::-1]
fig, ax = plt.subplots(figsize=(8, 0.42 * len(top) + 1))
colors = [ORANGE if n in ("sttl", "dttl", "ct_state_ttl") else BLUE for n in top.index]
ax.barh([f"{n}  ·  {PLAIN[n]}" if n in PLAIN else n for n in top.index], top.values, color=colors, height=0.6)
ax.set_xlabel("share of the model's decisions (XGBoost importance)")
ax.set_title(f"What the {chosen} model relies on (orange = TTL features)")
save(fig, "13_feature_importance")
importance.round(3)

# %% [markdown]
# **How to read this:** importance is the share of the model's decision-making that used each
# feature.
# 1. **The three TTL features carry about 41% of the decisions** (`sttl` alone 34%). Yet removing
#    them costs only about 0.01 of macro-F1. How can both be true? **The information is also elsewhere.**
#    When TTL is available, the model uses it because it's the quickest signal. When it's gone, the
#    connection counts, the service and the byte sizes give almost the same answer. So TTL is a
#    *convenient* signal, not a *necessary* one.
# 2. **Next come behaviour features:** `ct_dst_sport_ltm` (17%) and other `ct_...` counts of how many
#    *recent* connections shared the same source, destination, port or service, plus `service` (12%).
#    Attacks are recognized by **behaviour across many connections** (scans hit many ports, floods
#    repeat the same service), not only by one strange flow.
# 3. **Honest limitation for the report:** a model this keen on TTL might behave differently on a real
#    network, where TTL values come from many different systems. The CIC-IDS2017 comparison (D2)
#    will test the approach on different traffic.
#
# ## Summary
#
# | Question | Answer |
# |---|---|
# | Best possible macro-F1 on these features (ceiling) | **0.765** (6.4% of test rows can't be separated) |
# | Our model (notebook 05) | 0.525 |
# | Classes with almost no room | Analysis (ceiling 0.16), Backdoor (0.19) |
# | Classes with the most room | Shellcode, Fuzzers, Worms, then DoS and Normal |
# | **D8: features to use** | **top 30** (same CV score as all 42; rule: smallest within 0.01) |
# | Does the model cheat with TTL? | It *uses* TTL a lot (41% of decisions) but doesn't *need* it: removing TTL costs 0.010–0.017 at every size |
# | Test macro-F1 of the final pipeline (XGBoost + sqrt + top30) | **0.535** |
#
# **Next:** tune XGBoost's own settings (tree depth, learning rate, number of trees) with the same
# cross-validation, then the CIC-IDS2017 comparison (D2).
