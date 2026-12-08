# Lesson 6 — Measuring a model

**Goal:** understand every score we report and why accuracy alone lies.
Code: `ml-ids/src/evaluate.py`. All numbers below are from our Random Forest on the official test set.

---

## 6.1 Accuracy, and why it lies

**Accuracy = correct predictions ÷ all predictions.** It sounds perfect, but try this "model" that
ignores the data completely and always answers *Normal*:

| "Always say Normal" on our test set | Score |
|---|---|
| Accuracy | **45%** (because 45% of test rows are Normal) |
| Attacks caught | **0** |

Imagine an even more lopsided dataset, say 99% normal. "Always normal" would score 99% accuracy and be
useless. This is real: published models scored 99.8% accuracy while detecting **zero** Heartbleed attacks.
Accuracy rewards getting the big classes right and ignores the small ones. In security, the small ones are
often what matters.

## 6.2 The confusion matrix: where every prediction went

A table: **rows = the true class**, **columns = what the model guessed**. The diagonal is correct; everything
off the diagonal is a mistake, and it shows *which* mistake. Figure `figures/07_confusion_matrix_random_forest.png`.

Two lines from ours:

| True ↓ / Predicted → | Backdoor | DoS | Analysis | … |
|---|---|---|---|---|
| **DoS** (4,089 flows) | **2,378** | 746 | 98 | … |
| **Analysis** (677 flows) | **398** | 92 | 15 | … |

So most DoS flows were called Backdoor. Accuracy would never tell you that.

## 6.3 Precision and recall: two different questions

Take one class, say **Backdoor**:

- **Recall:** of all the *real* Backdoor flows, how many did we catch?
  > "Did the alarm go off for every burglar?"
- **Precision:** of all the flows we *called* Backdoor, how many really were?
  > "When the alarm goes off, is it really a burglar?"

Our Random Forest on Backdoor: **recall 0.57, precision 0.05**. It catches more than half of the real
backdoors, but only 1 in 20 of its "Backdoor!" alarms is correct. That's the over-guessing side effect from
Lesson 5.

Compare **Generic**: precision 1.00, recall 0.97. Almost perfect.

There's always a trade-off. Guess a class more often and recall goes up but precision goes down, and the
reverse.

## 6.4 F1: one number for both

**F1** combines precision and recall into one number between 0 and 1. It's a special average that stays
low if *either* one is low:

```
F1 = 2 × precision × recall ÷ (precision + recall)
Backdoor: 2 × 0.05 × 0.57 ÷ (0.05 + 0.57) ≈ 0.09
```

A simple average would give 0.31 and hide the problem. F1 says 0.09, which is honest.

## 6.5 Macro-F1 vs weighted-F1 (Decision D5)

We have 10 classes, so 10 F1 scores. Two ways to combine them:

- **Macro-F1:** a plain average. **Every class counts equally**, so Worms (44 test rows) counts as much as
  Normal (37,000).
- **Weighted-F1:** each class counts by how many rows it has, so big classes dominate.

| Our Random Forest | Score |
|---|---|
| Accuracy | 0.695 |
| Weighted-F1 | 0.745 |
| **Macro-F1** | **0.512** |

Same model, same predictions, very different numbers. Weighted-F1 looks better because the big classes
(Generic, Normal) are done well. Macro-F1 is lower because it doesn't let the rare classes hide.

**D5, our choice:** **macro-F1 is our headline number**, always reported with per-class F1 and the confusion
matrix. We also report accuracy and weighted-F1, because many papers do and we want to be comparable.
"Always Normal" gets macro-F1 **0.06**, which shows exactly how useless it is.

## 6.6 Cheat sheet

| Metric | Question it answers | Fooled by imbalance? |
|---|---|---|
| Accuracy | How often is it right overall? | **Yes, badly** |
| Precision (per class) | When it says X, is it really X? | — |
| Recall (per class) | Of all real X, how many did it find? | — |
| F1 (per class) | Balance of the two, for one class | — |
| Weighted-F1 | Average F1, big classes count more | Partly |
| **Macro-F1** | Average F1, all classes equal | **No** — our headline |
| Confusion matrix | Exactly which mistakes? | No — shows everything |

---

## Check yourself

1. A model gets 95% accuracy on data that's 95% normal. What should you suspect?
2. Explain precision and recall to your grandmother using a smoke alarm.
3. Why is Backdoor's F1 (0.09) so much lower than the simple average of its precision and recall?
4. Why is our weighted-F1 higher than our macro-F1?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-11-27, Claude, an expected question):** For an IDS, which matters more, precision or recall?
**A:** It depends on the cost. Missing a real attack (low recall) can mean a break-in. Too many false alarms
(low precision) means analysts stop trusting the system and ignore it. Real security teams usually want
high recall on dangerous attacks with an acceptable number of false alarms. That's why we show both and
don't hide behind one number.
