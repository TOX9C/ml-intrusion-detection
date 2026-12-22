# PROJECT STATE — Graduation Project

**Topic (confirmed 2026-10-19):** Machine Learning-Based Intrusion Detection for Cybersecurity
**Description:** ML/AI for detecting malicious network activity; labeled dataset (CIC-IDS2017 or UNSW-NB15); preprocessing, feature selection, ML models distinguishing normal traffic from attack categories.

## Key facts
- Project folder: ~/Documents/graduation-project/ (research subfolder: 4 stream files + EXPERT-BRIEF.md + PDF)
- Research phase: DONE 2026-10-19 (~4h, 50 verified sources) — see research/EXPERT-BRIEF.md
- Recommended build: UNSW-NB15 official split primary + CIC-IDS2017 comparison; RF + XGBoost vs LogReg/DT baselines; macro/per-class F1 + PR-AUC + MCC; class weights; day-based split honesty experiment; SHAP
- Dataset downloads: UNSW via GitHub mirror (jamshaid120/UNSW_NB15-Complete-dataset); CIC-IDS2017 via Kaggle mirror (dhoogla/cicids2017) or cicresearch.ca registration form
- Effort estimate: ~55–87h total; plan ~70h

## Milestones
- [x] 2026-10-19: Topic confirmed. Deep research completed (4 parallel streams, 50 verified sources). EXPERT-BRIEF delivered (MD + PDF).

## Open items / unknowns
- [x] Defense EXISTS (مناقشة, user confirmed 2026-10-26) — expected "end of year", official date still unknown. Working placeholder: ~Dec 20, 2026.
- [x] Supervisor's specific requirements — user says NONE were given (2026-10-25). Building to a strong default standard. To confirm with supervisor when convenient: report language (EN/AR), length/format/template, presentation yes/no.
- [ ] University's report language — assumed English unless told otherwise

## Build schedule (78h plan mapped to placeholder defense ~Dec 20, 2026 — re-plan the moment the official date lands)
| Week | Dates | Milestone (Steps per research/04-implementation.md) | Hours |
|---|---|---|---|
| 1 | Oct 26 – Nov 1 | Environment + data download + EDA (Steps 0–2) | 8–10 |
| 2 | Nov 2–8 | Cleaning + pipeline + baselines (Steps 3–5) | 10 |
| 3 | Nov 9–15 | Main models (RF/XGBoost) + feature selection (Steps 6–7) | 10 |
| 4 | Nov 16–22 | Imbalance ablation + full evaluation + error analysis (Steps 8–10) | 10 |
| 5 | Nov 23–29 | Day-split honesty experiment + SHAP + model persistence (Steps 11–12) | 8 |
| 6 | Nov 30 – Dec 6 | First full report draft (PDF, English) | 12 |
| 7 | Dec 7–13 | Slides + demo + rehearsal; report final | 10 |
| 8 | Dec 14–20 | Buffer: dry run, polish, contingency | ~6 |

RISK MATH (2026-10-26): placeholder defense = 55 days / 7.9 weeks away → 78h plan needs 9.9 h/week. If the official date is EARLIER than Dec 20 or he starts later than Nov 1, hours/week rises fast (e.g. starting Nov 15 → 15.6 h/week = likely scope cut needed).

## 2026-11-24 update — TEAM of 3
- Now a 3-person team (mixed skills). Next checkpoint: supervisor progress meeting ~Dec 12 (show decisions + early progress).
- **TEAM-PLAN.md is the active plan** (roles, timeline Nov 24–Dec 12, meeting deck, verified links, real baseline numbers).
- jamshaid120 UNSW mirror has train/test files SWAPPED — use Nir-J raw URLs (TEAM-PLAN §11).

## Next step
START-HERE.md (written 2026-10-26) is the entry point — user had zero context; it gives the mental model + first-week learning path (StatQuest videos, dataset skims, hands-on EDA). Research phase complete; build phase begins with Week 1 (Steps 0–2, research/04-implementation.md): UNSW-NB15 download + EDA.

## 2026-11-25 — build started (ml-ids/)
- Steps 0–3 DONE: env (Python 3.13 venv), download+verify, EDA (4 figures), cleaning (3 parquet files). 9 pytest checks pass.
- Key data findings: 39% train duplicates (Generic 90%), 17% rows with identical features but different labels, sttl shortcut, id leaks class order, 10.4% test rows also in train.
- Corrected CIC-IDS2017 (CNS2022 improved zip, 5 day CSVs, 1.15 GB unzipped) downloaded to ml-ids/data/raw/cicids2017/ — not yet processed.
- Git repo initialised in ml-ids/, nothing committed yet. Next: notebook 04 baselines on train_clean vs train_clean_dedup.
- 2026-11-25 later: notebook 04 baselines DONE. RF best: binary acc 0.892 / macro-F1 0.889; multi-class acc 0.695 / macro-F1 0.512. LogReg 0.356, DT 0.489 macro-F1. Dedup: no effect (0.511). TTL features removed: 0.499 (no shortcut dependence). Normal→Fuzzers 30% (false alarms); DoS/Analysis→Backdoor ~58% (class-weight side effect). 19 tests pass. Next: XGBoost, tuning via CV, feature selection, class-weight vs SMOTE ablation.


