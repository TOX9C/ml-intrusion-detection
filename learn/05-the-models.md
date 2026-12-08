# Lesson 5 — The models

**Goal:** understand how each model "thinks", in pictures, not maths.
Code: `ml-ids/src/models.py`. Notebook: `04_baselines.ipynb`.
Videos that explain this best (watch in order): StatQuest "Decision and Classification Trees", "Random
Forests Part 1", "XGBoost Part 1".

---

## 5.1 Why start with simple models: the baseline

A **baseline** is a simple model trained first, so we know what "good" means. If a fancy model only beats
the baseline by 1%, it isn't worth the complexity. We trained three, from simplest to strongest.

## 5.2 Logistic Regression: a weighted vote of the features

It gives each feature a **weight** (importance and direction), adds them up into a score for each class,
and picks the class with the highest score.

> "Many bytes → +2 points for DoS. Service is DNS → +1 point for Generic…"

- **Good:** fast, easy to explain, gives a sense of which features push which way.
- **Bad:** it can only draw **straight** boundaries between classes. Network attacks often need
  combinations ("many packets AND short duration AND …"), so it struggles. Our weakest model
  (multi-class macro-F1 0.36).

## 5.3 Decision Tree: a game of 20 questions

The tree learns a sequence of yes/no questions (made-up example):

```
sttl > 61?
├─ yes → sbytes > 500?
│        ├─ yes → Exploits
│        └─ no  → Generic
└─ no  → service = dns? ...
```

At each step it picks the question that **best separates the classes** in the training data.

- **Good:** handles combinations, needs no scaling, and you can literally read the rules.
- **Bad:** if allowed to grow deep, it memorizes the training data (**overfitting**, Lesson 2). One tree is
  unstable: small changes in the data give a different tree.

## 5.4 Random Forest: 200 trees voting

Train **200 different trees**, each on a random sample of rows and looking at a random subset of features at
each question. To predict, every tree votes and the majority wins.

> One doctor can be wrong. Ask 200 doctors who each studied different patients, and take the majority:
> individual mistakes cancel out.

- **Good:** much more stable than one tree, rarely overfits badly, and is strong on table data. It also tells
  us **which features mattered most** (top 3 for us: `sbytes`, `smean`, `service`).
- **Bad:** slower, and you can't read 200 trees as rules.

Our best baseline (multi-class macro-F1 0.51).

## 5.5 XGBoost: trees that fix each other's mistakes (next step)

Instead of independent trees voting, XGBoost builds trees **one after another**. Each new tree focuses on
the flows the previous trees got wrong.

> A student who reviews only the questions they got wrong last time.

It's usually the strongest method on table data, and very common in intrusion-detection papers. It's the
main model for the next notebook.

## 5.6 Why not deep learning? (Decision D4)

**D4, our choice:** Logistic Regression and a Decision Tree as baselines; Random Forest and XGBoost as main
models.

Neural networks are great for images and text. On **tables of numbers** like ours, research (Grinsztajn
et al., NeurIPS 2022) shows tree ensembles match or beat them, train in minutes, and are easier to
explain. Our research notes found deep learning gains at most about 1.4 F1 points on this kind of data.
We can add a small neural net later as a comparison if the supervisor wants one.

## 5.7 The class imbalance problem (Decision D7)

Worms has 130 training rows and Normal has 56,000. Left alone, a model barely cares about Worms: getting
all 130 wrong costs almost nothing in total.

**`class_weight="balanced"`** fixes that by making each mistake on a rare class **cost more**. The weight is
roughly "1 ÷ how many rows the class has", so missing a Worms row (130 rows) costs about 300 times more
than missing a Generic row (40,000), and over 400 times more than missing a Normal row (56,000).

But there's a side effect we found: the model becomes **too eager to guess rare classes**. Backdoor is
rare, so when a DoS or Analysis flow looks identical to a Backdoor flow, it guesses Backdoor. Lesson 7 shows
the evidence.

**D7, current choice:** class weights as the default. Alternatives to test: no weighting; **SMOTE**
(creating synthetic rare-class rows, *in training only*); partial weighting. That experiment is the next
decision (D10, see Lesson 8).

## 5.8 Feature selection (Decision D8, coming)

We have 42 features. Some are near-copies (12 pairs with >0.95 correlation), and some may barely help.
**Feature selection** keeps only the useful ones: the model trains faster, it's easier to explain, and
there's less chance of it leaning on a lab giveaway. **D8, plan:** drop ID-like columns, drop one of each
near-copy pair, and keep the top ~20–30 by Random Forest importance. Then check that the score doesn't drop.

---

## Check yourself

1. Why does Logistic Regression struggle when attacks depend on combinations of features?
2. Why are 200 trees better than 1?
3. How is XGBoost different from a Random Forest?
4. What does `class_weight="balanced"` do, and what side effect did we see?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-11-27, Claude, an expected question):** If Random Forest is better, why train Logistic Regression
at all?
**A:** As a baseline. It shows how much the problem needs a non-linear model. Going from 0.36 to 0.51
macro-F1 is evidence that combinations of features matter. Without a baseline, "0.51" has nothing to be
compared to.

**Q (2026-12-08, team):** What algorithms did we use, in the whole project?
**A:** Four models that learn to classify, plus a few helper methods that support them.

*The four models (each one tried, compared on the same data):*

| Model | Role | Multi-class macro-F1 (test) |
|---|---|---|
| Logistic Regression | Baseline: a weighted vote of the features | 0.356 |
| Decision Tree | Baseline: one chain of yes/no questions | 0.489 |
| Random Forest | Main model at first: 200 trees, each on a random sample, then they vote | 0.512 |
| **XGBoost** | **Final model:** trees built one after another, each fixing the last one's mistakes | 0.525 → **0.531** after features + tuning |

*The helpers (they don't make the final prediction):*
- **Square-root class weights** (D10): rare classes count more during training, but not fully "balanced".
  We also tried **SMOTE** (makes synthetic rare-class rows) and rejected it: it scored worse.
- **Random-Forest importance ranking** (D8): picks the top 30 features. Pruning near-copy columns
  (correlation above 0.95) was tried and rejected.
- **Random search** (D11): tried 16 XGBoost settings, chose by cross-validation.
- **Grouped stratified cross-validation**: how every choice was made without touching the test set.
- **SHAP**: explains which features pushed each prediction (Lesson 13).

*Not used, on purpose:* deep learning (D4) and anomaly detection (future work, Lesson 14).
