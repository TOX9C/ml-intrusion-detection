# Lesson 12 — Tuning the model's settings

**Goal:** understand what "tuning" is, how we did it fairly, and why it barely helped. That's a useful
result too.
Notebook: `ml-ids/notebooks/07_tuning.ipynb`. Code: `src/tuning.py`. Read Lessons 9 and 10 first.

---

## 12.1 Parameters vs hyper-parameters

- **Parameters** are what the model *learns* from data: the questions inside each tree, like
  "is `sbytes` > 500?".
- **Hyper-parameters** are choices *we* make *before* training: how many trees, how deep they can go, how
  fast they learn.

**Tuning** means trying different hyper-parameters and keeping the best ones.

## 12.2 XGBoost's main knobs

| Knob | Plain English |
|---|---|
| `n_estimators` | how many trees are built one after another |
| `max_depth` | how many yes/no questions one tree may ask in a row (deeper = more detailed, more risk of memorizing) |
| `learning_rate` | how big a correction each new tree makes (small = careful, needs more trees) |
| `min_child_weight` | how much evidence a tree needs before it splits (stops it chasing single odd rows) |
| `subsample` / `colsample_bytree` | each tree sees only part of the rows / features, which adds variety, like a Random Forest |

## 12.3 Random search: not trying everything

All combinations of our options would be **1,620** settings × 3 folds, which is days of computing. Instead we
tried **15 random combinations plus the default**. That's called **random search**. It works well because
only one or two knobs usually matter, and random picks cover their values quickly.

Same fair method as Lessons 9 and 10: **cross-validation picks the winner, and the test set only reports**. We
used the test set for exactly two models, the default and the winner.

## 12.4 The result

| | Default | Best by CV (#15) |
|---|---|---|
| Settings | 300 trees, depth 8, rate 0.1 | 600 trees, depth 6, rate 0.03, min_child_weight 3 |
| CV macro-F1 | 0.628 | **0.640** |
| **Test macro-F1** | **0.535** | 0.531 |

Chart: `figures/14_tuning.png`.

**Tuning won on cross-validation (+0.012) and lost slightly on the test set (−0.004).**

## 12.5 Why each result happened

**Why the top settings tie.** The best 4 settings are within 0.0025 of each other and look quite different
(depth 6 or 12, 300 or 600 trees). Many roads lead to the same place, so the model is near what this data
allows.

**Why the gain disappeared on the test set.** +0.012 is about the size of the normal wobble between folds
(0.015). The test set is also sampled differently from training (Normal 32% vs 45%), which shifts every
score by about 0.1. A small CV gain can easily vanish under that shift.

**Why we still use the tuned settings.** The rule, fixed in advance, says CV picks. Going back to the default
*because the test set liked it* would be choosing by test. It would also make our reported number look 0.004
better, unfairly. We report the less flattering **0.531**.

**Which knob mattered.** `min_child_weight = 3` (a bit of evidence before splitting) was best. A learning rate
of 0.2 was worst (too big a correction). Everything else moved the score by about 0.01.

## 12.6 The big lesson

| What we changed | How much macro-F1 moved |
|---|---|
| How we handled rare classes (Lesson 9) | up to **0.07** |
| Which features / TTL (Lesson 10) | about **0.03** |
| XGBoost's knobs (this lesson) | about **0.01** |

**On this problem, how you treat the data matters more than fine-tuning the model.** That's a mature
conclusion, and examiners like hearing it backed by numbers.

> Say it in the meeting: *"We tuned 16 settings with cross-validation. The best gained 0.012 on CV but
> nothing on the test set, so the defaults were already near the limit. Data decisions mattered 3–7 times more
> than tuning."*

---

## Check yourself

1. What's the difference between a parameter and a hyper-parameter?
2. Why random search instead of trying every combination?
3. Tuning lost on the test set. Why do we still use the tuned settings?
4. What mattered more on this project, data decisions or model tuning?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-12-03, Claude, an expected question):** Isn't it embarrassing to report that tuning didn't help?
**A:** No, it's a finding. It tells the reader the limit isn't the model's settings. It's the data (Lesson
10's ceiling and the train/test shift). Reporting only the experiments that "worked" is called *cherry-picking*,
and examiners know to look for it.
