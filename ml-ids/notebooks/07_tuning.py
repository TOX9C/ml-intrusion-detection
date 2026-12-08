# %% [markdown]
# # 07 — Tuning XGBoost's settings
#
# **The question:** XGBoost has knobs we never touched. We used its usual settings (300 trees,
# depth 8, learning rate 0.1). Do other settings work better?
#
# ### The knobs (called *hyper-parameters*)
# | Knob | What it controls | Too small → | Too big → |
# |---|---|---|---|
# | `n_estimators` | how many trees are built | not enough corrections | slow; may start memorizing |
# | `max_depth` | how many yes/no questions one tree may ask in a row | too simple | memorizes the training data |
# | `learning_rate` | how big a correction each new tree makes | needs many trees | overshoots, unstable |
# | `min_child_weight` | how much evidence a tree needs before it splits | splits on noise | ignores small classes |
# | `subsample` | share of rows each tree sees | — | less variety between trees |
# | `colsample_bytree` | share of features each tree sees | — | less variety between trees |
#
# *Hyper-parameters* are choices **we** make before training. *Parameters* are what the model learns
# (the questions inside the trees).
#
# ### How we search
# Trying every combination would be 3 × 5 × 4 × 3 × 3 × 3 = **1,620** models × 3 folds. Too slow.
# So we try **15 random combinations** plus the default (a *random search*). Research shows random
# search finds good settings far faster than trying everything, because only a few knobs really matter.
#
# Same fair method as before: cross-validation on the training data picks the winner, with the same
# strict folds as notebook 06. The test set is used for exactly **two** models: the default and the winner.

# %%
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import tuning
from src.plots import BLUE, GRAY, ORANGE, TEXT, TEXT_2, save, use_style

use_style()
pd.set_option("display.width", 160)

# Trains 16 settings x 3 folds the first time (~15-30 min), then reads the cache.
scores = tuning.run()
cols = ["candidate", *tuning.DEFAULTS, "cv_macro_f1", "cv_spread", "test_macro_f1", "test_accuracy"]
scores[cols]

# %%
default = scores[scores.candidate == 0].iloc[0]
winner = scores.iloc[0]
print(f"default settings : CV {default.cv_macro_f1:.4f}   test {default.test_macro_f1:.4f}")
print(f"best by CV (#{int(winner.candidate)}): CV {winner.cv_macro_f1:.4f}   test {winner.test_macro_f1:.4f}")
print("winning settings:", tuning.best_params(scores))

# %%
s = scores.sort_values("cv_macro_f1")
fig, ax = plt.subplots(figsize=(8, 4.6))
colors = [ORANGE if c == 0 else (BLUE if c == winner.candidate else GRAY) for c in s.candidate]
ax.barh([f"#{int(c)}  depth {int(d)}, lr {lr}, {int(n)} trees" for c, d, lr, n in
         zip(s.candidate, s.max_depth, s.learning_rate, s.n_estimators)],
        s.cv_macro_f1, color=colors, height=0.65)
for i, v in enumerate(s.cv_macro_f1):
    ax.text(v + 0.002, i, f"{v:.3f}", va="center", fontsize=8, color=TEXT_2)
ax.set_xlim(s.cv_macro_f1.min() - 0.03, s.cv_macro_f1.max() + 0.02)
ax.set_xlabel("cross-validation macro-F1")
ax.set_title("16 XGBoost settings (orange = default, blue = best)")
save(fig, "14_tuning")

# %% [markdown]
# **What happened**
# * **Cross-validation:** the best setting (#15: 600 trees, depth 6, learning rate 0.03,
#   min_child_weight 3, subsample 0.85) scores **0.640** vs **0.628** for the default. That's +0.012,
#   about the size of the fold-to-fold spread (0.015).
# * **The top 4 settings are within 0.0025 of each other.** That's a tie: several quite different settings
#   work equally well.
# * **On the test set, the tuned model is NOT better:** 0.531 vs 0.535 for the default.
#
# **Why the CV gain didn't reach the test set.** Tuning squeezes out the last 1–2% *on data that looks like
# the training data*. But our test set is sampled differently (Normal 32% → 45%, Lesson 3), and that shift
# moves scores by about 0.1 (Lesson 9). A +0.012 improvement is small enough to disappear into that
# difference, and that's what happened.
#
# **What we do about it:** we keep our rule. CV picks, so the tuned settings are the final model, and we
# report **0.531**, the less flattering number. Switching back to the default *because* the test set
# liked it better would be choosing by test. The honest conclusion for the report: **tuning gave no
# reliable improvement. The defaults were already near the best this model can do on this data.**

# %%
# Which knob matters most? Average CV score for each value of each knob.
effects = {k: scores.groupby(k).cv_macro_f1.mean().round(4) for k in tuning.DEFAULTS}
for k, v in effects.items():
    print(f"{k:18s}", dict(v))

# %% [markdown]
# **Which knobs mattered** (average CV score over every setting that used each value):
# * **`min_child_weight` = 3** is clearly best (0.637 vs about 0.626 for 1 or 10). Requiring a little
#   evidence before splitting stops trees from chasing single noisy rows. Too much evidence (10) makes them
#   ignore the smallest classes.
# * **`learning_rate` 0.2 is worst** (0.624): corrections that are too big overshoot. 0.03–0.1 are all fine.
# * **More and deeper trees help a little** (depth 4 is worst, 0.625).
# * **Showing each tree only part of the rows or features** (0.85 / 0.8) helps slightly, because it adds
#   variety between trees.
#
# **The big lesson:** every knob moved the score by about 0.01. In notebooks 05 and 06, decisions about the
# **data** moved it more: weighting moved it by up to 0.07, and the TTL/feature choices by about 0.03. On
# this problem, **how you treat the data matters more than fine-tuning the model**.
#
# ## Summary
#
# | | Default settings | Tuned (chosen by CV) |
# |---|---|---|
# | CV macro-F1 | 0.628 | **0.640** |
# | Test macro-F1 | **0.535** | 0.531 |
# | Training time (per fit) | ~15 s | ~60 s |
#
# **Final model (D11):** top-30 features → XGBoost with square-root weights and the tuned settings (#15).
# Test macro-F1 **0.531**. Tuning gave no reliable test improvement. We say so instead of hiding it.
#
# **Next:** notebook 08 gives the final evaluation of this model and explains *why* it makes each decision.
