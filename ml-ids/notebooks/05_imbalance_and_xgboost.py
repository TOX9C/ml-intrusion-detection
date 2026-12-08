# %% [markdown]
# # 05 — Rare classes and XGBoost (decision D10)
#
# **The question:** in notebook 04, `class_weight="balanced"` made the Random Forest call far too
# many flows "Backdoor" (precision 0.05). Is there a better way to handle the rare classes?
#
# > **Before you scroll:** write your guess in `learn/08-decisions.md`, card D10.
# > Which option wins on macro-F1? Does "none" get higher or lower *accuracy* than "balanced"?
#
# ### The four options we test
# | Option | What it does | Expected trade-off |
# |---|---|---|
# | **none** | every training row counts the same | big classes win; rare classes get ignored |
# | **balanced** | a mistake costs 1 ÷ (the class's share of rows), so a Worms mistake costs ~300× a Generic one | rare classes found, but over-guessed |
# | **sqrt** | halfway: the square root of the balanced weights (Worms ~17× Generic) | hopefully the best of both |
# | **smote** | no weights, but invent synthetic rows for rare classes until each has 10,000 (training only) | more examples to learn from, but invented ones |
#
# ...with two models: **Random Forest** (200 trees voting) and **XGBoost** (trees built one after
# another, each fixing the previous ones' mistakes). That's **8 settings**.
#
# ### How we pick the winner without cheating
# If we tried 8 settings and kept whichever scored best **on the test set**, the test set would have
# helped choose the model. That's a quiet form of leakage: the score would be optimistic.
#
# So the winner is chosen by **cross-validation on the training data**:
# 1. cut the training data into 3 parts (*folds*);
# 2. train on 2 parts, score on the 3rd; repeat so each part is the quiz once;
# 3. average the 3 macro-F1 scores.
#
# Two details make the folds fair:
# * **stratified:** each fold keeps every class's share (Worms appears in all 3);
# * **grouped:** identical rows always land in the same fold. 39% of training rows are duplicates;
#   without this, a row could be studied and quizzed at the same time.
#
# The test set is then used **once per setting**, only to report, never to choose.

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from src import d10
from src.evaluate import evaluate, per_class_f1
from src.models import build_model, split_xy
from src.plots import BLUE, GRAY, ORANGE, TEXT, TEXT_2, save, use_style

use_style()
pd.set_option("display.width", 140)

# Trains 8 settings x (3 folds + 1 final) = 32 models the first time (~10 min), then reads the cache.
scores, preds = d10.run()
y_test = preds["true"]
scores["setting"] = scores.model + " / " + scores.weighting
scores.set_index("setting")[["cv_macro_f1", "cv_spread", "test_accuracy", "test_macro_f1",
                             "test_weighted_f1", "seconds"]]

# %% [markdown]
# **How to read this table**
# * `cv_macro_f1`: average macro-F1 over the 3 training folds. **This column picks the winner.**
# * `cv_spread`: best fold minus worst fold. A small spread means the score is stable, not luck.
# * `test_...`: the official test set, for reporting.
#
# **What the table says**
# * **XGBoost beats Random Forest for every option** on cross-validation.
# * **Inside each model, the order of the options is identical:** sqrt > balanced > smote > none.
#   Two different models agreeing on the order is good evidence that the order is real, not luck.
# * The spread between folds is 0.006–0.020. The gap between "none" and the best option is
#   0.05–0.07, much bigger than the spread, so that gap is real. The gap between sqrt and balanced
#   (0.014–0.020) is about the size of the spread. It's a consistent edge, but a small one.

# %%
winner = scores.sort_values("cv_macro_f1", ascending=False).iloc[0]
print(f"Winner by cross-validation: {winner.setting}  (cv macro-F1 {winner.cv_macro_f1:.3f})")
print(f"Its test macro-F1: {winner.test_macro_f1:.3f}   "
      f"(notebook 04 Random Forest / balanced: 0.512)")

# %%
order = scores.sort_values("cv_macro_f1").setting
s = scores.set_index("setting").loc[order]
fig, ax = plt.subplots(figsize=(8, 4.6))
y = np.arange(len(s))
ax.barh(y + 0.2, s.cv_macro_f1, height=0.38, color=BLUE, label="cross-validation (training data)")
ax.barh(y - 0.2, s.test_macro_f1, height=0.38, color=GRAY, label="official test set")
for yi, (cv, te) in enumerate(zip(s.cv_macro_f1, s.test_macro_f1)):
    ax.text(cv + 0.005, yi + 0.2, f"{cv:.3f}", va="center", fontsize=8, color=TEXT)
    ax.text(te + 0.005, yi - 0.2, f"{te:.3f}", va="center", fontsize=8, color=TEXT_2)
ax.set_yticks(y, order)
ax.set_xlim(0, max(s.cv_macro_f1.max(), s.test_macro_f1.max()) + 0.08)
ax.set_xlabel("macro-F1")
ax.set_title("8 ways to handle rare classes, ranked by cross-validation")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
save(fig, "08_imbalance_experiment")

