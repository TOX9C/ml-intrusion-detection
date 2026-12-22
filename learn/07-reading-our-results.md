# Lesson 7 — Reading our results

**Goal:** be able to explain *why* every score is what it is. This is what the supervisor will dig into.
Notebook: `04_baselines.ipynb`. Results: `ml-ids/results/baselines.csv`, `baselines_per_class_f1.csv`.

---

## 7.1 The main table (official test set, trained on all rows)

| Model | Binary accuracy | Binary macro-F1 | Multi-class accuracy | Multi-class macro-F1 |
|---|---|---|---|---|
| Logistic Regression | 0.867 | 0.863 | 0.620 | 0.356 |
| Decision Tree | 0.862 | 0.856 | **0.724** | 0.489 |
| Random Forest | **0.892** | **0.889** | 0.695 | **0.512** |
| *"Always Normal" (no model)* | *0.449* | — | *0.449* | *0.062* |

## 7.2 Why binary (0.89) is so much higher than multi-class (0.51)

Binary asks "is something wrong?". Multi-class asks "*what exactly* is wrong?". Many attack families
produce nearly identical flows (Lesson 1: they're often stages of the same attack). So the model often
**notices the attack but names the wrong family**. A DoS flow called "Backdoor" is a *wrong* answer in
multi-class but a *right* one in binary, because both are attacks.

## 7.3 Why the Decision Tree has higher accuracy but lower macro-F1

This is the best example of Lesson 6 in our own results.

- The tree is better on **Normal** (F1 0.83 vs 0.77). Normal is **45% of the test set**, so doing it well
  pushes accuracy up a lot.
- The forest is better on the **rare classes** (Worms 0.68 vs 0.50, Exploits 0.70 vs 0.66, and others).
  Rare classes hardly change accuracy, but they count fully in macro-F1.

If we picked models by accuracy, we'd choose the tree and get worse attack detection. That's the reason for D5.

Chart: `figures/05_accuracy_vs_macro_f1.png`.

## 7.4 Why Logistic Regression is last

It can only draw straight boundaries (Lesson 5). It does fine on binary (0.86), where a roughly straight
"attack vs normal" split exists, but collapses on multi-class (0.36), where telling families apart needs
combinations of features. The jump to the trees is our evidence that the problem is non-linear.

## 7.5 Per class: who's easy, who's hard (Random Forest)

| Class | F1 | Test rows | Why |
|---|---|---|---|
| Generic | 0.98 | 18,871 | Very distinctive flows (mostly DNS-based, same pattern repeated) |
| Reconnaissance | 0.85 | 3,496 | Scans have a clear shape: many small flows |
| Normal | 0.77 | 37,000 | Good precision (0.99), but 37% of normal flows get flagged as attacks, mostly as Fuzzers |
| Exploits | 0.70 | 11,132 | Large class with fairly clear patterns, but overlaps with Backdoor and DoS |
| Worms | 0.68 | 44 | Surprisingly OK for only 130 training rows; the test score is shaky with 44 rows |
| Shellcode | 0.40 | 378 | Catches most (recall 0.84), but many other flows get called Shellcode |
| Fuzzers | 0.37 | 6,062 | Looks like normal traffic; in training it shares 228 groups of identical rows with Normal |
| DoS | 0.25 | 4,089 | 58% are called Backdoor |
| Backdoor | 0.09 | 583 | The model calls far too many things Backdoor (precision 0.05) |
| Analysis | 0.01 | 677 | 59% are called Backdoor. Almost never correct |

**The Backdoor story, in one paragraph** (practise saying it): DoS, Analysis and Backdoor flows often have
*identical* features in this dataset. When the features are identical, the model has to pick one label.
Because of `class_weight="balanced"`, mistakes on rare classes cost more, and Backdoor is the rarest of
the three. So it picks Backdoor. That gives Backdoor high recall but terrible precision, and destroys DoS and
Analysis. This is a **consequence of our imbalance setting**, which is why the next experiment (D10) tests
other settings.

**The Normal → Fuzzers story:** in a real company, those would be **false alarms**. Fuzzers send odd but
harmless-looking traffic. In the *training* set some Fuzzers flows are identical to Normal ones (finding 3 in
Lesson 4).

> **Correction (2026-12-03, notebook 06):** we first wrote that some of this error can't be avoided. We then
> measured it: in the *test* set only 5 normal rows are identical to rows of another class. So the
> Normal → Fuzzers false alarms are **learnable**. A better model could reduce them. See Lesson 10.

Chart: `figures/06_per_class_f1_random_forest.png`.

## 7.6 Two experiments that answer "are you sure?"

**1. Do the duplicates matter?** We trained on both training sets:

| Random Forest, multi-class | Macro-F1 |
|---|---|
| All rows | 0.512 |
| Duplicates removed | 0.511 |

No real difference. **Decision:** train on all rows, as published papers do, so our numbers stay comparable.

**2. Is the model cheating with TTL?** We removed the TTL features (`sttl`, `dttl` and related) and
retrained:

| Random Forest | With TTL | Without TTL |
|---|---|---|
| Binary macro-F1 | 0.889 | 0.887 |
| Multi-class macro-F1 | 0.512 | 0.499 |

A small drop only. The model **doesn't depend** on the lab giveaway. Saying "we suspected a shortcut and
**tested** it" is a strong point in a meeting.

## 7.7 Is 0.51 good?

Compared with others on the **same official split**: a 2026 master's thesis reports multi-class macro-F1
**0.448**. A 2018 paper (Divekar et al.) reaches about **0.526** with Random Forest + SMOTE (we averaged their
per-class table). Our final 0.531 is level with that, so say "comparable to the best we found", not "better
than everyone". Many papers report 95–99% *accuracy*, but usually with random re-splits (inflated, Lesson 4) or
accuracy only (misleading, Lesson 6). Our number is lower-looking and **honest**. That's our contribution
story.

## 7.8 What this suggested for the next steps

> **Update 2026-12-03:** Steps 1 and 2 are done. See Lesson 9: XGBoost with square-root weights
> won (0.525), and the Backdoor over-guessing mostly went away.


1. **Class imbalance settings (D10):** the Backdoor effect suggests weighting is too strong. Test no
   weights, SMOTE, and partial weights.
2. **XGBoost:** usually stronger than Random Forest on table data.
3. **Feature selection (D8):** fewer features, same score, easier explanation.
4. **Maybe merge DoS + Analysis + Backdoor** into one class as an extra experiment, since the data can't
   tell them apart. This would be reported *alongside* the 10-class result, never instead of it.

---

## Check yourself

1. Why does the Decision Tree win on accuracy but lose on macro-F1?
2. Tell the Backdoor story in 3 sentences.
3. What did the TTL experiment prove?
4. Why might our 0.51 be *more* trustworthy than a paper's 99% accuracy?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-11-27, Claude, an expected question):** Normal precision is 0.99 but recall is 0.63. What does
that mean in plain words?
**A:** When the model says "this is normal", it's almost always right (0.99). But it only says "normal"
for 63% of the truly normal flows. The other 37% get flagged as some attack. So the system is cautious: it
rarely lets an attack through labeled as normal, but it raises a lot of false alarms.
