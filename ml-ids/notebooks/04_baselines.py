# %% [markdown]
# # 04 — Baseline models: our first real results
#
# **Goal:** train three standard models and measure honestly how well they detect each kind of
# attack. These are **baselines**: simple reference points. Every better model we build later has
# to beat these numbers to count as progress.
#
# ### The three models (simplest → strongest)
# | Model | How it decides, in one sentence |
# |---|---|
# | **Logistic Regression** | gives every feature a weight, adds them up, and turns the total into a probability; draws *straight* boundaries |
# | **Decision Tree** | a game of 20 questions: "is `sbytes` > 500? → is `proto` = tcp? → …" until it reaches an answer |
# | **Random Forest** | 200 decision trees, each trained on a random slice of the data, voting together |
#
# All three use `class_weight="balanced"`: mistakes on rare classes (Worms) cost more than mistakes
# on common ones (Normal), so the model can't just ignore small classes.
#
# ### The experiments
# * 2 tasks: **binary** (normal vs attack) and **multi-class** (which of the 10 classes)
# * 2 training sets from notebook 03: **all rows** vs **duplicates removed**
# * 3 models → **12 experiments**, all graded on the same untouched test set
#
# ### The scores (fixed in advance, so we can't cherry-pick)
# * **Accuracy:** % of test rows predicted correctly. Easy to understand, easy to fool.
# * **F1 per class:** for one class, a balance of "when the model says X, is it right?" (precision)
#   and "of all real X, how many did it find?" (recall). 1.0 = perfect, 0 = useless.
# * **Macro-F1 (our headline):** the plain average of the per-class F1s. Worms counts as much
#   as Normal.
# * **Weighted-F1:** the average weighted by class size. Most papers report this, so we report it too, for comparison.

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

from src.evaluate import evaluate, per_class_f1
from src.models import MODEL_NAMES, build_model, split_xy
from src.plots import BLUE, GRAY, ORANGE, TEXT, TEXT_2, save, use_style

use_style()
TRAIN_SETS = {
    "all rows": pd.read_parquet("data/processed/train_clean.parquet"),
    "duplicates removed": pd.read_parquet("data/processed/train_clean_dedup.parquet"),
}
test = pd.read_parquet("data/processed/test_clean.parquet")
PRETTY = {"logreg": "Logistic Regression", "tree": "Decision Tree", "forest": "Random Forest"}
TASKS = {"label": "binary", "attack_cat": "multi-class"}
for name, df in TRAIN_SETS.items():
    print(f"train ({name}): {len(df):,} rows")
print(f"test: {len(test):,} rows")

# %% [markdown]
# ## Run the 12 experiments
#
# For each one: build the model → `.fit()` on training data → `.predict()` on the test set → score.
# The preprocessing (encoding categories, scaling numbers for Logistic Regression) is *inside* the
# model pipeline (`src/models.py`), so it only ever learns from the training data.
# This takes about 2 minutes, mostly Logistic Regression.

# %%
results, predictions = [], {}
for target, task in TASKS.items():
    X_test, y_test = split_xy(test, target)
    for train_name, train_df in TRAIN_SETS.items():
        X_train, y_train = split_xy(train_df, target)
        for model_name in MODEL_NAMES:
            start = time.time()
            model = build_model(model_name).fit(X_train, y_train)
            pred = model.predict(X_test)
            predictions[(task, train_name, model_name)] = pred
            results.append({"task": task, "training set": train_name, "model": PRETTY[model_name],
                            **evaluate(y_test, pred), "seconds": round(time.time() - start, 1)})
            print(f"{task:11s} | {train_name:18s} | {PRETTY[model_name]:19s} | done")

results = pd.DataFrame(results)
os.makedirs("results", exist_ok=True)
results.to_csv("results/baselines.csv", index=False)
results

# %% [markdown]
# ## Result 1: Binary looks good, multi-class does not
#
# Let's focus on the main training set (all rows) and compare accuracy with macro-F1.

# %%
main = results[results["training set"] == "all rows"]
main.pivot(index="model", columns="task", values=["accuracy", "macro_f1"]).round(3)

# %%
multi = main[main.task == "multi-class"].set_index("model").loc[list(PRETTY.values())]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
x = np.arange(len(multi))
ax.bar(x - 0.2, multi.accuracy, width=0.38, color=GRAY, label="accuracy")
ax.bar(x + 0.2, multi.macro_f1, width=0.38, color=BLUE, label="macro-F1 (every class counts equally)")
for xi, (acc, f1) in enumerate(zip(multi.accuracy, multi.macro_f1)):
    ax.text(xi - 0.2, acc + 0.015, f"{acc:.2f}", ha="center", fontsize=9, color=TEXT_2)
    ax.text(xi + 0.2, f1 + 0.015, f"{f1:.2f}", ha="center", fontsize=9, color=TEXT)
