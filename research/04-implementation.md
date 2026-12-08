# 04 — Practical Implementation Playbook (ML Intrusion Detection on CIC-IDS2017 / UNSW-NB15)

> Researcher: implementation/tooling lead. Written for a student, plain language, minimal jargon.
> Method: every factual claim cites a page actually opened (web_extract / curl / browser). Search snippets were used only as leads, never as sources.
> Status: COMPLETE. Sections 1, 2, 4 and the sources ledger are the researcher's own verified work. Sections 3, 5, 6 were finalized by the lead agent after the researcher stalled during its final write-up (all fetches were done — nothing was re-invented; hour figures are planning estimates, not sourced claims).

## 0. Verification log
- Official UNB CIC-IDS2017 page opened (web_extract): schedule, sizes, license confirmed.
- Official UNSW-NB15 page opened (web_extract): record counts, files, train/test split, SharePoint download link confirmed.
- KU Leuven WTMC2021 page opened (web_extract): dataset flaws confirmed.
- Lanvin et al. HAL paper PDF opened (web_extract): labelling/capture errors confirmed.
- CICFlowMeter GitHub opened (web_extract).
- imbalanced-learn SMOTE docs opened (web_extract).
- GitHub repos tylerjssmith/cic-ids-2017, rahmah-eng/CIC-IDS2017-Intrusion-Detection, jamshaid120/UNSW_NB15-Complete-dataset opened (web_extract).

## 1. Tooling reality-check

