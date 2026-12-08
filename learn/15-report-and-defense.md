# Lesson 15 — The report, the meeting, and the defense

**Goal:** turn everything into a story you can tell in 15 minutes, and answer the hard questions calmly.
Files: `report/REPORT.md` (and `.docx`), `slides/`, all figures in `ml-ids/figures/`.

---

## 15.1 The whole project in 60 seconds (memorize this)

> "We trained machine-learning models to recognize network attacks from flow records, using UNSW-NB15 with its
> official split. We were strict about honesty: nothing learned from the test set, every choice made by
> cross-validation, and macro-F1 instead of accuracy. Our final XGBoost model reaches macro-F1 0.53, against a
> best-possible 0.77 on this data, and catches 99% of attacks as an alarm. We showed that two attack types can't
> be separated in this dataset at all, that data decisions mattered far more than tuning, and that the model
> leans on a lab artefact (TTL) for normal traffic, though it doesn't need it. The same recipe scores 0.996 on
> CIC-IDS2017, but a zero-day test shows what that number does and doesn't mean."

## 15.2 The story arc (one slide or report section each)

1. **Problem:** rules miss attack variants, so learn attacks from data. *(Lesson 1)*
2. **Data:** UNSW-NB15. Show the class chart and the problems we found. *(Lessons 3–4, figures 01–04)*
3. **How we measure:** why accuracy lies, so macro-F1. *(Lesson 6, figure 05)*
4. **Baselines:** Random Forest 0.51; the Backdoor problem. *(Lesson 7, figures 06–07)*
5. **Fixing imbalance:** 8 setups, square-root weights win. *(Lesson 9, figure 08)*
6. **The ceiling:** 0.765 is the best possible; where the room is. *(Lesson 10, figure 11)*
7. **Features and tuning:** top 30; tuning didn't help, and that's a finding. *(Lessons 10, 12, figures 12, 14)*
8. **Final model and explanations:** 99% of attacks caught; what drives each class. *(Lesson 13, figures 15–17)*
9. **Second dataset:** 0.996, and why that's not the whole truth. *(Lesson 14, figures 18–19)*
10. **Limitations and future work.**

## 15.3 Who presents what (suggested)

| Part | Person | Lessons to master |
|---|---|---|
| 1–3 (problem, data, metrics) | B (data person) | 1, 3, 4, 6 |
| 4–7 (experiments) | A (pipeline person) | 5, 7, 9, 10, 11, 12 |
| 8–10 (final, second dataset, limits) | C (research person) | 2, 13, 14 |

**Everyone** must be able to answer the questions in 15.5. The examiner may ask anyone anything.

## 15.4 Using the report draft

`report/REPORT.md` is a complete draft built from our results. **It's a draft, not your submission.**
1. Check your university's rules on AI assistance and disclose it if required.
2. Each person rewrites the chapters for their part in their own words. If you can't explain a sentence, find
   it in the lessons first.
3. Fill in the names, university and dates, and complete the references (open each one).
4. Regenerate the Word file after editing: `python report/build.py` (it makes `report/REPORT.docx`).

## 15.5 Hard questions, with answers

**"Why is your accuracy only 72% when papers report 99%?"**
Those papers usually use random splits (duplicates on both sides), resample before splitting, or report accuracy
only. We use the official split and macro-F1. Our same recipe scores 0.9999 accuracy on CIC-IDS2017, so we *can*
produce 99%. On UNSW-NB15 the honest number is lower, and we measured why: the ceiling is 0.765.

**"Why not deep learning?"**
On tabular data tree ensembles match or beat neural networks (Grinsztajn et al., NeurIPS 2022), train in
minutes, and can be explained with SHAP. Our analysis also shows the limit is the data (the ceiling), not
model capacity.

**"How do you know you didn't leak test data?"**
Everything learned is inside a pipeline fitted on train only. Every choice was made by cross-validation on
train, with identical rows kept in one fold, and the rules were fixed before each experiment. We even caught
and fixed a subtle leak in our own feature-selection folds (Lesson 10).

**"Is your model cheating with TTL?"**
It *uses* TTL, especially for recognizing normal traffic (SHAP shows that). But removing every TTL feature costs
only about 0.01 of macro-F1, so it doesn't *need* it. We report this as a limitation.

**"Why are Analysis and Backdoor so bad?"**
Most of their flows are identical to Exploits or DoS flows with a different label. No model can separate
identical inputs: their best possible F1 is 0.16 and 0.19.

**"Why didn't you choose top-20 features? It had a better test score."**
Choosing by test score would make that score optimistic. Our rule, fixed before the experiment, picked the
smallest set within 0.01 of the best *cross-validation* score.

**"Would this work on a real network?"**
Not out of the box. Both datasets are lab traffic, and the zero-day test shows a supervised model struggles with
attacks it never saw. A real deployment needs retraining on local traffic and an anomaly detector for unknown
attacks. That's our future work.

**"What's your contribution if others already did ML-IDS?"**
An honest, reproducible evaluation: a leakage-safe pipeline, a ceiling analysis that explains the remaining
error, controlled comparisons showing data decisions matter more than tuning, shortcut checks, explanations,
and a second dataset with a zero-day test. Most student projects just report 99% accuracy.

**"Why square-root weights? Isn't that arbitrary?"**
It's the middle point between no weighting and fully balanced weighting. We compared all of them (plus SMOTE)
with cross-validation, and it won in both models.

## 15.6 Meeting-day checklist

- [ ] Everyone has run notebooks 01–09 at least once on their own laptop or Colab.
- [ ] Everyone can say 15.1 without notes.
- [ ] Slides use the figures from `ml-ids/figures/` (don't redraw them).
- [ ] One rehearsal with a teammate playing the supervisor, using 15.5.
- [ ] Bring the list of questions for the supervisor (TEAM-PLAN §8).

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-12-03, Claude, an expected question):** The report was drafted by an AI. Is that allowed?
**A:** It depends on your university's rules, so check them and disclose AI use if required. Either way, treat
the draft as a detailed outline of *your* results. Rewrite it in your own words, and make sure you can defend
every sentence. That's what the lessons are for.
