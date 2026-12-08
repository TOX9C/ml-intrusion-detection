# %% [markdown]
# # 09 — Second dataset: CIC-IDS2017 (decision D2)
#
# **Why a second dataset?** Everything so far was chosen on UNSW-NB15. If our recipe only worked because
# we tuned it to that one dataset's quirks, it would fall apart on a different one. So we apply the **same
# recipe without re-tuning anything** to CIC-IDS2017, the most-cited modern IDS dataset.
#
# **Which version?** The original CIC-IDS2017 files have documented errors: broken flow extraction, wrong
# labels, and a port scan that was never labeled (Engelen et al. 2021, Lanvin et al. 2022). We use the
# **corrected version** by Engelen et al. (2021), which also marks failed attacks as "Attempted".
#
# ### What `src/cicids.py` does to the raw files
# | Step | Why |
# |---|---|
# | Read 5 day files (Monday–Friday), about 2.1M flows | Monday is all benign; attacks are spread over Tuesday–Friday |
# | Drop IPs, client port, timestamps, flow ids | They name *machines and moments*, not behaviour. A model could memorize "attacker = 172.16.0.1" |
# | Drop the ~12,000 "Attempted" rows | Failed attacks with no attack payload: they behave like benign traffic, and the dataset authors label them separately |
# | Group 14 attack labels into 8 families | Like UNSW-NB15's families (e.g. FTP- and SSH-Patator → BruteForce) |
# | Infinities → −1 | Rate columns divide by zero for very short flows |
# | **Make our own split**: 2/3 train, 1/3 test, stratified, **duplicates kept together** | CIC-IDS2017 has no official split |

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_fscore_support

from src import cicids, d2, d2_checks
from src.plots import BLUE, GRAY, ORANGE, TEXT, TEXT_2, save, use_style

use_style()
pd.set_option("display.width", 140)
train, test = cicids.load()
print(f"train: {len(train):,} flows   test: {len(test):,} flows   features: {train.shape[1] - 1}")
counts = pd.DataFrame({"train": train[cicids.TARGET].value_counts(),
                       "test": test[cicids.TARGET].value_counts()})
counts["share of all"] = ((counts.train + counts.test) / (len(train) + len(test)) * 100).round(3)
counts

# %% [markdown]
# **Even more imbalanced than UNSW-NB15:** benign is 76% of all flows, and Heartbleed has 11 flows in
# total (7 train, 4 test). With 4 test rows, one mistake moves Heartbleed's F1 by about 0.25, so its score
# is close to meaningless. We report it anyway rather than quietly dropping it.

# %% [markdown]
# ## The results

# %%
scores, preds = d2.run()
scores

# %%
y = preds["true"]
classes = sorted(y.unique())
rows = {}
for model in [c for c in preds.columns if c not in ("true", "ceiling")]:
    _, _, f, _ = precision_recall_fscore_support(y, preds[model], labels=classes, zero_division=0)
    rows[model] = f
per_class = pd.DataFrame(rows, index=classes).round(3)
per_class["test rows"] = y.value_counts().reindex(classes)
per_class

# %%
both = pd.DataFrame({
    "UNSW-NB15": {"our recipe": 0.531, "Random Forest / balanced": 0.512, "ceiling": 0.765},
    "CIC-IDS2017": {"our recipe": scores.set_index("model").macro_f1.iloc[1],
                    "Random Forest / balanced": scores.set_index("model").macro_f1.iloc[0],
                    "ceiling": scores.set_index("model").macro_f1.iloc[2]},
}).T
fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(2)
for i, (col, color) in enumerate([("Random Forest / balanced", GRAY), ("our recipe", BLUE),
                                  ("ceiling", "#c9dcf3")]):
    ax.bar(x + (i - 1) * 0.26, both[col], width=0.25, color=color, label=col)
    for xi, v in zip(x, both[col]):
        ax.text(xi + (i - 1) * 0.26, v + 0.015, f"{v:.3f}", ha="center", fontsize=8, color=TEXT_2)
ax.set_xticks(x, both.index)
ax.set_ylim(0, 1.12)
ax.set_ylabel("multi-class macro-F1 (test)")
ax.set_title("Same recipe, two datasets")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
save(fig, "18_two_datasets")