# %% [markdown]
# **Why is every blue bar about 0.1 higher than its gray bar?**
# Cross-validation quizzes the model on training rows, and the test set was sampled differently
# (Normal is 32% of train but 45% of test, notebook 01). Quizzing on familiar-looking data always
# scores higher. That's expected, and it's exactly why the **reported** number is the test score.
#
# **Does the ranking survive on the test set?** Mostly. The CV winner, `xgboost / sqrt`, is also the
# best on the test set (0.525). There's one disagreement: for Random Forest, CV prefers sqrt
# (0.621 vs 0.607) while the test set prefers balanced (0.512 vs 0.505). A test difference under 0.01
# can come from a few flows. Worms has only 44 test rows, and 5 Worms flows moving can shift macro-F1
# by about 0.01. We **stick to the rule we set before running** (CV chooses). Switching now, because the
# test set says so, would be choosing by the test set.
#
# **Improvement over notebook 04:** 0.512 → **0.525** test macro-F1. Small and honest.

# %% [markdown]
# ## Answering the homework: accuracy vs macro-F1 for each option

# %%
scores.pivot(index="weighting", columns="model", values=["test_accuracy", "test_macro_f1"]).loc[
    ["none", "sqrt", "balanced", "smote"]]

# %% [markdown]
# **Homework answer: "none" has the HIGHEST accuracy (0.75–0.76) and "balanced" the LOWEST (about 0.70).**
# Did you guess that?
#
# Why: without weights, the model's main goal is getting the most rows right, and Normal is
# 37,000 of the 82,332 test rows. So it gets Normal right (Normal F1 0.85 vs 0.77) and accuracy follows.
# Weights move effort from Normal to the rare classes. Accuracy drops, and rare-class detection
# (macro-F1) rises. **sqrt** sits in between on both, which is what "halfway" means.
#
# A surprise: **XGBoost with no weights (0.512) is as good as Random Forest with balanced weights**.
# XGBoost builds each new tree to fix the rows the previous trees got wrong. Rare-class rows are
# often the wrong ones, so boosting already pays extra attention to them, a bit like built-in weighting.

# %% [markdown]
# ## Did the Backdoor problem go away?
# In notebook 04, DoS and Analysis flows were mostly called "Backdoor". Here are precision and recall
# for those three classes under every setting.

# %%
TRIO = ["Backdoor", "DoS", "Analysis"]
rows = []
for setting in scores.setting:
    p, r, f, _ = precision_recall_fscore_support(y_test, preds[setting], labels=TRIO, zero_division=0)
    for cls, pi, ri, fi in zip(TRIO, p, r, f):
        rows.append({"setting": setting, "class": cls, "precision": pi, "recall": ri, "f1": fi})
trio = pd.DataFrame(rows).pivot(index="setting", columns="class").round(2)
trio

# %% [markdown]
# **Partly.** With `balanced`, both models catch Backdoor well (recall 0.52–0.57) but almost every
# "Backdoor!" alarm is wrong (precision 0.05). With **sqrt**, the model stops over-guessing Backdoor
# (recall 0.19), and the flows it used to throw into Backdoor go back where they belong:
# * **DoS** F1: 0.25 → **0.35** (XGBoost sqrt vs notebook 04)
# * **Analysis** F1: 0.01 → **0.12**
# * **Backdoor** F1: 0.09 → 0.05 (the price)
#
# So we traded a little on the tiniest class (583 test rows) for clear gains on two bigger ones.
#
# **The honest limit:** Backdoor precision **never goes above 0.06 in any of the 8 settings**.
# Whatever we do, most flows called "Backdoor" aren't Backdoor. Many DoS, Analysis and Backdoor flows
# have *identical* features (notebook 02 found 17% contradictory rows), and no weighting can separate
# identical rows. Weighting only decides **which class gets the blame**.
#
# **SMOTE didn't help.** It was worse than sqrt and balanced in both models, which matches the
# research we cited for D7 (resampling usually hurts). Synthetic rows are made *between* real rare rows.
# When those rows sit in regions that overlap with other classes, the new rows overlap too.

# %% [markdown]
# ## Per class: what each option changes

# %%
per_class = pd.DataFrame({s: per_class_f1(y_test, preds[s]) for s in scores.setting})
per_class = per_class.loc[per_class.mean(axis=1).sort_values(ascending=False).index]
per_class

# %%
show = ["forest / balanced", "forest / none", winner.setting]
show = list(dict.fromkeys(show))  # drop the repeat if the winner is one of the first two
colors = {show[0]: GRAY, show[1]: ORANGE, show[-1]: BLUE}
fig, ax = plt.subplots(figsize=(8, 4.8))
classes = per_class.index[::-1]
for setting in show:
    ax.scatter(per_class.loc[classes, setting], range(len(classes)), s=46,
               color=colors[setting], label=setting, zorder=3)
ax.set_yticks(range(len(classes)), classes)
ax.set_xlim(0, 1.02)
ax.set_xlabel("F1 on the test set")
ax.set_title("Per-class F1: notebook 04's setup vs no weights vs the winner")
ax.legend(loc="lower right")
save(fig, "09_per_class_f1_imbalance")

