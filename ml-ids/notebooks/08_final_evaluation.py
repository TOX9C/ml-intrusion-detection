# %% [markdown]
# # 08 — Final evaluation and explanations
#
# The final model comes from notebooks 05–07: **top-30 features → XGBoost with square-root class
# weights and the tuned settings**. This notebook:
# 1. scores it once on the official test set (the "sealed exam");
# 2. derives a **normal vs attack** answer from the same model;
# 3. checks how much the 8,560 test rows that also appear in training help (promised in Lesson 4);
# 4. **explains its decisions**: which features push a flow towards each class;
# 5. measures how fast it is (could it keep up with a real network?).

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from src.d8 import _kept_features
from src.evaluate import best_possible_predictions, duplicate_groups, evaluate
from src.models import split_xy
from src.plots import BLUE, GRAY, ORANGE, TEXT, TEXT_2, save, use_style
from src.tuning import best_params, build_tuned_model

use_style()
pd.set_option("display.width", 140)
train = pd.read_parquet("data/processed/train_clean.parquet")
test = pd.read_parquet("data/processed/test_clean.parquet")
X, y = split_xy(train, "attack_cat")
X_test, y_test = split_xy(test, "attack_cat")

MODEL_FILE = Path("models/final_model.joblib")
# joblib files can run code when loaded, so only ever load a model file this project created itself.
if MODEL_FILE.exists():
    final = joblib.load(MODEL_FILE)
else:
    final = build_tuned_model(best_params(), y).fit(X, y)
    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(final, MODEL_FILE)
features = _kept_features(final, list(X.columns))
print("settings:", best_params())
print(f"{len(features)} features:", features)

# %% [markdown]
# ## 1. The headline numbers

# %%
start = time.time()
pred = final.predict(X_test)
seconds = time.time() - start
ceiling = best_possible_predictions(X_test, y_test)
pd.DataFrame({"final model": evaluate(y_test, pred), "ceiling (perfect model)": evaluate(y_test, ceiling)})

# %%
p, r, f, n = precision_recall_fscore_support(y_test, pred, zero_division=0)
classes = sorted(y_test.unique())
_, _, f_ceiling, _ = precision_recall_fscore_support(y_test, ceiling, labels=classes, zero_division=0)
per_class = pd.DataFrame({"precision": p, "recall": r, "F1": f, "ceiling F1": f_ceiling,
                          "test rows": n}, index=classes).round(3).sort_values("F1", ascending=False)
per_class.to_csv("results/final_per_class.csv")
per_class

# %% [markdown]
# **Reading the final per-class table**
# * **Strong (F1 ≥ 0.7):** Generic, Reconnaissance, Normal, Exploits. Their precision is high: when the
#   model names them, it's usually right.
# * **Worms 0.68** on only 44 test rows: 34 caught.
# * **High recall, low precision:** Fuzzers (0.65 / 0.27), Shellcode (0.95 / 0.23), DoS (0.47 / 0.35).
#   The model *finds* these attacks but also attaches their names to other flows. That's the square-root
#   weighting at work: rare classes get the benefit of the doubt.
# * **Analysis and Backdoor stay near zero.** Their ceilings are only 0.16 and 0.19 (notebook 06), so
#   this is the dataset's limit.
# * **Normal recall 0.65:** about a third of normal flows get an attack label. That's the biggest practical
#   weakness, and the next section looks at it from an alarm's point of view.

# %%
order = ["Normal", "Generic", "Exploits", "Fuzzers", "DoS", "Reconnaissance",
         "Analysis", "Backdoor", "Shellcode", "Worms"]
cm = confusion_matrix(y_test, pred, labels=order, normalize="true") * 100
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
ax.set_title("Final model: confusion matrix (% of each true class)")
save(fig, "15_confusion_matrix_final")

# %% [markdown]
# ## 2. Normal vs attack, from the same model
# Any prediction that isn't "Normal" counts as "attack". So one model answers both questions.

# %%
binary_true = (y_test != "Normal").astype(int)
binary_pred = (pd.Series(pred, index=y_test.index) != "Normal").astype(int)
bp, br, bf, _ = precision_recall_fscore_support(binary_true, binary_pred, zero_division=0)
binary = pd.DataFrame({
    "final model (multi-class → binary)": evaluate(binary_true, binary_pred),
    "notebook 04 Random Forest (trained for binary)": {"accuracy": 0.8923, "macro_f1": 0.8885,
                                                       "weighted_f1": 0.8906},
})
print(f"attack recall (share of attacks caught): {br[1]:.3f}")
print(f"attack precision (share of alarms that are real attacks): {bp[1]:.3f}")
print(f"false-alarm rate (share of normal flows flagged): {1 - br[0]:.3f}")
binary