## 2026-12-03 — notebook 05: rare classes + XGBoost (D10)
- Added XGBoost (`XGBWithLabels` wrapper) and weighting options none/balanced/sqrt/smote to `src/models.py`;
  duplicate-aware stratified CV in `src/evaluate.py`; experiment runner `src/d10.py`. 36 tests pass.
- 8 setups, chosen by 3-fold CV on train: **XGBoost / sqrt** wins (CV 0.643, test macro-F1 0.525 vs 0.512).
  Order sqrt > balanced > smote > none in BOTH models. SMOTE never helped.
- DoS F1 0.25 → 0.35, Analysis 0.01 → 0.12; Backdoor precision ≤ 0.06 in every setup (identical rows).
- Accuracy: "none" highest (0.76), "balanced" lowest (0.70) — opposite of macro-F1.
- Figures 08–10. Course: new `learn/09-the-imbalance-experiment.md`; D10 card + TEAM-PLAN §2 updated.
- Next: measure impossible error (identical features, different labels), D8 feature selection, XGBoost tuning via CV.

## 2026-12-03 — notebook 06: ceiling + feature selection (D8)
- Ceiling (`best_possible_predictions`: majority label per group of identical test rows): macro-F1 **0.765**,
  accuracy 0.936; 6.4% of test rows unavoidable. Analysis ceiling 0.16, Backdoor 0.19, DoS 0.68.
  Normal→Fuzzers is NOT identical-row error (5 rows) → learnable; lesson 7 corrected.
- D8: 5 sets × with/without TTL, CV grouped on top-10-column identity (first run grouped on all 42
  columns and flattered small sets: top10 0.637 vs 0.594 fair). Rule (smallest within 0.01 of best CV) →
  **top30** (0.628 = all 0.628). Decorrelated worst (0.611). TTL removal −0.010…−0.017 everywhere.
  Final pipeline top30 → XGBoost/sqrt: test macro-F1 **0.535**. TTL = 41% of importance, sttl 34%.
- Figures 11–13. 47 tests pass. Course: lesson 10, D8 card (team to confirm top30 vs top20).
- Next: XGBoost hyper-parameter tuning via the same CV; CIC-IDS2017 comparison (D2).

## 2026-12-03 — notebooks 07–09, report, slides (project complete to draft stage)
- 07 tuning (D11): 16 settings by random search; CV 0.628→0.640 but test 0.535→0.531 (kept by rule). Data
  choices moved macro-F1 3–7× more than tuning.
- 08 final: macro-F1 0.531 (ceiling 0.765); alarm view 99.2% attacks caught, 35% false-alarm rate; rows seen in
  train score lower (0.40) than new (0.55); SHAP: Normal←sttl (artefact), Generic←service, Shellcode←
  ct_src_dport_ltm; ~15k flows/s; model saved to ml-ids/models/final_model.joblib (gitignored).
- 09 CIC-IDS2017 corrected (2.09M flows, own grouped 2/3–1/3 split): recipe 0.996, RF 0.985, ceiling 1.0;
  no Dst Port 0.992; zero-day (family held out): DDoS 35% alarmed (as DoS), PortScan/BruteForce/Bot ≈0%.
- Lessons 11–15 added (code, tuning, final, CIC, report+defense). Report draft report/REPORT.md + .docx
  (python report/build.py). Slide deck (15 slides): https://claude.ai/artifact/5arPKKT3RyK4f9HikCi23A
- Not done (needs the team): names/university placeholders, rewriting the report in own words, git commit/push.

## 2026-12-22 — supervisor meeting tomorrow, conference ahead
- Conference in about 20 days or less, two rounds: judges give points and requested changes after round one.
- Learning site rewritten: short visual lessons in `learn/lessons/*.html`, built by `learn/build_site.py` into
  self-contained files in `learn/html/`. The `.md` lessons stay as the long version.
- Comparison with published work corrected: on the official split, Saini 2026 = 0.448 and Divekar 2018 = ~0.526
  (averaged by us), ours 0.531. On the pooled random split of Mezher 2026 (`src/pooled.py`): ours 0.619, theirs 0.592. Claim "comparable to the best found", not "best".
- XGBoost stopped loading on the Mac because Homebrew's `libomp` is gone. Fix: `brew install libomp`.