ax.set_xticks(x, multi.index)
ax.set_ylim(0, 1)
ax.set_title("Multi-class: accuracy hides how badly rare attacks are detected")
ax.legend(loc="upper left")
save(fig, "05_accuracy_vs_macro_f1")
plt.show()

# %% [markdown]
# **How to read this:**
# * **Binary (normal vs attack):** Random Forest gets **~89%** right, and macro-F1 is about the
#   same, because both classes are big. This part works reasonably well.
# * **Multi-class:** accuracy is ~70%, but **macro-F1 is only ~0.51**. The gap is the rare classes:
#   the model is good on big classes and bad on small ones, and accuracy hides that.
# * **Random Forest has the best macro-F1** (0.51). Interesting detail: the Decision Tree has *higher
#   accuracy* (0.72) but *lower* macro-F1 (0.49). If we ranked by accuracy we'd pick the wrong model.
#   That's exactly why we fixed macro-F1 as the headline in advance.
# * **Logistic Regression is clearly worst** (macro-F1 0.36): straight-line boundaries can't
#   separate these classes. Expected, and it's why tree models are the standard for this kind of data.
#
# ## Result 2: Which attacks does each model catch?

# %%
per_class = pd.DataFrame({
    PRETTY[m]: per_class_f1(test["attack_cat"], predictions[("multi-class", "all rows", m)])
    for m in MODEL_NAMES
})
per_class["test rows"] = test["attack_cat"].value_counts()
per_class = per_class.sort_values("Random Forest", ascending=False)
per_class.to_csv("results/baselines_per_class_f1.csv")
per_class

# %%
rf = per_class["Random Forest"].sort_values()
fig, ax = plt.subplots(figsize=(7.5, 4.4))
colors = [ORANGE if v < 0.45 else BLUE for v in rf]  # weak = F1 below 0.45
ax.barh(rf.index, rf.values, color=colors, height=0.6)
for i, v in enumerate(rf.values):
    ax.text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=9, color=TEXT_2)
ax.set_xlim(0, 1.08)
ax.set_xlabel("F1 score on the test set (1.0 = perfect)")
ax.set_title("Random Forest per class: 5 attack types are barely detected (orange)")
save(fig, "06_per_class_f1_random_forest")
plt.show()

# %% [markdown]
# **Three groups:**
# * **Detected well (F1 > 0.7):** Generic, Reconnaissance, Normal, Exploits. Big classes with clear patterns.
# * **Detected somewhat:** Worms (0.68 from only 130 training rows!).
# * **Barely detected (orange):** Shellcode, Fuzzers, DoS, Backdoor, **Analysis ≈ 0.01**.
#
# This matches notebook 02, Finding 3: Analysis, Backdoor and DoS are exactly the classes that share
# *identical rows* with other classes. Part of this failure is the dataset itself, not just the model.
#
# ## Result 3: Where do the mistakes go? (confusion matrix)
#
# Each **row** is the true class and each **column** is what the model predicted. A row's numbers add up to 100%.
# A perfect model has 100% on the diagonal and 0 everywhere else.

# %%
order = list(per_class.index)
pred_rf = predictions[("multi-class", "all rows", "forest")]
cm = confusion_matrix(test["attack_cat"], pred_rf, labels=order, normalize="true") * 100