# %% [markdown]
# **As an alarm system, the model catches 99.2% of attacks.** Only 0.8% slip through labeled "Normal".
# The price is false alarms: **35% of normal flows trigger an alarm**, so 1 in 4.4 alarms is a false one
# (precision 0.775).
#
# **Why the dedicated binary model from notebook 04 scores higher (0.889 vs 0.825):** our final model was built
# to tell **10 classes** apart and to take rare attacks seriously (square-root weights). That makes it
# suspicious: anything slightly odd gets an attack name. A model trained only for "normal vs attack", with two
# big balanced classes, has no reason to be that suspicious.
#
# **What this means in practice:** use the binary model as the alarm, and the multi-class model to name the
# attack once the alarm fires. That's a **two-stage design**, and it goes in the report as future work.

# %% [markdown]
# ## 3. Does memorization help? Test rows seen in training vs new ones
# 8,560 test rows (10.4%) are exact copies of training rows. A model could score well on them just by
# remembering. So we score the two groups separately.

# %%
train_keys = set(duplicate_groups(X))
seen = duplicate_groups(X_test).isin(train_keys).to_numpy()
pred_s = pd.Series(pred, index=y_test.index)
pd.DataFrame({
    f"seen in training ({seen.sum():,} rows)": evaluate(y_test[seen], pred_s[seen]),
    f"new ({(~seen).sum():,} rows)": evaluate(y_test[~seen], pred_s[~seen]),
    "all test rows": evaluate(y_test, pred_s),
})

# %%
pd.crosstab(y_test, np.where(seen, "seen", "new")).loc[order]

# %% [markdown]
# **Surprise: the rows the model has "seen before" score WORSE** (macro-F1 0.40) than the new ones (0.55).
#
# Why? Look at which classes the seen rows come from: half of all DoS test rows (2,012 of 4,089), plus many
# Exploits, Generic and Reconnaissance rows. These are the duplicate-heavy groups, and they are exactly where
# identical rows carry **different labels** (notebook 06). Having seen a row in training doesn't help when the
# same row was labeled DoS three times and Exploits twice.
#
# **So the 10.4% overlap between train and test does NOT inflate our score. If anything, it lowers it.** That
# answers the worry from Lesson 4 with evidence.

# %% [markdown]
# ## 4. Why does the model decide what it decides?
#
# For every prediction, XGBoost can split its answer into **contributions from each feature**: "this
# flow got +2.1 towards Reconnaissance because of `ct_dst_sport_ltm`, −0.4 because of `sbytes`…". These
# are called **SHAP values**. They come from game theory: each feature is a "player", and the prediction is
# shared fairly between the players. XGBoost computes them exactly for trees (`pred_contribs=True`).
#
# We compute them for 3,000 random test flows.

# %%
rng = np.random.default_rng(42)
sample = rng.choice(len(X_test), 3000, replace=False)
Xs = final.named_steps["select"].transform(final.named_steps["prep"].transform(X_test.iloc[sample]))
booster = final.named_steps["clf"].model_.get_booster()
contribs = booster.predict(xgb.DMatrix(Xs), pred_contribs=True)  # (rows, classes, features + bias)
class_names = list(final.named_steps["clf"].classes_)
mean_abs = pd.DataFrame(np.abs(contribs[:, :, :-1]).mean(axis=0).T, index=features, columns=class_names)
top = mean_abs.sum(axis=1).sort_values(ascending=False).head(12).index
heat = mean_abs.loc[top, order]
heat.round(2)

# %%
fig, ax = plt.subplots(figsize=(9, 5.4))
ax.imshow(heat.to_numpy(), cmap="Blues", aspect="auto")
ax.grid(False)
ax.set_xticks(range(len(order)), order, rotation=45, ha="right")
ax.set_yticks(range(len(top)), top)
vmax = heat.to_numpy().max()
for i in range(len(top)):
    for j in range(len(order)):
        v = heat.iloc[i, j]
        if v >= 0.1:
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8,
                    color="white" if v > vmax * 0.55 else TEXT)
ax.set_title("Which features drive which class (average |SHAP| on 3,000 test flows)")
save(fig, "16_shap_by_class")