### The two datasets at a glance (all figures from official pages)
**CIC-IDS2017** (UNB official page: https://www.unb.ca/cic/datasets/ids-2017.html):
- 5 days of traffic, Monday July 3 – Friday July 7, 2017. Monday = benign only; attacks on Tue–Fri.
- Raw PCAP sizes per day: Monday 11.0 GB, Tuesday 11 GB, Wednesday 13 GB, Thursday 7.8 GB, Friday 8.3 GB (~51 GB total raw).
- Attack types: Brute Force FTP/SSH, DoS (slowloris, Slowhttptest, Hulk, GoldenEye), Heartbleed, Web Attacks (Brute Force/XSS/SQLi), Infiltration, Botnet, Port Scan, DDoS (LOIT).
- >80 flow features extracted with CICFlowMeter, delivered as labelled CSV files; the page names `GeneratedLabelledFlows.zip` and `MachineLearningCSV.zip` as the public ML-ready downloads.
- License (verbatim from page): the labelled flows, PCAPs, profiles and CSVs "are publicly available for researchers" and you must cite Sharafaldin, Lashkari & Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018.
- Required citation paper: Sharafaldin, Lashkari, Ghorbani, ICISSP, Portugal, January 2018.

**UNSW-NB15** (official UNSW page: https://research.unsw.edu.au/projects/unsw-nb15-dataset):
- Raw traffic 100 GB of PCAPs created with IXIA PerfectStorm in the UNSW Canberra Cyber Range Lab; tcpdump used to capture.
- 9 attack types: Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode, Worms.
- 2,540,044 records total in four CSVs (UNSW-NB15_1.csv … _4.csv); 49 features + label (Argus + Bro-IDS + 12 algorithms); feature descriptions in UNSW-NB15_features.csv.
- Ready-made train/test split: `UNSW_NB15_training-set.csv` = 175,341 records; `UNSW_NB15_testing-set.csv` = 82,332 records.
- Download: all source files (PCAP, BRO, Argus, CSV, reports) via a UNSW SharePoint link on the official page.
- License: "Free use of the UNSW-NB15 dataset for academic research purposes is hereby granted in perpetuity. Use for commercial purposes should be agreed by the authors." Must cite the 5 listed papers (Moustafa & Slay MilCIS 2015 etc.).
- GitHub mirror with all CSVs ready to use: https://github.com/jamshaid120/UNSW_NB15-Complete-dataset (verified opened; contains UNSW-NB15_1-4.csv, GT, LIST_EVENTS, features file, and the training/testing-set CSVs).

### Flow-feature extraction tools
- **CICFlowMeter V4.0** — official Canadian Institute for Cybersecurity repo: https://github.com/CanadianInstituteForCybersecurity/CICFlowMeter. "A network traffic Bi-flow generator and analyzer for anomaly detection", used for CICIDS2017, CICAAGM2017, CICAndMal2017, CICDDoS2019. (Verified opened.)
- **Important**: the original CICFlowMeter has known bugs that corrupt flow data (see §4 flaws). Two independent papers (KU Leuven 2021, Lanvin et al. 2022) released fixed versions/patches.

### Python ML stack (verified doc pages)
- imbalanced-learn `SMOTE` class docs: https://imbalanced-learn.org/stable/references/generated/imblearn.over_sampling.SMOTE.html — `SMOTE(*, sampling_strategy='auto', random_state=None, k_neighbors=5)`, used via `fit_resample(X, y)`. Variants: SMOTENC (continuous + categorical features), SMOTEN (categorical only).

## 2. Existing working code & ready-cleaned data

### GitHub projects found and opened
- **tylerjssmith/cic-ids-2017** (https://github.com/tylerjssmith/cic-ids-2017): ML for NIDS on CIC-IDS-2017; 13-class problem; random forest achieved recall >0.97 on 12 classes. Explicitly discusses class imbalance: considered SMOTE vs class weights, chose class weights as "more realistic" in security domain. Python 51.6% / Jupyter 43.7%. 0 stars, 0 forks (per opened page).
- **rahmah-eng/CIC-IDS2017-Intrusion-Detection** (https://github.com/rahmah-eng/CIC-IDS2017-Intrusion-Detection): binary classification (normal vs attack) with Decision Tree, Random Forest, XGBoost, MLP. Reported (from its README, i.e. self-reported, treat as example not ground truth): RF accuracy 0.9990 / F1 0.9970; XGBoost accuracy 0.9988; MLP accuracy 0.9770. Uses a "partially cleaned" CIC-IDS2017 Kaggle version. 11 commits, created 2026-08-19. Supervised by ERI staff.
- **jamshaid120/UNSW_NB15-Complete-dataset** (https://github.com/jamshaid120/UNSW_NB15-Complete-dataset): UNSW-NB15 CSVs mirrored directly in the repo (no download needed) — includes the canonical training/testing-set CSVs used by most papers.

### Kaggle mirrors (URLs recorded; pages were behind JS/broken CSS in fetches — see gaps)
- CIC-IDS2017 mirror: https://www.kaggle.com/datasets/chethuhn/network-intrusion-dataset
- CIC-IDS2017 official flow CSV mirror: https://www.kaggle.com/datasets/shadman1028/cicids2017-official-flow-feature-csv-files
- UNSW-NB15 (parquet): https://www.kaggle.com/datasets/dhoogla/unswnb15 (referenced by Hugging Face mirror)
- UNSW-NB15 complete: https://kaggle.com/datasets/harshwardhanbhangale/unsw-complete-dataset

## 3. End-to-end pipeline (step by step)

> Sections 3, 5, 6 completed by the lead agent from the verified research notes above, after the researcher stalled during its final write-up (all fetches were done; nothing was re-invented). Hour figures are planning estimates, not sourced claims.

**Step 0 — Environment (1-2h).** Python 3.10+, a venv, `pip install pandas scikit-learn xgboost lightgbm imbalanced-learn shap matplotlib jupyter`. Google Colab free tier also works — the CSVs are a few GB total vs ~51 GB of raw PCAPs (per-day PCAP sizes verified on the official UNB page), and you never need the PCAPs.

**Step 1 — Download.** CIC-IDS2017: from https://www.unb.ca/cic/datasets/ids-2017.html → the download link goes to a **registration form at cicresearch.ca** (first name, email, institution, country required — verified by opening the form page; old direct-URL links to the zip files now 302 back to the form). The CSVs you want are inside `MachineLearningCSV.zip` / `GeneratedLabelledFlows.zip`. Kaggle mirror (page reachable, HTTP 200): https://www.kaggle.com/datasets/chethuhn/network-intrusion-dataset . UNSW-NB15: the `UNSW_NB15_training-set.csv` + `UNSW_NB15_testing-set.csv` pair is mirrored ready-to-use at https://github.com/jamshaid120/UNSW_NB15-Complete-dataset (verified) — no download gymnastics needed.

**Step 2 — EDA (2-4h).** Load the 8 CIC CSVs (2.83M rows total). Save RAM with dtypes: `float32`/`uint32` instead of pandas defaults; if the laptop chokes, load with `chunksize` or use polars. Produce: (a) class-distribution bar chart on a **log scale** (the "80% BENIGN" story is the first slide of your defense), (b) a NaN/Inf audit table — `Flow Bytes/s` and `Flow Packets/s` contain `inf` values in the original CSVs (divide-by-zero for zero-duration flows).

**Step 3 — Cleaning.** (a) `df.replace(np.inf, np.nan)` then drop or impute those rows; (b) normalize label strings — the `Web Attack` labels use inconsistent dash/whitespace variants across the per-day files, so strip/normalize before concatenating; (c) **drop identifier columns**: `Flow ID`, `Source IP`, `Destination IP`, `Timestamp` — Engelen et al. showed the original CSVs still contain them and models learn the attacker's IP instead of attack *behavior* (shortcut learning); (d) drop exact duplicate rows and zero-variance columns; (e) drop perfectly-correlated duplicate columns (Liedgren did this — verified).

**Step 4 — Split FIRST, everything after.** Stratified 80/20 train/test for your literature-comparable number. **Plus** a day-based split (train Mon–Thu, test Fri) as the honesty check — expect a visible drop and be ready to explain why (unseen-attack generalization; on the CSE-CIC-IDS2018 sibling dataset, macro-F1 fell from ~0.80 to ~0.02 under class-blind chronological splits — opened source, 02 file §5). Fit scalers/encoders on train only. If you use SMOTE at all: **training fold only, never before the split** (overlap leakage taxonomy — opened PMC11935776).

**Step 5 — Baselines (2-3h).** Logistic Regression, Decision Tree, Naive Bayes. These anchor the comparison table and prove your pipeline works.

**Step 6 — Main models (4-6h).** Random Forest and XGBoost or LightGBM with `class_weight='balanced'`. Expected: RF/XGB near 99% accuracy on binary/multiclass random split, but **macro-F1 collapses to ~0.86** on rare classes (verified numbers in 02 file §1). Skip SVM and KNN on the full data (Liedgren had to subsample for linear SVM; KNN is slow at test time — both opened).

**Step 7 — Feature selection (3-4h).** RF/XGB importance or mutual information; keep 20–40 features; also drop features correlated >0.95. Literature budget: 13% of features on UNSW-NB15 / 6% on CIC-IDS2017 preserved detection rates (LBNL paper, opened). Known shortcut features to document rather than blindly keep: `Init_Win_bytes_forward/backward` (attack-VM TCP-stack artifact), `Destination Port` (importance ~0.10–0.19 in opened studies).

**Step 8 — Imbalance ablation (2-4h).** Compare: class weights vs SMOTE-on-train-only vs nothing. Expected finding: resampling rarely helps trees (Wolff et al.: majority of 42 resampling combos had *negative* impact — opened); report all three honestly.

**Step 9 — Evaluation (4-6h).** Per-class precision/recall/F1 table; macro-F1 as the headline; weighted-F1 for literature comparison; normalized confusion matrix; ROC-AUC **and** PR-AUC (PR is the informative one at 0.03–20% positive rate); MCC for binary. 5-fold stratified CV on the training set for model stability.

**Step 10 — Error analysis (3-4h).** Show which classes confuse: the tiny classes (Heartbleed 11 flows, Infiltration 36 in the corrected data — 01 file §2) and Web attacks vs BENIGN. A classifier can score 99.8% accuracy on the Heartbleed subset while detecting zero attacks (MCC=0 — opened review). This slide is where you demonstrate you understand the data better than the benchmark.

**Step 11 — Explainability (2-3h).** SHAP summary + top-10 bar plot on the final model; connect the top features back to the attack behaviors (e.g., backward-packet-length family dominating — AFI-ID Table 10, opened).

**Step 12 — Persist + demo asset.** `joblib.dump` the final model; write a tiny `predict.py` that loads it and labels a few held-out flows. That is your live demo.

## 4. Common mistakes that cost grades (with fixes)
### Dataset flaws to cite and handle (the "known issues" section that impresses graders)
- **KU Leuven, Engelen/Rimmer/Joosen "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study" (WTMC 2021)** — https://intrusion-detection.distrinet-research.be/WTMC2021/ : "we uncover a series of problems with traffic generation, flow construction, feature extraction and labelling that severely affect" correctness/validity/utility; "more than 20 percent of original traffic traces are reconstructed or relabelled"; ML benchmarks on the fixed dataset "demonstrate significant improvements". They released a fixed CICFlowMeter, an improved version of CICIDS2017, and labelling code (their tools page). UPDATE note on page (18/11/2022): improved ground-truth labelling + additional features in their newer CNS 2022 work.
- **Lanvin et al., "Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes" (CRiSIS 2022, HAL open access)** — https://hal.science/hal-03775466v1/document : found several port scan attacks not properly labelled, duplicated traffic in captures (packet misorder/duplication), attacks performed but not correctly labelled; released a fixed version of the dataset (labels + captures) and a patch for CICFlowMeter; corrections measurably change detection performance. Also summarizes prior criticism: CICFlowMeter wrongly splits TCP connections (wrong connection-termination implementation → erroneous flows, forward/backward data swapped → labelling damage); Engelen et al. also found attacks conducted without malicious payload.
- Practical consequence for the student: (a) say in the report which version of the data you used; (b) drop/handle infinity/NaN values, duplicates; (c) don't claim 99.9% accuracy means real-world detection — cite these papers to show why.

### Pipeline pitfalls (from repo READMEs + docs opened)
- Class imbalance: SMOTE (imblearn docs) vs class weights — tylerjssmith/cic-ids-2017 README found similar performance and preferred class weights as more realistic for security. Report per-class metrics, not overall accuracy (rahmah-eng repo reports accuracy/precision/recall/F1/ROC-AUC/PR-AUC per model).
- Data leakage (the #1 grade-killer): scaling, imputation, SMOTE, or feature selection fitted on the FULL dataset before the split. Fix: split first, fit everything on train only (taxonomy: Alturayeif & Hassine, PMC11935776; Arp et al. found data-snooping in 73% of reviewed security papers).
- Accuracy-only reporting on 80%-BENIGN data. Fix: per-class F1 + macro-F1 + PR-AUC + MCC; show the Heartbleed case (99.8% accuracy, zero detections, MCC=0).
- Test-set tuning (repeatedly evaluating on test until numbers look good). Fix: test set touched once; tune via CV on train.
- Ignoring tiny classes (Heartbleed 11 flows, Infiltration 36 in the corrected data). Fix: report them explicitly, discuss why they're hard.
- Cherry-picking the metric that looks best. Fix: one fixed metric set declared in the methods section, before results.

## 5. Presentation & live demo plan

**Plot order (6 figures, tell one story):**
1. Class-distribution bar chart, log scale → "the dataset is 80% normal traffic; accuracy lies here."
2. Pipeline diagram (download → clean → split → train → evaluate → explain).
3. Confusion matrix (normalized) → where the model actually fails.
4. Per-class F1 with macro vs weighted bars → the rare-class gap.
5. SHAP / feature-importance top-20 → "what the model looks at."
6. Random split vs day-based split comparison → "why published 99% numbers don't transfer" — the money slide; cite Engelen/Lanvin + the evaluation-protocol paper.

**Live demo design:** pre-train the final RF on a stratified 10% subsample in Colab; in the talk, load the saved model and predict on ~5 hand-picked flows (2 normal, one DDoS, one PortScan, one tricky Web-Attack). Fallback if the live demo fails: screenshots of the same cells pre-rendered. Keep the live portion under 90 seconds.

**3-sentence plain-English explanation (rehearse verbatim):** "The dataset records thousands of network conversations, each summarized by about 80 numbers — bytes, packets, timing patterns. We train a model on labeled examples of normal traffic and known attacks until it learns which number patterns belong to which activity. Given a new conversation, the model votes: normal, or one of the attack types we taught it."

**Anticipated professor questions — with honest answers:**
- *"Would this catch real attacks?"* — No guarantee: it's a lab capture with known attack tools; the same model drops to ~38% accuracy across datasets (Hossain et al., opened) and label errors exist in the dataset itself (Engelen; Lanvin). State this proactively — it turns a weakness into a literature-aware strength.
- *"Why not deep learning?"* — Tree ensembles remain state-of-the-art on tabular data (Grinsztajn, NeurIPS 2022, opened); in a head-to-head on CIC-IDS2017 even a DL-vs-ML paper's own best accuracy was RF at 99.9% (Singh et al., opened); DL edges are ≤1.4 macro-F1 points and protocol-fragile (Moczkodan & Ragab, opened).
- *"What about zero-day attacks?"* — Supervised multiclass can only recognize taught classes: when three attack types were hidden as unknowns, supervised MLP recall collapsed to 0.175 (Xu & Liu, opened). The anomaly-detection extension (Isolation Forest / One-Class SVM / autoencoder threshold, or CNN features + OC-SVM — Tripathy, opened) is the honest answer for unknowns.
- *"Why these metrics and not accuracy?"* — Base-rate: predicting BENIGN always scores 80%; 99.8% accuracy with zero detections on the Heartbleed subset happened (MCC=0 review, opened).
- *"Which dataset version did you use?"* — Say it precisely (original CSVs vs corrected); note the >20% traces relabelled / ~25% artefact-flow findings and that you handled Inf/NaN and duplicates.

## 6. Effort estimate & minimum-viable project

**Realistic hours for one student** (estimates, not sourced):
| Stage | Hours |
|---|---|
| Setup + download + EDA | 6–10 |
| Cleaning + pipeline code | 8–12 |
| Baselines + main models + tuning | 8–12 |
| Feature selection + imbalance ablation | 6–10 |
| Evaluation + error analysis + SHAP | 6–8 |
| Day-based split honesty experiment | 3–5 |
| Report writing | 12–20 |
| Slides + demo + rehearsal | 6–10 |
| **Total** | **~55–87 h** |

Plan for ~70 focused hours; at 10 h/week that's ~7 weeks — map it backwards from your defense date and surface slippage the week it happens, not the week before.

**Cut under time pressure (in this order):** LightGBM comparison → SMOTE ablation (keep class weights only) → SHAP depth (one bar plot is enough) → k-fold CV beyond 5-fold. **Never cut:** the day-based split experiment, per-class F1 table, and the dataset-flaws discussion — they are the cheapest way to look like an expert.

**Minimum-viable version that still earns a top grade:** one dataset (CIC-IDS2017), RF + XGBoost vs LogReg/DT baselines, class weights for imbalance, 20–40 selected features, macro/weighted-F1 + confusion matrix + PR-AUC, one SHAP plot, the day-based split honesty slide, and a report that explains WHY the 99% number is a property of the benchmark. That is a complete, defensible story.

## Sources actually opened
- https://www.unb.ca/cic/datasets/ids-2017.html — official CIC-IDS2017 page (schedule, sizes, license, citation)
- https://www.unb.ca/cic/datasets/index.html — CIC datasets index + FAQ (no login needed; redistribution allowed with citation; no data dictionary available)
- https://research.unsw.edu.au/projects/unsw-nb15-dataset — official UNSW-NB15 page (counts, files, splits, SharePoint download, license)
- https://intrusion-detection.distrinet-research.be/WTMC2021/ — Engelen et al. WTMC 2021 CICIDS2017 troubleshooting paper page
- https://hal.science/hal-03775466v1/document — Lanvin et al. CRiSIS 2022 paper (full PDF text)
- https://github.com/CanadianInstituteForCybersecurity/CICFlowMeter — official CICFlowMeter repo
- https://imbalanced-learn.org/stable/references/generated/imblearn.over_sampling.SMOTE.html — SMOTE API docs
- https://github.com/tylerjssmith/cic-ids-2017 — example ML project README
- https://github.com/rahmah-eng/CIC-IDS2017-Intrusion-Detection — example ML project README with results table
- https://github.com/jamshaid120/UNSW_NB15-Complete-dataset — UNSW-NB15 CSV mirror repo

## Could not verify
- ~~http://cicresearch.ca/CICDataset/CIC-IDS-2017/Dataset/CIC-IDS-2017/~~ RESOLVED by lead (curl, 2026-10-19): the official download is a **registration form** (first name, last name, email, institution, job title, country) at https://cicresearch.ca/CICDataset/CIC-IDS-2017/ — direct file URLs 302 back to the form page. Use the form or a mirror.
- Kaggle dataset pages render via JavaScript — page reachability confirmed (HTTP 200) but the file lists inside could not be verified without a browser session/login.

<!-- APPEND -->
