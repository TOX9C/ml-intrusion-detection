# %% [markdown]
# # 01 — Download the data and take a first look
#
# **Goal of this notebook:** get UNSW-NB15 onto our machine, make sure it is the *right* file,
# and understand what one row of data means. No machine learning yet.
#
# **Who should read it:** all three of us. You don't need to understand every line of code,
# but you should understand every markdown cell.
#
# ### Where does this data come from?
# In 2015, researchers at UNSW Canberra (Australia) built a small fake company network in a lab.
# They generated a mix of **normal traffic** (people browsing, emailing, transferring files) and
# **attacks** (using a commercial attack generator, IXIA PerfectStorm). They recorded everything,
# then summarized each *network conversation* (a "flow") as a row of numbers, and labeled every row.
#
# They published an **official split**: a training file (175,341 rows) and a testing file
# (82,332 rows). Everyone in the literature uses these same two files, which is why our numbers will be
# comparable with published papers.

# %%
# Setup: make the project's own code (the src/ folder) importable, whether this runs
# locally from notebooks/ or in Colab from the project root.
import os
import sys

if os.path.basename(os.getcwd()) == "notebooks":
    os.chdir("..")
sys.path.insert(0, os.getcwd())

import pandas as pd

pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 200)

# %% [markdown]
# ## Step 1 — Download
#
# `src/data.py` holds the download code, so all three of us use exactly the same files.
# It downloads three files into `data/raw/unsw/`:
#
# | File | What it is |
# |---|---|
# | `UNSW_NB15_training-set.csv` | the rows we are allowed to learn from |
# | `UNSW_NB15_testing-set.csv` | the rows we keep hidden until the very end, to grade the model |
# | `NUSW-NB15_features.csv` | the official dictionary: what each column means |
#
# ⚠️ **A trap we already fell into once:** a popular GitHub copy of this dataset has the train
# and test files **swapped** (its "training" file has 82,332 rows). If we trained on it, we would
# learn from the small file and test on the big one, and every number we reported would be wrong.
# So the loader checks the exact number of rows *per class* against the official numbers, and
# refuses to continue if anything differs.

# %%
from src.data import download, load_split, load_feature_descriptions

download()  # does nothing if the files are already there
train = load_split("train")  # raises an error if the counts don't match the official split
test = load_split("test")
print(f"train: {train.shape[0]:,} rows x {train.shape[1]} columns")
print(f"test : {test.shape[0]:,} rows x {test.shape[1]} columns")

# %% [markdown]
# ## Step 2 — What does one row look like?
#
# One row = one **flow** = one conversation between two computers (for example, one DNS lookup,
# or one file download). Let's print three rows: a normal one and two attacks.

# %%
examples = pd.concat([
    train[train.attack_cat == "Normal"].head(1),
    train[train.attack_cat == "Exploits"].head(1),
    train[train.attack_cat == "Reconnaissance"].head(1),
])
examples.T  # .T = transpose, so each row becomes a column and is easier to read

# %% [markdown]
# Reading the table above, top to bottom:
#
# * `dur`: how long the conversation lasted (seconds)
# * `proto`, `service`, `state`: *what kind* of conversation it was (TCP or UDP? HTTP or DNS? did it end normally?)
# * `spkts` / `dpkts`, `sbytes` / `dbytes`: packets and bytes sent by the **s**ource and by the **d**estination
# * `sttl` / `dttl`: "time to live" values in the packets (we will come back to these, because they cause trouble)
# * `ct_*` columns: **c**oun**t**s of similar recent connections (e.g. "how many connections did this source make to this destination recently?")
# * `label`: **0 = normal, 1 = attack** (the binary target)
# * `attack_cat`: the attack family name (the multi-class target with 10 classes)
#
# The model will only ever see the numbers and categories. Its job is to predict `label`
# (easy version) or `attack_cat` (hard version).

# %% [markdown]
# ## Step 3 — The official dictionary
#
# The researchers documented 49 features for the full dataset. The train/test files we use contain
# the 42 that describe *behaviour*. The full dataset's IP addresses, ports and timestamps are not in our files,
# which is good: a model that learns "IP 175.45.176.1 is the attacker" has learned nothing useful.

# %%
features = load_feature_descriptions()
in_our_files = features[features["Name"].isin(train.columns)]
print(f"{len(in_our_files)} of the documented features are in our files")
in_our_files[["Name", "Type", "Description"]]

# %% [markdown]
# ## Step 4 — The 10 classes and how many rows each has

# %%
counts = pd.DataFrame({
    "train rows": train.attack_cat.value_counts(),
    "test rows": test.attack_cat.value_counts(),
})
counts["train %"] = (100 * counts["train rows"] / counts["train rows"].sum()).round(2)
counts.sort_values("train rows", ascending=False)

# %% [markdown]
# ### What this table tells us
#
# * **Very uneven classes.** `Generic` has 40,000 training rows, while `Worms` has 130. This is
#   called **class imbalance**, and it is the main reason "accuracy" is a misleading score here.
# * **Normal is only 32% of train but 45% of test.** The two files were sampled differently. A model
#   that learns "most things are attacks" from training will be surprised by the test set.
#   Remember this when results look worse on test than in training.
# * The attack families, in one line each:
#   * **Generic:** attacks that work against any block cipher (crypto attacks)
#   * **Exploits:** taking advantage of a known software vulnerability
#   * **Fuzzers:** sending random/garbage input to crash a program
#   * **DoS:** overwhelming a service so real users can't use it
#   * **Reconnaissance:** scanning and probing, the "casing the building" phase
#   * **Analysis:** port scans, spam, and HTML file penetration
#   * **Backdoor:** bypassing authentication to get hidden access
#   * **Shellcode:** small code payloads used to take control of a machine
#   * **Worms:** malware that copies itself to other machines
#
# **Next notebook (02_eda):** we dig into the problems hiding in this data.