# %% [markdown]
# **Each column shows what the model looks at to recognize that class** (darker = more influence):
# * **Normal ← `sttl`** (2.2). The TTL lab artefact is the model's main way of recognizing *normal*
#   traffic. This is the strongest evidence of the shortcut, and it belongs in the limitations.
# * **Generic ← `service`** (1.8) and `sbytes`: these are DNS flows with typical sizes (Generic is 96% DNS).
# * **Shellcode ← `ct_src_dport_ltm`** (1.4) and `service`: repeated connections from one source to the same
#   port, the typical shape of a payload being delivered.
# * **Analysis ← `smean`** (1.5): the average packet size. Analysis attacks (scans, spam) use characteristic
#   packet sizes.
# * **Worms ← `sbytes`** (1.3): worms carry a fixed-size payload.
# * **DoS ← `smean` and `ct_srv_dst`**: repeated hits on the same service.
#
# These explanations match what each attack *does* (Lesson 1). That's evidence the model learned real
# behaviour and not only lab artefacts, with the clear exception of TTL for Normal.

# %% [markdown]
# ### One flow, explained
# Pick one Reconnaissance flow the model got right and show the 8 biggest pushes towards its answer.

# %%
y_sample = y_test.iloc[sample].to_numpy()
p_sample = pred[sample]
idx = int(np.flatnonzero((y_sample == "Reconnaissance") & (p_sample == "Reconnaissance"))[0])
k = class_names.index("Reconnaissance")
one = pd.Series(contribs[idx, k, :-1], index=features)
biggest = one.reindex(one.abs().sort_values(ascending=False).index).head(8)[::-1]
values = X_test.iloc[sample[idx]]
fig, ax = plt.subplots(figsize=(8, 4))
show = lambda v: f"{v:g}" if isinstance(v, (int, float, np.number)) else str(v)
ax.barh([f"{n} = {show(values[n])}" for n in biggest.index], biggest.values,
        color=[BLUE if v > 0 else ORANGE for v in biggest.values], height=0.6)
ax.axvline(0, color=GRAY, lw=1)
ax.set_xlabel("push towards 'Reconnaissance' (blue = towards, orange = away)")
ax.set_title("Why the model called this flow Reconnaissance")
save(fig, "17_one_flow_explained")
biggest[::-1].round(2)

# %% [markdown]
# **Reading one decision:** the model called this flow Reconnaissance mainly because it's an **HTTP flow**
# (the strongest push), between a source and destination that had **only one recent connection**
# (`ct_dst_src_ltm = 1`, a single probe, not a conversation), with small responses (`dbytes = 268`, average
# packet 45 bytes). The 934 bytes sent pushed slightly *away* from Reconnaissance, since probes usually send
# less.
#
# This is how an analyst would use the model: not just "alarm!", but "alarm, because of X, Y and Z", which
# they can check. Explainability is what makes an IDS trustworthy.

# %% [markdown]
# ## 5. Speed

# %%
print(f"predicted {len(X_test):,} flows in {seconds:.2f} s  →  {len(X_test) / seconds:,.0f} flows per second")
print(f"model file: {MODEL_FILE.stat().st_size / 1e6:.1f} MB")

# %% [markdown]
# **About 15,000 flows per second** on a laptop, including all preprocessing. A busy company network has
# roughly 1,000–10,000 new flows per second, so the model could keep up. The model file is about 180 MB
# (600 trees for each of 10 classes). That's fine for a server. A smaller model (fewer trees) would be needed
# for small devices.
#
# ## Summary
#
# | | Final model |
# |---|---|
# | Multi-class macro-F1 (headline) | **0.531** (ceiling 0.765) |
# | Multi-class accuracy | 0.716 |
# | As an alarm: attacks caught | **99.2%** |
# | As an alarm: normal flows falsely flagged | 35% |
# | Seen-in-training rows vs new rows | 0.40 vs 0.55: memorization doesn't help |
# | Speed | ~15,000 flows/second |
#
# **Main conclusions for the report:**
# 1. The model catches almost every attack, but naming the exact attack works only for distinctive families.
# 2. The remaining errors are mostly (a) the dataset's identical-but-differently-labeled rows and (b) false
#    alarms on normal traffic, which are learnable and the most useful target for future work.
# 3. The explanations match real attack behaviour, except that **TTL is the main signal for "Normal"**, a lab
#    artefact. The CIC-IDS2017 comparison (notebook 09) checks the recipe on data without that artefact.