fig, ax = plt.subplots(figsize=(8, 6.6))
ax.imshow(cm, cmap="Blues", vmin=0, vmax=100)
ax.grid(False)
ax.set_xticks(range(len(order)), order, rotation=45, ha="right")
ax.set_yticks(range(len(order)), order)
for i in range(len(order)):
    for j in range(len(order)):
        if cm[i, j] >= 1:
            ax.text(j, i, f"{cm[i, j]:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if cm[i, j] > 55 else TEXT)
ax.set_xlabel("predicted class")
ax.set_ylabel("true class")
ax.set_title("Random Forest confusion matrix (% of each true class)")
save(fig, "07_confusion_matrix_random_forest")
plt.show()

# %%
cm_df = pd.DataFrame(cm, index=order, columns=order)
off = cm_df.where(~np.eye(len(order), dtype=bool)).stack().sort_values(ascending=False)
print("Biggest mistakes (true class → predicted as, % of that true class):")
for (true, predicted), pct in off.head(8).items():
    print(f"  {true:15s} → {predicted:15s} {pct:5.1f}%")

# %% [markdown]
# **What the confusion matrix tells us:**
# * **30% of Normal traffic is labelled Fuzzers.** In a real company these would be **false alarms**,
#   and too many false alarms make security staff ignore the system. Part of the cause: notebook 02
#   found 228 groups of identical Fuzzers/Normal rows, and Normal is 32% of training but 45% of test.
# * **~59% of Analysis and ~58% of DoS get predicted as Backdoor.** Why Backdoor? Backdoor is rare,
#   so `class_weight="balanced"` makes missing it very "expensive". In the zone where Analysis, DoS
#   and Backdoor rows look identical (notebook 02, Finding 3), the model plays it safe and says Backdoor.
#   That's a side effect of class weighting we should test (e.g. weights vs no weights vs SMOTE).
# * Either way, the model knows *something is wrong*, just not *which* attack. For a security team
#   the alarm still goes off, only with the wrong name. That's why binary scores (~0.89) are much
#   higher than multi-class ones (~0.51).
#
# ## Result 4: Did removing duplicates help?

# %%
dup = results.pivot_table(index=["task", "model"], columns="training set", values="macro_f1")
dup["change"] = (dup["duplicates removed"] - dup["all rows"]).round(3)
dup.round(3)

# %% [markdown]
# **Answer: barely.** For Random Forest multi-class, macro-F1 is 0.512 with duplicates and 0.511
# without. Binary scores drop a little without duplicates.
#
# **Decision:** we keep **"all rows" as our main training set**. It's what published papers use, so
# our numbers stay comparable, and removing duplicates bought us nothing. We mention the
# deduplicated result in the report as a robustness check: *"our conclusions don't depend on the
# 39% duplicates."*
#
# ## Result 5: Is the model cheating with TTL? (the shortcut test)
#
# Notebook 02 (Finding 4) worried that `sttl` nearly gives away the answer. Test: train the same
# Random Forest **without the three TTL-based features** and see how much performance drops.

# %%
TTL_FEATURES = ["sttl", "dttl", "ct_state_ttl"]
ttl_rows = []
for target, task in TASKS.items():
    for label, drop in (("with TTL features", []), ("without TTL features", TTL_FEATURES)):
        X_train, y_train = split_xy(TRAIN_SETS["all rows"], target, drop=drop)
        X_test, y_test = split_xy(test, target, drop=drop)
        pred = build_model("forest").fit(X_train, y_train).predict(X_test)
        ttl_rows.append({"task": task, "features": label, **evaluate(y_test, pred)})
ttl_results = pd.DataFrame(ttl_rows)
ttl_results.to_csv("results/ttl_shortcut_test.csv", index=False)
ttl_results

# %% [markdown]
# **Answer: the model does NOT depend on the TTL shortcut.** Without the three TTL features, binary
# macro-F1 stays at ~0.89 and multi-class drops only slightly (0.51 → ~0.50).
#
# This is a good result to present, *because we tested a worry instead of assuming it*. Two possible
# explanations (say both): (1) the attacks really are separable using other behaviour (bytes, timing,
# connection counts), or (2) other features also carry the same lab artefact. The honest phrasing is
# *"removing the most obvious shortcut didn't change our results."*
#
# ---
# ## Summary: what we tell the supervisor
#
# | Question | Answer |
# |---|---|
# | Best baseline? | **Random Forest**: binary accuracy 0.89, multi-class macro-F1 0.51 |
# | Is it good? | Binary: decent. Multi-class: good on 4 big classes, poor on 5 small ones |
# | Why poor on small classes? | Few examples **and** identical rows labelled differently (dataset limit) |
# | Duplicates matter? | No: macro-F1 0.512 vs 0.511 |
# | TTL shortcut? | Tested: removing it barely changes results |
# | Is this normal? | Yes: a 2026 MSc dissertation on the same official split reports RF macro-F1 0.448 |
#
# ### Next steps (after the meeting)
# 1. **XGBoost**: the stronger tree model from the plan.
# 2. **Tuning**: try different tree depths/counts using cross-validation on train only (never the test set).
# 3. **Feature selection**: drop the 12 near-duplicate feature pairs, keep the top 20–30.
# 4. **Rare-class work**: compare class weights vs SMOTE (oversampling, train only).
# 5. **CIC-IDS2017 comparison**: the corrected version is already downloaded.