# %% [markdown]
# **What moves and what doesn't**
# * **Big, distinctive classes don't care** (Generic, Reconnaissance, Exploits): weighting barely
#   changes them.
# * **Normal:** none 0.85 > winner 0.81 > balanced 0.77. Less weighting means fewer normal flows
#   flagged as attacks, so fewer false alarms.
# * **Worms:** balanced 0.68 > winner 0.58 > none 0.25 (Random Forest). Weighting is what rescues
#   Worms. sqrt keeps most of that rescue. With 44 test rows, 0.1 of F1 is only a handful of flows.
# * **DoS and Analysis:** clearly best with the winner (orange and gray dots far left).
# * **No option wins every class.** That's a real trade-off. Macro-F1 is how we decided in advance
#   to weigh it (D5).

# %% [markdown]
# ## The winner's confusion matrix

# %%
order = ["Normal", "Generic", "Exploits", "Fuzzers", "DoS", "Reconnaissance",
         "Analysis", "Backdoor", "Shellcode", "Worms"]
cm = confusion_matrix(y_test, preds[winner.setting], labels=order, normalize="true") * 100
fig, ax = plt.subplots(figsize=(7.4, 6.2))
ax.imshow(cm, cmap="Blues", vmin=0, vmax=100)
ax.grid(False)
ax.set_xticks(range(len(order)), order, rotation=45, ha="right")
ax.set_yticks(range(len(order)), order)
for i in range(len(order)):
    for j in range(len(order)):
        if cm[i, j] >= 0.5:
            ax.text(j, i, f"{cm[i, j]:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if cm[i, j] > 55 else TEXT)
ax.set_xlabel("predicted class")
ax.set_ylabel("true class")
ax.set_title(f"{winner.setting}: confusion matrix (% of each true class)")
save(fig, "10_confusion_matrix_winner")

# %% [markdown]
# **Compared with notebook 04's confusion matrix:**
# * DoS → Backdoor: 58% → **36%**. DoS correct: 18% → **33%**.
# * Analysis correct: 2% → **27%**.
# * **But DoS, Analysis and Backdoor still blend into each other as a block** (Backdoor → DoS 38%,
#   Backdoor → Analysis 32%). The model knows "it's one of these three", not which. That's the data's
#   limit, not the model's.
# * Normal → Fuzzers: 30% → **26%**, still our main source of false alarms.
# * Worms → Exploits 39%: worms *spread by using exploits*, so their flows look like exploits.
# * Shellcode: 92% caught.

# %% [markdown]
# ## The winner on the binary task (normal vs attack)

# %%
train = pd.read_parquet("data/processed/train_clean.parquet")
test = pd.read_parquet("data/processed/test_clean.parquet")
Xb, yb = split_xy(train, "label")
Xb_test, yb_test = split_xy(test, "label")
binary = {}
for setting in ["forest / balanced", winner.setting]:
    model, weighting = setting.split(" / ")
    pred = build_model(model, weighting, y=yb).fit(Xb, yb).predict(Xb_test)
    binary[setting] = evaluate(yb_test, pred)
pd.DataFrame(binary).T

# %% [markdown]
# **Binary:** the winner scores 0.881 macro-F1 vs 0.889 for notebook 04's Random Forest. That's no
# real change. Binary has two big classes (45% / 55% of test), so rare-class handling hardly matters
# there. We chose the winner for the **multi-class** task. We didn't run cross-validation for binary, so
# we **don't claim a binary winner**, and we report both.
#
# ## Summary
#
# | | Notebook 04 (Random Forest / balanced) | **Notebook 05 winner (XGBoost / sqrt)** |
# |---|---|---|
# | Multi-class macro-F1 (test) | 0.512 | **0.525** |
# | Multi-class accuracy (test) | 0.695 | 0.728 |
# | DoS F1 / Analysis F1 | 0.25 / 0.01 | **0.35 / 0.12** |
# | Backdoor precision | 0.05 | 0.03 (still the weak spot) |
# | How it was chosen | the only setting tried | **cross-validation on training data**, 8 settings |
#
# **Decision D10:** XGBoost with square-root class weights is our main multi-class model.
#
# **What we learned (say these in the meeting):**
# 1. **Accuracy and macro-F1 pull in opposite directions** when you handle imbalance. The option with the
#    best accuracy ("none") is the worst at rare attacks.
# 2. **Weighting fully ("balanced") overshoots.** It makes the model cry "Backdoor!". Halfway works better.
# 3. **SMOTE didn't help** on this data, matching the literature.
# 4. **The DoS / Analysis / Backdoor block is a data limit.** Identical rows can't be separated by any
#    model, so the remaining error there is not fixable by tuning.
# 5. We chose the model **without looking at the test set**, using cross-validation with duplicate-aware folds.
#
# **Next:** measure exactly how much error is impossible (identical rows with different labels),
# feature selection (D8), and tuning XGBoost's own settings with the same cross-validation.
