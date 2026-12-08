# Lesson 10 — The ceiling and feature selection (D8)

**Goal:** know the best score *any* model could reach on our data, where our remaining errors come from,
and how we chose which features to keep.
Notebook: `ml-ids/notebooks/06_ceiling_and_features.ipynb`. Code: `src/features.py`, `src/d8.py`.
Read Lesson 9 first.

---

## 10.1 The ceiling: why 100% is impossible

Imagine two flows with **exactly the same 42 numbers**, one labeled DoS and one labeled Exploits. The model
sees the same input twice, so it *must* give the same answer twice. At least one of them will be wrong,
whatever model we use.

So we measured the **ceiling**: for every group of identical test rows, pretend a perfect model answers
with the group's most common label. That's the best any model could do with these features.

| | Ceiling (perfect model) | Our model (Lesson 9) |
|---|---|---|
| Accuracy | 0.936 | 0.728 |
| **Macro-F1** | **0.765** | 0.525 |

**6.4% of test rows can never be right.** So 0.525 isn't "half of perfect". It's 0.525 out of a possible
0.765.

> Say it in the meeting: *"A perfect model on these features would reach macro-F1 0.765, because 6.4% of
> test rows are identical to rows of a different class. We're at 0.535."*

## 10.2 Where the room is, class by class

| Class | Ceiling | Ours | What it means |
|---|---|---|---|
| Shellcode | 1.00 | 0.42 | Lots of room: the errors are learnable |
| Fuzzers | 0.88 | 0.37 | Lots of room |
| Worms | 0.99 | 0.58 | Lots of room (but only 44 test rows) |
| DoS | 0.68 | 0.35 | Capped by rows identical to Exploits, but still room |
| Normal | 1.00 | 0.81 | The Normal → Fuzzers false alarms are learnable |
| Backdoor | 0.19 | 0.05 | **Nearly impossible** on this dataset |
| Analysis | 0.16 | 0.12 | **Nearly impossible**; we're already close to the ceiling |
| Generic, Recon, Exploits | 0.81–1.00 | 0.71–0.98 | Already close |

Chart: `figures/11_ceiling_per_class.png`.

**Two lessons from this:**
1. **Stop trying to fix Analysis and Backdoor.** Most of their rows are identical to Exploits or DoS rows.
   It's the dataset's limit, not ours.
2. **We corrected ourselves.** Lesson 7 said some Normal → Fuzzers errors "can't be avoided". The
   measurement says only 5 normal test rows are unavoidable. So those false alarms *can* be reduced, and
   that's where future work should go.

## 10.3 Feature selection: do we need all 42?

**Why fewer features:** faster training, an easier explanation ("the model looks at these things"), and
less chance of leaning on a lab giveaway.

We tested 5 sets with the Lesson 9 winner (XGBoost + square-root weights):

| Set | Features | CV macro-F1 | CV without TTL | Test macro-F1 |
|---|---|---|---|---|
| all | 42 | 0.628 | 0.617 | 0.525 |
| near-copies removed | 33 | 0.611 | 0.595 | 0.521 |
| **top 30** | **30** | **0.628** | 0.619 | **0.535** |
| top 20 | 20 | 0.617 | 0.601 | 0.554 |
| top 10 | 10 | 0.599 | 0.581 | 0.538 |

**The rule (fixed before running):** pick the smallest set within 0.01 of the best CV score.
→ **top 30.** Same score as all 42, with 12 fewer features.

Chart: `figures/12_feature_selection.png`.

## 10.4 Why each result happened

**Why "remove near-copies" was the worst.** Two columns can be 95% correlated *overall* and still differ in
the few cases that matter. Packets and bytes usually rise together, but an attack sending a few huge packets
breaks that pattern. Trees use exactly those exceptions. Correlation alone isn't a reason to drop a column.

**Why we didn't pick top20, even though its test score is best (0.554).** We'd be choosing by the test set
again (Lesson 9). The rule decided before we looked. top20 is a fair topic for team discussion (it's easier
to present), but we'd need a reason that doesn't use test scores.

**The mistake we caught in our own first run.** Our first cross-validation grouped rows that were identical in
**all 42** columns. But a model that sees only 10 columns treats many more rows as identical. Rows differing
only in the dropped columns were in both the study part and the quiz part. That flattered small sets: top10
scored 0.637 that way and 0.594 when grouped fairly. We fixed it, re-ran everything, and wrote it down. Finding
and admitting your own leakage is a strong point in a defense.

## 10.5 What the model looks at

Chart: `figures/13_feature_importance.png`. Two things stand out:

1. **The 3 TTL features carry about 41% of the decisions** (`sttl` alone 34%). Yet removing them costs only
   about 0.01. Both are true because **the same information is also elsewhere**: with TTL available the
   model takes the quickest signal, and without it the connection counts, service and byte sizes give nearly
   the same answer. TTL is *convenient*, not *necessary*.
2. **Next come behaviour features**, the `ct_...` counts of how many *recent* connections shared the same
   source, destination, port or service. Attacks are recognized by **patterns across many connections**,
   not just one strange flow.

**Honest limitation:** on a real network TTL values come from many different systems, so a model this keen
on TTL might behave differently there. The CIC-IDS2017 comparison (D2) is how we'll test that.

---

## Check yourself

1. Why can no model reach macro-F1 1.0 on this data?
2. Which two classes are nearly impossible, and why?
3. Why was removing correlated columns a bad idea here?
4. How can TTL carry 41% of the decisions but removing it cost only 0.01?
5. What was wrong with our first cross-validation, and how did we fix it?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-12-03, Claude, an expected question):** If the ceiling "peeks" at the test answers, isn't that
cheating?
**A:** It would be if it were our model. It isn't a model. It's a measuring stick, like asking "what would a
perfect student score on this exam, given that some questions have two correct-looking answers?" We never
use it to make predictions or choices. We only compare our real model against it.
