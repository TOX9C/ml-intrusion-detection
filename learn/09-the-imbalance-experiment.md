# Lesson 9 — The rare-class experiment (D10)

**Goal:** understand our first real experiment: how we compared 8 setups fairly, which one won, and why.
Notebook: `ml-ids/notebooks/05_imbalance_and_xgboost.ipynb`. Code: `src/d10.py`, `src/models.py`.
Read Lessons 5–7 first.

---

## 9.1 The question

In Lesson 7, `class_weight="balanced"` made the Random Forest shout "Backdoor!" far too often
(precision 0.05). So we asked: **is there a better way to handle the rare classes?**

We tested 4 options × 2 models = **8 setups**:

| Option | In plain words |
|---|---|
| **none** | every row counts the same |
| **balanced** | mistakes on rare classes cost much more (Worms about 300× Generic) |
| **sqrt** | halfway: the square root of the balanced costs (Worms about 17× Generic) |
| **smote** | no extra costs, but invent new rare-class rows until each class has 10,000 |

Models: **Random Forest** and **XGBoost** (Lesson 5.5).

## 9.2 Choosing fairly: cross-validation

**The trap:** try 8 setups, look at the test score, keep the best. It sounds fine, but now the test set
has *helped choose*. It's like a student taking the real exam 8 times and keeping the best grade. The
grade is too optimistic.

**The fix: cross-validation (CV).** Choose using only the training data:

```
training data split in 3 parts:   [ A ][ B ][ C ]
round 1: study A+B, quiz on C
round 2: study A+C, quiz on B
round 3: study B+C, quiz on A
→ average the 3 quiz scores
```

The setup with the best average wins. The test set is used afterwards, only to **report**.

Two details make our folds fair:
- **Stratified:** each part keeps the same share of every class, so Worms appears in all three.
- **Grouped by duplicates:** identical rows always go into the same part. Otherwise a duplicated row
  could be in the "study" part and the "quiz" part at once, which is leakage again (Lesson 4).

> Say it in the meeting: *"We selected the model with duplicate-aware, stratified 3-fold cross-validation
> on the training set. The test set was only used for reporting."*

## 9.3 The results

| Setup | CV macro-F1 (chooses) | Test macro-F1 (reports) | Test accuracy |
|---|---|---|---|
| **XGBoost / sqrt** | **0.643** | **0.525** | 0.728 |
| XGBoost / balanced | 0.623 | 0.517 | 0.698 |
| Random Forest / sqrt | 0.621 | 0.505 | 0.729 |
| XGBoost / smote | 0.615 | 0.505 | 0.756 |
| XGBoost / none | 0.610 | 0.512 | 0.764 |
| Random Forest / balanced *(notebook 04)* | 0.607 | 0.512 | 0.695 |
| Random Forest / smote | 0.586 | 0.496 | 0.743 |
| Random Forest / none | 0.569 | 0.474 | 0.755 |

Chart: `figures/08_imbalance_experiment.png`.

**Winner: XGBoost with sqrt weights.** Test macro-F1 went from 0.512 to 0.525.

## 9.4 Why each result happened

**Why "none" has the best accuracy but the worst macro-F1.** Without weights, the model chases the most
rows, and Normal is 45% of the test set. It gets Normal right and accuracy rises, but rare attacks get
ignored (Random Forest Worms F1 drops to 0.25). Lesson 6 in action.

**Why "balanced" overshoots.** The costs are so lopsided that when a flow could be DoS, Analysis or Backdoor,
the model picks the rarest and most "expensive" one, Backdoor. Many Backdoor guesses, few correct.

**Why "sqrt" wins.** Rare classes still matter more, but not so much that the model invents them. The
flows wrongly thrown into Backdoor go back: DoS F1 0.25 → 0.35, Analysis 0.01 → 0.12.

**Why SMOTE didn't help.** It creates new rows *between* existing rare rows. Where rare classes overlap
with other classes (they often do here), the invented rows overlap too, so they add confusion, not
information. Published research found the same (D7).

**Why XGBoost beats Random Forest.** A forest's trees are independent. XGBoost's trees each fix the
previous mistakes, and the mistakes are often the rare and hard rows. Even with no weights, XGBoost (0.512)
equals the forest *with* weights.

**Why the CV scores are about 0.1 higher than the test scores.** The test set was sampled differently from
training (Normal 32% vs 45%). Quizzing on training-like data always looks better. The *ranking* is what CV
is for. The *reported number* comes from the test set.

**Why we didn't switch when the test set disagreed.** For Random Forest, CV preferred sqrt but the test set
preferred balanced by 0.007. That gap is a few flows (Worms has only 44 test rows). We fixed the rule (CV
chooses) *before* running. Changing it after seeing the test score would be choosing by test.

## 9.5 What no setup could fix

Backdoor precision stayed **≤ 0.06 in all 8 setups**. DoS, Analysis and Backdoor flows are often
**identical** in their features. No model can separate identical rows. Weighting only decides which class
gets the blame. That's a limit of the dataset, and saying so is a strength, not a weakness.

---

## Check yourself

1. Why can't we pick the best setup by its test score?
2. What does "grouped" mean in our cross-validation, and what would go wrong without it?
3. Why does "none" give the highest accuracy?
4. Why did sqrt improve DoS and Analysis but lower Backdoor?
5. What's the one thing no setup could fix, and why?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-12-03, Claude, an expected question):** 0.512 → 0.525 is a tiny improvement. Was the experiment
worth it?
**A:** Yes, for three reasons. (1) DoS and Analysis, two real attack types, went from barely detected to
clearly better. (2) We now *chose* the model with a fair method instead of a default, which is what the
supervisor will ask about. (3) We found the limit (the DoS/Analysis/Backdoor block), so we know where *not*
to spend more time. A small, honest gain beats a big, unexplained one.
