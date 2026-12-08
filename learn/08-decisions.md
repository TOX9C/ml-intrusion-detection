# Lesson 8 — All decisions, one card each

Every important choice in the project, in one place. Each card has: the question, what we chose, why,
what we rejected, what the supervisor might ask, and its status.
This is the detailed version of `TEAM-PLAN.md §2`. **When a decision changes, update both.**

Status key: ✅ decided · 🟡 decided, ask the supervisor to confirm · 🔵 open, waiting for the team or an experiment

---

## D1 — Which dataset? ✅🟡
- **Choice:** UNSW-NB15, official split (175,341 train / 82,332 test, 10 classes).
- **Why:** small enough for a laptop, clean, and the **official split** makes our numbers comparable and
  leak-free.
- **Rejected:** NSL-KDD/KDD99 (1999 traffic, withdrawn by its own host). CIC-IDS2017 as primary
  (documented label errors, about 2.8M rows).
- **He might ask:** "Why not the newest dataset?" → Newer isn't better if the labels are broken. We still use
  CIC-IDS2017 as a comparison (D2).
- **Learn it:** Lesson 3.

## D2 — A second dataset? ✅
- **Choice:** corrected CIC-IDS2017 (Engelen et al. 2021), same recipe, **nothing re-tuned**.
- **Result:** macro-F1 **0.996** (baseline 0.985, ceiling 1.0). Without `Dst Port`: 0.992.
- **Zero-day test:** with one family hidden from training, 0–35% of its flows raised an alarm. Supervised
  detection doesn't cover new attacks.
- **Rejected:** making it primary (artefact flows and mislabeled attacks found by Engelen 2021 and Lanvin 2022);
  using the uncorrected files.
- **He might ask:** "Why is CIC 99% and UNSW 53%?" → The ceiling: 1.0 vs 0.765. The data differs, not the model.
- **Learn it:** Lessons 3 and 14.

## D3 — What kind of task? ✅
- **Choice:** supervised multi-class (Normal + 9 families), plus binary (Normal vs Attack).
- **Why:** it's what the project description asks for.
- **Rejected:** anomaly detection (train on normal only). Kept as *future work* for unknown attacks.
- **He might ask:** "Can it detect new attacks?" → Not reliably, since it only learned known types. That's
  why anomaly detection is our future work.
- **Learn it:** Lesson 2.

## D4 — Which models? ✅
- **Choice:** baselines Logistic Regression and Decision Tree; main models Random Forest and XGBoost.
  **Update (D10):** XGBoost beat Random Forest in all 4 imbalance setups, so it's now our main model.
- **Why:** tree ensembles are state of the art on table data, fast, and explainable.
- **Rejected:** deep learning (≤1.4 F1 points of gain on this kind of data, more compute, harder to explain).
- **He might ask:** "Why not deep learning?" → Grinsztajn et al. (NeurIPS 2022): trees match or beat neural
  nets on tabular data. We can add one as a comparison.
- **Learn it:** Lesson 5.

## D5 — How do we measure? ✅🟡
- **Choice:** **macro-F1 as the headline**, plus per-class precision/recall/F1 and the confusion matrix.
  Accuracy and weighted-F1 also reported, for comparing with papers.
- **Why:** classes are very uneven. "Always Normal" scores 45% accuracy and macro-F1 0.06. Our own results
  show it matters: the Decision Tree wins on accuracy but loses on macro-F1.
- **Rejected:** accuracy alone (published models: 99.8% accuracy, zero Heartbleed attacks caught).
- **He might ask:** "Why not accuracy?" → Show the accuracy vs macro-F1 chart (`figures/05_accuracy_vs_macro_f1.png`).
- **Learn it:** Lesson 6.

## D6 — How do we split the data? ✅
- **Choice:** the official split. Everything learned (encoders, scalers, rare-category list) is learned
  from **train only**, and the test set is used once at the end.
- **Why:** random re-splits inflate scores (85–93% → 97–99%), and leakage is the number one grade-killer.
- **Rejected:** random 80/20 split; SMOTE or scaling before the split.
- **Learn it:** Lesson 4.

## D7 — How do we handle rare classes? ✅ (replaced by the D10 result)
- **Choice for now:** `class_weight="balanced"`.
- **Why:** a large study of 42 combinations found resampling usually hurts, so weights are the safer default.
- **What we learned since:** it causes over-guessing of Backdoor (precision 0.05). D10 tested the
  alternatives, and square-root weights won.
