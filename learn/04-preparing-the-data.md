# Lesson 4 — Preparing the data

**Goal:** understand every problem we found in the data and what we did about it.
Notebooks: `02_eda.ipynb` (finding problems) and `03_cleaning.ipynb` (fixing them). Code: `ml-ids/src/clean.py`.

---

## 4.1 EDA: look before you build

**EDA (exploratory data analysis)** means studying the data with counts and charts *before* training
anything. Most surprises in ML projects come from the data, not the model. Here's what ours showed.

## 4.2 The problems we found

| # | Problem | What it means | What we did |
|---|---|---|---|
| 1 | **The `id` column** | Just the row number. But the file is sorted by class, so the row number *reveals the answer* | Dropped it. A model using it would "cheat" |
| 2 | **38.6% exact duplicate rows** in train (Generic: 89.5% copies) | The same flow repeated many times | Made **two** training sets (with and without duplicates) and tested both (Lesson 7) |
| 3 | **17.4% "impossible" rows** | Identical features but *different* labels, e.g. the same numbers labeled both Fuzzers and Normal | Nothing can fix this. It means some errors are unavoidable for **any** model |
| 4 | **`service` uses "-"** | Means "no service" | Renamed to `none` so it's readable |
| 5 | **`is_ftp_login` contains 2 and 4** | It should be 0 or 1 (yes/no) | Anything above 0 becomes 1 |
| 6 | **Rare and test-only categories** | `proto` had 133 different values, many appearing only a few times; some `state` values appear only in test | Values seen fewer than 100 times in train become `other` (133 → 103 proto values) |
| 7 | **`sttl` looks like a shortcut** | TTL values 254/62 almost always mean "attack" in this lab | Kept it, but **tested** whether the model depends on it (Lesson 7) |
| 8 | **12 pairs of columns are >0.95 correlated** | Almost copies of each other, e.g. packets and bytes | Kept for now. Handled in feature selection later (D8) |
| 9 | **10.4% of test rows (8,560) also appear in train** | Some exam questions are in the textbook | Can't change the official split. We report it honestly |
| — | Missing values, infinities | None found | Nothing needed |

Charts: `figures/02_duplicates_per_class.png` (problem 2), `figures/03_sttl_shortcut.png` (problem 7) and `figures/04_skew_sbytes.png` (very uneven sizes).

## 4.3 The golden rule: learn from train only (Decision D6)

Some cleaning steps **learn something** from the data. Example: problem 6 learns "which `proto` values are
common". If we learned that from train *and* test together, the test set would have influenced our model.
That's leakage, even if it's small.

So the rule:

> **Anything learned from data is learned from the training set only, then applied to the test set.**

Rules that don't learn anything (like renaming "-" to "none") can safely be applied to both.

**D6, our choice:** keep the official split, fit every learned step on train only, and use the test set
once at the end. Why it matters: research shows that randomly re-splitting this kind of data instead of
using a proper split inflates scores from roughly 85–93% to 97–99%. Those inflated numbers are fake.

## 4.4 Turning everything into numbers

Models do maths, so text like `tcp` must become numbers. There are two ways:

- **Ordinal encoding:** `tcp` → 0, `udp` → 1, … Fine for trees, which only ask "is it ≤ 0.5?".
- **One-hot encoding:** a new yes/no column for each value (`proto_tcp`, `proto_udp`, …). Needed for
  Logistic Regression, otherwise it would think `udp` is "bigger than" `tcp`.

**Scaling.** `sbytes` can be in the millions and `dur` is around 0.1. Logistic Regression multiplies
each feature by a weight, so big columns would drown small ones. We apply `log` (to squash huge values) and
then rescale everything to a similar range. Trees don't need this.

In the code, these steps live **inside the model's Pipeline** (`src/models.py`), so they're automatically
learned from training data only. The golden rule is built into the code.

## 4.5 Why duplicates are a decision, not an obvious fix

Removing duplicates sounds obviously right, but:
- **For removing:** copies make the model over-focus on repeated flows, especially Generic.
- **Against removing:** the test set has duplicates too, and published papers train on all rows. Removing
  them makes our numbers harder to compare.

So we tested both instead of guessing. Result in Lesson 7: it makes almost no difference.

---

## Check yourself

1. Why is keeping the `id` column cheating?
2. 17.4% of rows are "impossible". What does that tell us about the best possible score?
3. Why must the "rare category" step be learned on train only?
4. Why does Logistic Regression need scaling but a Decision Tree doesn't?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-11-27, Claude, an expected question):** If 10.4% of the test rows are in the training set, aren't
our scores inflated?
**A:** A little, for every paper that uses this split, not just us. We can't change the official split
without losing comparability. What we *can* do is say it openly, and later report the score on only the
test rows that are *not* in train, to show how much difference it makes.