# %% [markdown]
# **The same recipe that scored 0.531 on UNSW-NB15 scores 0.996 on CIC-IDS2017.** The Random Forest
# baseline gets 0.985. Nearly every class is perfect. The only misses are 2 of 35 web attacks for our
# recipe, and for the baseline also 2 of 12 Infiltration flows.
#
# **Why so different?** Look at the ceiling. On CIC-IDS2017 it's **1.0**: no two identical flows carry
# different labels. UNSW-NB15's ceiling was 0.765. Each CIC attack was produced by one tool against one
# lab server, so its flows are extremely regular and easy to tell apart. The model didn't get smarter. **The
# dataset is easier.** That's exactly why papers on CIC-IDS2017 report 99%+, and why comparing scores across
# datasets is misleading.
#
# **The recipe still beats the baseline** (0.996 vs 0.985), on the rare classes Infiltration (1.000 vs 0.909) and WebAttack (0.971 vs 0.957). So the
# choices made on UNSW-NB15 (square-root weights, XGBoost, top-30 features) transfer.

# %% [markdown]
# ## Check 1: is the destination port a giveaway?
# In a lab, each attack tool hits one fixed port (FTP-Patator → port 21, SSH-Patator → 22, web attacks →
# 80). A model could learn "port 22 + many short flows = SSH brute force" without understanding much else.
# So we retrain without `Dst Port`.

# %%
checks = d2_checks.run()
pd.DataFrame({"with Dst Port": scores.set_index("model").iloc[1][["accuracy", "macro_f1"]],
              "without Dst Port": pd.Series(checks["no_port"])[["accuracy", "macro_f1"]]})

# %% [markdown]
# **Without the destination port, macro-F1 drops from 0.996 to 0.992.** That's a tiny drop. The port helps,
# but the model doesn't depend on it: packet sizes, timings and flags identify the attacks on their own.

# %% [markdown]
# ## Check 2: the zero-day test
# A real attacker won't use exactly the tools in our training data. To simulate a **never-seen attack**,
# we train the model **without one attack family**, then show it that family's test flows. It can't name
# the attack correctly, since it has never heard of it. The question is: **does it at least raise an alarm**,
# meaning any label other than Benign?

# %%
zero = pd.DataFrame(checks["zero_day"]).T
zero["labels given"] = zero.labels_given.apply(
    lambda d: ", ".join(f"{k} {v:,}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])))
zero[["test_rows", "share_flagged_as_attack", "labels given"]]

# %%
fig, ax = plt.subplots(figsize=(8, 3.4))
fam = list(zero.index)
shares = zero.share_flagged_as_attack.astype(float).to_numpy() * 100
ax.barh(fam[::-1], shares[::-1], color=[BLUE if s >= 50 else ORANGE for s in shares[::-1]], height=0.55)
for i, s in enumerate(shares[::-1]):
    ax.text(s + 1, i, f"{s:.1f}%", va="center", fontsize=9, color=TEXT)
ax.set_xlim(0, 110)
ax.set_xlabel("% of the hidden family's flows that still raised an alarm")
ax.set_title("Zero-day test: attacks the model never saw during training")
save(fig, "19_zero_day")

# %% [markdown]
# **This is the most important result on CIC-IDS2017.** The model that scored 0.996 is nearly **blind** to
# attack families it never saw:
# * **PortScan, BruteForce and Bot:** essentially 0% raise an alarm. The model calls them Benign.
# * **DDoS:** 35% raise an alarm, almost all labeled **DoS**, the closest family it knows. A distributed flood
#   looks like a single-source flood.
#
# **Why?** A supervised model learns "these 7 specific attack patterns vs everything else". Everything else
# includes Benign, so an unfamiliar pattern lands in the biggest box. The model learned *the attacks in the
# training data*, not *what makes traffic malicious*.
#
# **What it means:**
# 1. A 0.996 score says the model recognizes **known** attacks almost perfectly. It says nothing about new ones.
# 2. Real attackers vary their tools, so a deployed IDS needs a second component that learns *normal* traffic and
#    flags anything unusual: **anomaly detection**. This experiment is the evidence for our future-work section.
#
# ## Summary
#
# | | UNSW-NB15 | CIC-IDS2017 (corrected) |
# |---|---|---|
# | Our recipe, macro-F1 | 0.531 | **0.996** |
# | Random Forest baseline | 0.512 | 0.985 |
# | Ceiling (perfect model) | 0.765 | 1.000 |
# | Without the shortcut feature | TTL: about −0.01 | Port: −0.005 |
# | Unseen attack family raises an alarm | — | 0–35% |
#
# **Conclusions:**
# 1. The recipe transfers and still beats the baseline, so it wasn't tuned to one dataset's quirks.
# 2. The huge score gap between the datasets comes from **the data** (ceiling 0.77 vs 1.0), not the model.
# 3. Near-perfect scores on known attacks don't carry over to unknown ones. **Supervised detection needs an
#    anomaly detector beside it.**