- **Learn it:** Lessons 5 and 7.

## D8 — Which features do we keep? ✅ (team: confirm top30 vs top20, see below)
- **Choice:** the **top 30 features** by Random Forest importance, ranked inside each training fold.
  Final pipeline: top30 → XGBoost + square-root weights. Test macro-F1 **0.535**.
- **How we chose:** 5 candidate sets (all 42, near-copies removed, top 30/20/10). The rule, fixed
  before running: the **smallest set within 0.01 of the best cross-validation score**. top30 = 0.628,
  all = 0.628, top20 = 0.617 (just outside), top10 = 0.599.
- **Rejected:** dropping >0.95-correlated columns (the original plan). It was the *worst* option (0.611),
  because near-copies still differ in the cases that matter. Choosing top20 because it has the best
  *test* score (0.554), which would be choosing by test.
- **TTL check:** every set loses only 0.010–0.017 without the TTL features. The model *uses* TTL (41% of
  its decisions) but doesn't *need* it.
- **Open for the team:** the rule says top30, but top20 is only 0.011 behind and is easier to present
  ("the model looks at 20 things"). Keeping the rule is the honest default. Changing the rule now would
  have to be justified *without* looking at test scores.
- **He might ask:** "Why these features?" → Show `figures/13_feature_importance.png`: TTL first (a known
  lab artefact we tested), then the connection-count features.
- **Learn it:** Lessons 5 and 10.

## D9 — Tools ✅
- **Choice:** Python, pandas, scikit-learn, XGBoost, matplotlib; Google Colab plus a shared GitHub repo.
- **Why:** free, standard, and everyone gets the same environment.

## D10 — Which imbalance method wins? ✅
- **Question:** no weighting, balanced weights, SMOTE (train only), or partial (square-root) weights?
- **How we chose:** stratified, duplicate-aware 3-fold **cross-validation on the training data**. The test
  set was used only to report.
- **Choice:** **XGBoost with square-root class weights** is our main multi-class model.
  CV macro-F1 0.643 (best of 8); test macro-F1 **0.525** (notebook 04: 0.512).
- **Why:** "balanced" overshoots (the model shouts Backdoor), "none" ignores rare classes (Worms F1 0.25),
  and SMOTE adds confusion. The square-root middle ground fixed DoS (F1 0.25 → 0.35) and Analysis
  (0.01 → 0.12).
- **Rejected:** choosing by test score (leakage); SMOTE (worse in both models, as the literature predicted).
- **He might ask:** "How did you choose the model?" → Cross-validation on train, grouped so duplicates
  never sit in both halves. Show `figures/08_imbalance_experiment.png`.
- **Homework answers:** "none" has the *highest* accuracy (0.76) and "balanced" the lowest (0.70), while
  macro-F1 goes the other way.
- **Team guesses (for the record):** _(add yours here)_
- **Learn it:** Lesson 9.

## D11 — XGBoost's settings ✅
- **Choice:** the random-search winner (600 trees, depth 6, learning rate 0.03, min_child_weight 3,
  subsample 0.85), chosen by cross-validation out of 16 settings.
- **Result:** CV 0.628 → 0.640, but test 0.535 → 0.531. **No reliable gain**, and we report it as such.
- **Why we keep it anyway:** the rule (CV picks) was fixed in advance. Switching back because the test set
  preferred the default would be choosing by test.
- **Lesson:** data decisions moved macro-F1 3–7× more than tuning did.
- **Learn it:** Lesson 12.

## Decisions already settled by experiment
- **Duplicates:** train on all rows (0.512 vs 0.511 without duplicates, no difference). Lesson 7.
- **TTL features:** keep them; removing them barely changes the score (0.499), so the model isn't
  cheating. Lesson 7.

---

## Questions & answers

> Questions about any decision go here. Start with the decision number, e.g. **Q (date, name) [D5]:** ...

**Q (2026-11-27, Claude, an expected question) [D1]:** What if the supervisor insists on CIC-IDS2017?
**A:** That's fine. The pipeline is the same, only the loader changes, and the corrected CIC-IDS2017 is
already downloaded. We'd mention its known label problems and that we use the corrected version.
