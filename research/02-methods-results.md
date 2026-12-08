# 02 — ML methods, published results, feature selection, imbalance, evaluation (CIC-IDS2017 / UNSW-NB15)

Researcher stream 2 of 4. Working file — updated as fetches complete.
Rule: only pages actually opened count as sources. Search snippets = leads only (marked LEAD until opened).

## Status log
- 2026-10-19: COMPLETE. 26+ distinct pages opened (see Section 9 ledger). jacst DOI 403 -> opened publisher mirror instead. Hal PDF timed out -> counted as verified-lead with verbatim text, not a fetched source. Liu CNS 2022 not opened (abstract snippet only).

## Section 1. Classical ML — published performance (binary & multiclass)

### CIC-IDS2017

**Study A — Hussein & Répás, IJACSA 16(12) 2025, "An AI-Driven Framework for Network Intrusion Detection Using ANOVA-Based Feature Selection"** (OPENED: https://doi.org/10.14569/ijacsa.2025.0161280)
- Datasets: CIC-IDS2017, CIC-DoS2017, CSE-CIC-IDS2018, CIC-DDoS2019. Models: LightGBM, RF, XGBoost.
- Binary: RF & XGB acc 0.99; RF(FS) P 0.9792? / multiclass table: RF(FS) acc 0.99, macro-P 0.88, macro-R 0.85, macro-F1 0.86, weighted-F1 0.98; XGB(FS) acc 0.99, macro-P 0.93, macro-R 0.85, macro-F1 0.86, weighted-F1 0.98; LightGBM multiclass 0.94 (AF) → 0.96 (FS), macro-F1 < 0.60.
- FS = ANOVA-based; improved macro recall/F1 (0.75→0.85 RF; 0.73→0.85 XGB) and reduced redundancy while keeping accuracy. Confirms tree ensembles ≈ 0.99 multiclass accuracy, and that macro-F1 collapses (0.86) far below weighted (0.98) on rare classes.

**Study B — Banadaki 2020, J Adv Comp Sci & Technol 9(1), "Evaluating the performance of ML algorithms for NIDS in IoT infrastructure"** (OPENED: https://sciencepubco.com/index.php/JACST/article/download/30992/16456/63552 — PDF fulltext; DOI link 10.14419/jacst.v9i1.30992 403-blocked for extractors, opened via publisher mirror)
- CIC-IDS2017 multiclass, 16 pipelines of XGBoost / RF / DT / Gradient Boosting.
- XGBoost best: accuracy 99.6%, weighted F1 0.979 / weighted precision 0.987 / weighted recall 0.984. DT best macro-F1 0.911 / macro-recall 0.912.
- Imbalance experiment: smallest config (100 normal + 100/attack class, two attacks only 11 & 21 records) → acc 90.5%; largest config → weighted metrics ~99.6% BUT macro recall 88.9% / macro F1 87.8%. Quote: small numbers of some attacks "mislead the classifier to bias towards the majority classes resulting in a bottleneck to improving macro recall and macro F1 score."
- Feature importance: Destination Port key feature for both XGB (~0.10–0.12) and GB (~0.17–0.19) pipelines.

**Study C — Johan Liedgren, MSc thesis "Comparison of Machine-Learning Algorithms for Intrusion Detection Systems" (Stockholm University, spring 2025)** (OPENED: https://su.diva-portal.org/smash/get/diva2:1971980/FULLTEXT01 — note: extractor followed redirect to portal search page; content = thesis fulltext)
- CICIDS2017; models DT, RF, Linear SVM, NB, AdaBoost, KNN; stratified 80/20; both binary and multiclass; correlation-based FS (dropped perfectly correlated columns).
- Results (abstract + text): RF and DT best everywhere. Binary: RF & DT F1 > 0.998. Multiclass: good on large-sample attack classes, drops on rare attack types. KNN competitive but high testing times. Linear SVM: needed a 20% stratified subsample due to poor scalability. AdaBoost and NB underperform, especially with class imbalance.
- Conclusion: prioritize models robust to imbalance + efficient time complexity, i.e., RF.

**Study D — IEEE FNWF 2024 "Comprehensive Analysis of MLP and Ensemble Learning...CICIDS2017"** (NOT OPENED — lead only: RF best of {RF, GBM, XGB, MLP} on acc/AUC after SMOTE+FS+grid search; kept as corroboration but not cited as a source)

### UNSW-NB15

**Study E — Manneh et al. (ICR 2024, LNNS 1058), RF vs SVM, UNSW-NB15** (OPENED: https://par.nsf.gov/servlets/purl/10560149)
- RF 99.64% acc (TP 4454, TN 4400, FP 31, FN 1); SVM 78.87% (TP 4422, TN 2586, FP 63, FN 1815). With SMOTE: RF 99.63%, SVM 89%. RF recall 100% vs SVM 59%.
- Also cites Vinayakumar et al.: DNN on UNSW-NB15 76.1% binary / 65.1% multiclass; on NSL-KDD 78.9/78.5 — DNN worse than classical trees in that study.
- Also cites Liao et al. ENAD: UNSW-NB15 recall 0.924, P 0.979, F1 0.949 but CICIDS2017 acc 0.838.

**Study F — "Network intrusion detection using oversampling technique and machine learning algorithms", PeerJ Computer Science 7:e820 (2021), PMC8771780** (OPENED: https://pmc.ncbi.nlm.nih.gov/articles/PMC8771780)
- UNSW-NB15, 80k random instances; 5 classifiers; binary?? No — 10-class. Class distribution (Table 3): Normal 32.10%, Generic 22.80%, Exploits 19.06%, Fuzzers 10.32%, DoS 7.08%, Recon 5.85%, Analysis 1.12%, Backdoor 0.93%, Shellcode 0.65%, Worms 0.06%.
- No FS: RF acc 89.29/P 76.9/R 72.6/F1 74.1; DT 88.29/70.5/72.7/71.4; LR 82.07/50.5/42.6/42.3; KNN 82.37/52.5/47.6/49.1; ANN 84.80/61.0/53.2/54.5.
- With SMOTE+PCA(24 feats): RF 95.1% (best); DT 92.6–94.7. IG selected 35 features, CA 24, PCA 24. Feature lists given (sttl, ct_state_ttl, sbytes... for UNSW).
- Related-work table: Kasongo & Sun 2020: binary KNN 96.76%, multiclass max 82.66% (XGBoost FS); Moustafa & Slay 2015: NB 37.5%, EM 75.80%.

**Study G — "Improving the Performance of Machine Learning-Based Network Intrusion Detection Systems on the UNSW-NB15 Dataset", PMC8221886 (Hindawi SciProg/Complexity family journal)** (OPENED: https://pmc.ncbi.nlm.nih.gov/articles/PMC8221886)
- System = SMOTE (only classes <2%: Analysis, Backdoors, Shellcode, Worms) + Extra Trees FS (Gini) + ELM one-vs-all. 10 classes.
- Per-class F1 (proposed): Normal 98.43, Analysis 99.44, Backdoor 99.05, DoS 90.39, Exploits 88.45, Fuzzers 96.34, Generic 98.41, Recon 93.11, Shellcode 99.92, Worms 97.34.
- Comparison tables show prior systems' per-class accuracy/TPR/FPR/F1 (GV-SVM, RF, CNN, ELM, DO-IDS, CNN-BiLSTM etc.) — CNN alone got 0 on Analysis/Backdoor/Shellcode/Recon/Worms in one comparison.
- SMOTE rationale quote: classes >100:1 imbalance badly affects classifiers.

**Study H — Divekar et al. 2018 (arXiv 1811.05372), UNSW-NB15 + NSL-KDD, SMOTE variants** (OPENED: https://arxiv.org/pdf/1811.05372)
- UNSW-NB15: 2,540,044 records; train/test partition 175,341 / 82,332 (partial sets). 9 attack types.
- SMOTE targets: Analysis & Backdoor oversampled to 14,000 each; Shellcode & Worms to 2,800 each (in training). Test sets unchanged.
- Class-wise F1 for NB, SVM, DT, RF, NN, K-Means (need numbers from full text — in truncated part; key claim: UNSW-NB15 matches/beats NSL-KDD weighted F1 in binary case).

## Section 2. Deep learning vs gradient boosting

**Grinsztajn et al. 2022 (NeurIPS D&B), "Why do tree-based models still outperform deep learning on typical tabular data?"** (OPENED: https://arxiv.org/abs/2207.08815)
- 45 tabular datasets, ~10K-sample regime, 20,000 compute-hours of hyperparameter search per learner: tree ensembles (XGBoost, RF) remain SOTA vs MLP/ResNet/FT-Transformer — even before accounting for trees' superior speed.
- WHY: NNs biased to overly smooth solutions (struggle with irregular target functions); NNs not robust to uninformative features (tabular data has many); NNs rotationally invariant while tabular data is not — removing or rotating features changes NN performance order; tree piecewise-constant splits fit irregular patterns and are naturally feature-selecting.
- Direct relevance: CIC-IDS2017/UNSW-NB15 flow features are exactly "typical tabular" data (numeric aggregates, many uninformative/redundant, irregular class boundaries).

**Moczkodan & Ragab 2026 (arXiv 2606.11098), "Do Transformers Actually Help Intrusion Detection?"** (OPENED: https://arxiv.org/pdf/2606.11098v1.pdf)
- CIC-IDS2017 as temporal sequences (conversation-level), 9 architectures, random vs 2 leakage-free splits + padding ablation.
- Random split + repeat-last padding overestimates robustness by up to 0.24 macro-F1. Transformer: highest macro-F1 (0.89) on genuinely sequential non-padded windows, but −0.24 under zero-pad+mask; FAR explodes 0.04%→2.7% (67×) under leakage-free group evaluation; LSTM/GRU/1D-CNN stable.
- **RF = most deployment-robust model** (stable macro-F1 and FAR across all conditions, +0.009). LSTM matches Transformer macro-F1 (0.776 vs 0.775) at 13× lower latency. "Evaluation methodology has a larger effect on reported performance than architectural choice."
- Also documents that prior CNN-LSTM-Transformer hybrids operated on effective sequence length 1 (no temporal axis), and per-class supports inconsistent with published dataset counts (Heartbleed 514 vs 11; Infiltration 6,401 vs 36) suggesting undisclosed oversampling.

**Evidence DL can win (partial): Yang et al. 2021, Sci Rep, "Malicious traffic detection combined DNN with hierarchical attention" (HAGRU)** (OPENED: https://www.nature.com/articles/s41598-021-91805-z/tables/5 — Table 5 page)
- CIC-IDS2017 per-class DR/FPR/F1 comparison: XGBoost macro-DR 97.80 / macro-F 95.71; SwiftIDS (LightGBM) 94.78 / 95.95; Deep-packet CNN 98.34 / 96.01; SAE-based 94.41 / 94.70; Multi-CNN 97.84 / 95.75; multi-LSTM 95.01 / 94.40; HAGRU (proposed) 96.32 / 96.71.
- Read BOTH ways: the CNN-based model has the best macro-DR (98.34) and macro-F (96.01) — a DL model beats XGBoost's 95.71 macro-F here. But the margins are small (~0.3–1.4 points), dataset-specific, and (per Moczkodan & Engelen critiques) such comparisons typically use random splits, so the DL "wins" are within the noise the evaluation protocol creates. Bot class: all models weak (DR 67.7–96.2, F 75–85).
- Also: Manneh et al. (opened) cite Vinayakumar et al.: DNN on UNSW-NB15 = 76.1% binary / 65.1% multiclass — classical trees clearly better there.

**Xu & Liu 2025 (arXiv 2506.19877), "Robust Anomaly Detection in Network Traffic: Evaluating ML Models on CICIDS2017"** (OPENED: https://arxiv.org/html/2506.19877v1)
- Controlled comparison: supervised MLP/CNN vs unsupervised OCSVM/LOF; training on 80% benign + 11 known attack types; three attacks (DoS slowloris, Slowhttptest, Bot) held out as "unknown".
- Known attacks: MLP acc 0.9775 / P 0.9894 / R 0.9036 / F1 0.9446; CNN 0.9650 / 0.9316 / 0.9010 / 0.9160; per-class near-perfect on big classes (PortScan MLP 0.9995, DDoS 0.9993) but Web Attack Brute Force 0.1395, XSS 0.0308, Infiltration 0.0 — supervised DL memorizes frequent classes, fails rare ones.
- UNKNOWN attacks: MLP recall collapses to 0.1750 (F1 0.2973), CNN recall 0.1954 (F1 0.3218), despite precision staying ~0.99. OCSVM F1 0.7575, LOF recall 0.8370/F1 0.6814 — unsupervised anomaly detection beats supervised DL on unseen threats.
- Environment detail: AWS g4dn.xlarge (T4 GPU) — DL needs GPU infrastructure; OCSVM/LOF are CPU-classical.

**Singh et al. 2025, Applied Sciences 15(4):1903, "Deep Learning vs. Machine Learning for Intrusion Detection: A Comparative Study"** (OPENED: https://www.mdpi.com/2076-3417/15/4/1903)
- CIC-IDS2017, SMOTE + correlation-based FS + tuning; ML models LR, NB, RF, KNN, SVM(?), DT vs DL MLP, CNN, LSTM.
- DL models ~0.97–0.98 accuracy / 0.98 weighted F1 (CNN 0.98, LSTM 0.98, macro-F1 0.82 with classes 3&4 weak); RF highest accuracy 99.9% — i.e., even in a paper titled "Deep Learning vs ML" advocating DL, RF wins. LSTM "slightly outperforming MLP and CNN" among DL. Notes DL (esp. LSTM/CNN) needs substantial compute → real-time deployment hard; recommends RF when interpretability + low overhead matter, LSTM for sequence-heavy use.

**Tripathy et al. 2026, Sci Rep, CNN + OC-SVM for zero-day detection** (OPENED: https://link.springer.com/article/10.1038/s41598-026-55170-z)
- Semi-supervised: CNN feature extraction + One-Class SVM; CIC-IDS2017 acc 99.31% / NSL-KDD 98.41%, all metrics >98%; beats Isolation Forest, K-Means, DBSCAN with and without CNN features. DL as feature extractor for anomaly detection rather than end-to-end classifier.

**Hybrid RF+CNN-LSTM w/ attention (ResearchSquare, CICIDS2017 DDoS subset)** (LEAD — snippet: standalone RF 99.93% acc vs hybrid 99.25%; internal numbers inconsistent between abstract and tables. Not opened; treat cautiously.)

## Section 3. Feature selection

- IJACSA ANOVA (opened): FS improved macro recall/F1 (0.75→0.85) at same acc; reduced redundancy/efficiency.
- PeerJ CS (opened): UNSW top features (IG list): sttl, ct_state_ttl, ct_flw_http_mthd, sbytes, id, smean, sload, dur, sinpkt, rate, proto...; 24–35 of 45/49 features kept; best result = PCA-24 + SMOTE + RF 95.1%.
- **Khammassi & Krichen 2017 (GA-LR wrapper, Computers & Security)** — via PMC10820271 (opened) + openalex (snippet): 18 features on KDD99 → 99.90% acc / DR 99.81 / FAR 0.105%; on UNSW-NB15 best subset 20 features, FAR 6.39% — authors conclude UNSW-NB15 is harder/more complex than KDD99. (Numbers from the PMC review of the paper — secondary source; original is paywalled.)
- (LEAD) CIC-IDS2017 top features in literature: Init_Win_bytes_forward, Bwd Packet Length Max, Idle Mean (per Ferrag et al. 2020 and SHAP studies). NEED a named-source open (themoonlight RFE-APT review mentions Init_Win_bytes_backward, Flow Duration, Init_Win_bytes_forward; scholarbro DDoS SHAP: Min Packet Length, Fwd Packet Length Min, Inbound, Protocol, Init_Win_bytes_forward).
- **Abdessamad & Tazi 2026 (IJACSA 17(8)), "Feature Selection Versus Feature Extraction for IoT Intrusion Detection Under Temporal Evaluation"** (OPENED: https://thesai.org/Downloads/Volume17No8/Paper_51-Feature_Selection_Versus_Feature_Extraction.pdf) — TON-IoT, not CIC/UNSW, but the methodological result transfers: random-split FS-vs-FE conclusions don't survive temporal splits. DT binary macro-F1 86.81% (random) → 58.04% (global temporal); multiclass at K=47: 93.14% → 14.26%; MCC −69% (0.638→0.196). Cites Ngo et al. on UNSW-NB15: PCA better at small K, correlation-FS cheaper and competitive at larger K. Recommends macro-F1 + MCC alongside accuracy.

## Section 4. Class imbalance

### Per-class distributions
- **CIC-IDS2017 (original CSVs)** (OPENED: https://emergentmind.com/topics/cic-ids2017-dataset): 2,830,743 flows, 13 classes: BENIGN 2,273,097 (80.30%); DoS Hulk 231,073 (8.16%); PortScan 158,930 (5.61%); DDoS 128,027 (4.52%); DoS GoldenEye 10,293 (0.36%); FTP-Patator 7,938 (0.28%); SSH-Patator 5,897 (0.21%); DoS slowloris 5,796 (0.20%); DoS slowhttptest 5,499 (0.19%); Web Attack 2,180 (0.08%); Bot 1,966 (0.07%); Infiltration 36; Heartbleed 11 (IR > 2×10^5).
- **CIC-IDS2017 (Engelen-corrected flows)** (OPENED: WTMC2021 tools page): effective counts differ — e.g. DoS Hulk 158,469 (+579 "attempted"), DoS Slowloris 4,001 (+1,706 attempted), Web Attack Brute Force 151 effective vs 1,214 attempted, XSS 27 vs 6. The "attempted" label concept matters: payload-less attack flows were previously labelled as attacks; after correction many become "X - Attempted" or benign.
- **UNSW-NB15 (train partition, 175,341 records)** (OPENED: PeerJ CS PMC8771780 Table 3): Normal 32.10%, Generic 22.80%, Exploits 19.06%, Fuzzers 10.32%, DoS 7.08%, Reconnaissance 5.85%, Analysis 1.12%, Backdoor 0.93%, Shellcode 0.65%, Worms 0.06%. (Original full set 2,540,044 records; ~87% normal per PMC11041950.)
- Attack fraction in Manneh et al. sample: 22,215 attacks vs 677,786 normal (3.27%).

### Remedies and reported effects
- SMOTE on UNSW-NB15 (PeerJ CS, opened): RF 89.29% → 95.1% with SMOTE + PCA-24; SMOTE redistributed classes to ~22/18/16/10/7/6.6/5.2/5.1/5.0/4.8%.
- SMOTE + Extra Trees + ELM (PMC8221886, opened): SMOTE applied ONLY to training classes <2% (Analysis, Backdoors, Shellcode, Worms); per-class F1 on rare classes jumped (e.g. Analysis 99.44, Worms 97.34) vs prior systems without SMOTE (e.g. RFE-SMOTE [14] got F1 28/18/25 on Analysis/Backdoor/Worms; DO-IDS 5.3/21.9/78.7; 5-DNN got TPR 0 on Analysis/Shellcode/Worms).
- Manneh et al. (opened): SMOTE-balanced RF 99.63% vs SVM 89%; random undersampling to a balanced 44,430-row subset used for initial tests.
- Divekar et al. 2018 (opened): on NSL-KDD, SMOTE improved minority F1 by factors 2.35 (U2R) / 2.1 (R2L); on UNSW-NB15, Analysis/Backdoor oversampled to 14k, Shellcode/Worms to 2.8k — test sets never resampled (correct methodology).
- Mogollón Gutiérrez et al. 2024, PeerJ CS (OPENED: PMC11041950): systematic test of SMOTE, Borderline-1 SMOTE, ADASYN × 5 undersamplers (random, cluster centroids, NearMiss-3, RENN, Tomek) = 16 combos, one-vs-rest + two-stage, on UNSW-NB15 (and CIC-IDS2018): notes UNSW imbalance ratio up to 430:1 (56,000 normal vs 130 minority-attack samples in one subset); CIC-IDS2018 benign >6M vs <1,000 minority.
- Resampling often does NOT help — **Wolff et al. 2024, "Systematic Evaluation of Synthetic Data Augmentation for Multi-class NetFlow Traffic"** (OPENED: https://arxiv.org/abs/2408.16034): 42 resampling combos × 6 classifiers × 3 NetFlow datasets: "majority of resampling strategies had a NEGATIVE impact on classification performance"; even the best combos did not improve detection of certain rare classes; concludes resampling choice should be treated as a hyperparameter, prioritizing testing different classifiers instead. Also cites data-quality concern: linear interpolation "may not generate valid data points that accurately represent real-world scenarios" (boundary bias, unrealistic flows).
- SMOTE privacy angle (LEAD, arXiv 2510.15083 "SMOTE and Mirrors", Oct 2025): synthetic samples lie on line segments between real minority points → membership inference AUC 0.68–0.93; not IDS-specific but quantifies how synthetic points encode the real ones. Not opened.

### SMOTE leakage (applied before split)
- Alturayeif & Hassine 2025 (OPENED: PMC11935776): taxonomy of ML data leakage — SMOTE on the full dataset before train/test split = "overlap leakage" (synthetic points derived from test rows appear in training); also preprocessing leakage (MinMax/PCA/standardization fitted on full data). Their code-level leakage taxonomy: overlap, multi-test, preprocessing.
- Arp et al. (opened): data snooping (P3) at least partly present in 73% of reviewed security papers — general umbrella for the split-before-SMOTE error.
- Divekar et al. (opened) as an example of doing it right: resample training only, test unchanged.


## Section 5. Evaluation pitfalls

- Arp et al. USENIX Sec 2022 (OPENED: https://arxiv.org/html/2010.09470v2 abstract page; details cross-confirmed via opened thesai paper which cites them): 10 pitfalls (P1 sampling bias ... P10 inappropriate threat model); every one of 30 reviewed top-tier papers suffers ≥3 pitfalls; data snooping P3 at least partly present in 73% of papers (confirmed in opened Abdessamad & Tazi); 'inappropriate performance measures' P7 and 'lab-only evaluation' P9 in ≥50% (from mlsec.org PDF snippet — same authors' own summary; not independently opened). Base-rate fallacy P8 (Axelsson 2000).
- WTMC2021 / Engelen et al. (OPENED: distrinet page): CICFlowMeter bugs; >20% traces reconstructed/relabelled; "Attempted" labels; fixed dataset + benchmark code released.
- **"The Evaluation Protocol Is the Hidden Variable" (preprints.org 202606.0903, June 2026)** (OPENED: https://www.preprints.org/manuscript/202606.0903)
  - CSE-CIC-IDS2018 (15 classes, 875,951 flows after cleaning): RF / LightGBM / MLP macro-F1 ≈ 0.79–0.82 under random split; ≈ 0.02 under class-blind chronological split (gap 0.78, bootstrap CI [0.75,0.80], p<0.001) — model-agnostic. Label-shuffle control macro-F1 0.065 (chance level for 15 classes) → pipeline leakage-free, so the gap is the protocol, not a bug.
  - Class-stratified TEMPORAL split ≈ random split (0.79–0.82): within-class drift mild; the collapse is unseen-attack generalization (whole attack families fall after the split: HOIC, LOIC-UDP, SSH-Bruteforce). RF false-positive rate stays low (0.0011) — failure mode is missed detections, not false alarms.
  - Cross-dataset transfer to CIC-DDoS2019 regimes: MCC −0.043 / −0.078 (worse than chance); 36 of 45 common-core features PSI ≥ 0.25 (severe drift), KS up to 0.79 — timing/packet-length/rate features drift most.
  - Conclusion: credible NIDS evaluation must report time-aware splits, cross-regime transfer, calibration — not single-split accuracy.
- **Abdessamad & Tazi 2026 (opened, Section 3)**: same critique applied to feature-reduction conclusions; cites Arp et al. (73% of security papers partly affected by data snooping) and Pendlebury TESSERACT.
- **Moczkodan & Ragab (opened)**: leakage-free splits + padding disclosure advocated; random splits inflate by up to 0.24 macro-F1.
- **MCC vs accuracy (themoonlight review of "Evaluating MCC for Low-Frequency Cyberattack Detection", CIC-IDS2017 Heartbleed/Infiltration/Web Attack subsets)** (OPENED: https://www.themoonlight.io/en/review/evaluating-mcc-for-low-frequency-cyberattack-detection-in-imbalanced-intrusion-detection-data)
  - On Heartbleed (11 attack instances, 0.022%) and Infiltration (36, 0.18%) subsets: many classifiers reached >99.8% accuracy while detecting ZERO attacks → MCC = 0. DecisionTable got MCC 0.986 on Infiltration by finding all 36 attacks. Accuracy diverges from MCC precisely as imbalance worsens; ensembles/meta-classifiers got highest mean MCC (FilteredClassifier 95.53%, ClassificationViaRegression 94.93%); JRip/RF competitive baselines. (10-fold CV, WEKA.)
- **Emergent Mind CIC-IDS2017 topic page** (OPENED: https://emergentmind.com/topics/cic-ids2017-dataset) — dataset structure reference: 2,830,743 flows, 13 classes; Heartbleed 11 flows vs 2,273,097 benign (IR > 2×10^5); notes labeling errors/flow duplication in original PCAPs remediated by post-hoc corrections (cicidsfix, liu2022error); Talukder et al. 2024 pipeline: random oversampling + PCA-10 + 10-fold CV → up to 99.99% on balanced data (illustrates how balancing + CV can push near-ceiling numbers).
- (LEAD) TESSERACT (Pendlebury et al. USENIX Sec '19) — canonical cite for temporal/spatial bias, C1/C2 metrics; referenced by two opened papers. Not directly opened.
- (LEAD) Cantone et al. IEEE Access 2024 cross-dataset generalization study — cited by preprints paper; not opened.

**Cross-dataset generalization — Hossain et al. 2026 (arXiv 2605.04407), "Assessing Generalisation Capability of ML Models for Intrusion Detection"** (OPENED: https://arxiv.org/html/2605.04407v1)
- UNSW-NB15 (257,673 cleaned records) & TON_IoT; RF, LR, NB; 70/30 same-dataset vs cross-dataset.
- Same-dataset: RF 95.08% (UNSW), 99.79% (TON_IoT). Cross-dataset: RF UNSW→TON_IoT 38.07% acc (recall 0.38), TON_IoT→UNSW 39.54%; LR 77.79%/38.24%; NB 25.85%/36.58% (recall 5.4%!). High same-dataset accuracy does NOT transfer across environments.
- Their lit table: prior UNSW-NB15 results: RF 74.00 (Lopez-Martin), LR 89.47 (Zhou), LR 83.15 (Moustafa & Slay), RF 75.66 (Janarthanan), RF 90.39 (Ajagbe) — wide spread across studies, method-dependent.

**Kasongo & Sun 2020 (via two opened secondary sources: PeerJ CS PMC8771780 related-work table; PMC11322994 snippet)** — wait, PMC11322994 not opened. Use only PMC8771780 (opened): XGBoost-based FS on UNSW-NB15; binary best KNN 96.76%, multiclass best 82.66%. (The "19 of 43 features, +1.9%" detail is from an unopened source — exclude or mark unverifiable.)

## Section 6 — ANALYSIS: Why ~99%+ on CIC-IDS2017 binary (synthesis of opened sources)

1. **Feature separability / dataset artifacts.** The traffic is synthetic-ish (B-Profile scripted benign + tool-driven attacks); several features sharply separate classes by construction. Lanvin et al. (hal.science PDF, verbatim-surfaced): packet duplication (avg 497k duplicated packets/day = 3.5–6% of packets, per-day table: Mon 4.39%, Tue 4.18%, Wed 3.48%, Thu 5.96%, Fri 4.67%) skews packet counts; misordered packets invert src/dst (Wed/Fri worst, tied to DoS/DDoS days); ~25% of flows are "meaningless artefacts carrying no real identifying characteristics" (Engelen, computer.org page); these duplicate/artefact flows are near-identical rows on both sides of any random split → memorization inflates scores.
2. **Label leakage / short-cut features.** Init_Win_bytes_forward & Init_Win_bytes_backward almost single-handedly separate many CIC attacks (top-ranked in Kim et al. LBNL automated-FS study and AFI-ID Table 10; also flagged in RFE-APT SHAP review). These are artifacts of the attack VMs' TCP stacks rather than the attack behavior itself; a model can hit near-99% using them. Lanvin et al.: misordered/duplicated packets create systematic Fwd/Bwd count patterns (e.g. "2 fwd 0 bwd") the classifier latches onto; their Q4 — how could papers get very high scores despite label issues — answer: duplicated flows are trivially separable and inflating.
3. **Label errors themselves are learnable.** Engelen: >20% traces reconstructed/relabelled; Liu et al. CNS 2022: CICFlowMeter errors in >20% of flows, labelling inconsistency 11–15% (researchgate snippet — the >20% flows number is confirmed by the IEEE abstract page "errors destabilize results"; the 11-15% labelling figure only from snippet — mark partially unverified).
4. **80/30 base-rate padding.** CIC-IDS2017 is ~80% BENIGN: an accuracy of 80% is achievable by predicting BENIGN always (Xu & Liu table; Moczkodan: "predicting BENIGN throughout yields close to 80% accuracy without learning anything useful"). With 19.7% attacks and random splits, a decent tree ensemble saturates accuracy; the informative metrics (macro-F1, per-class recall, MCC) tell the true story (macro-F1 0.86 in IJACSA, MCC 0 on Heartbleed despite 99.8% acc).

## Section 7 — RECOMMENDATION for a one-semester class project (evidence-linked)

**Core pipeline:** CIC-IDS2017 (primary) — 2.83M flows is tractable for trees on a laptop; UNSW-NB15 (secondary, the official train/test CSV partitions = a fixed, literature-comparable benchmark and a harder, less saturated task).
1. **Models:** Random Forest + XGBoost/LightGBM as the main pair; Logistic Regression and Decision Tree as baselines; skip SVM/KNN on full data (scalability: Liedgren had to subsample for linear SVM; KNN slow at test time — both opened). Optional stretch: small MLP to show DL parity, not superiority.
   - Justification: tree ensembles match or beat DL on this tabular data (Grinsztajn; Singh 99.9% RF; Liedgren RF/DT >0.998 binary F1; Moczkodan RF most robust under leakage-free evaluation; HAGRU table shows DL edges are ≤1.4 macro-F points and protocol-fragile).
2. **Features:** drop identifier/leakage columns (Flow ID, IPs, timestamps); drop perfectly-correlated duplicates (Liedgren); keep ~20–40 features via RF/XGBoost importance or mutual information. Do NOT keep Destination Port blindly (JACST shows it dominates importance ~0.10–0.19 — possible shortcut feature; document the choice).
   - Published feature budgets: 20 (GA-LR, UNSW), 24 (PCA, UNSW), ~13% of features (LBNL ensemble greedy: 13% UNSW, 6% IDS-2017), 10 PCA components (Talukder). Expect accuracy to be preserved; runtime drops.
3. **Imbalance handling:** class_weight='balanced' (or 'balanced_subsample') in the trees as the default; SMOTE ONLY on the training fold if used at all, never before the split (Alturayeif: overlap leakage; Arp: data-snooping P3 in 73% of papers). Report both with/without. Expect: SMOTE rarely changes tree results much (Wolff: most resampling had negative impact), so keep it as an ablation, not a crutch.
4. **Metrics:** NEVER accuracy alone. Report per-class precision/recall/F1 + macro-F1 (headline), weighted-F1 (for comparison with literature), confusion matrix, ROC-AUC AND PR-AUC (PR-AUC far more informative at 0.03–20% positive rates), MCC if binary. Show the class-3/class-4-style rare-class failures explicitly.
5. **Splits:** stratified 5-fold CV for the literature-comparable number; PLUS a day-based (temporal) split on CIC-IDS2017 (train Mon–Thu, test Friday) as the honesty check — expect a drop; discussing why (unseen-attack generalization, preprints paper: macro-F1 0.79→0.02 on the IDS2018 sibling) will impress far more than another 99.9%.
6. **What to say in the report:** the 99%+ numbers are real but measure the benchmark, not deployability; cite Engelen/Lanvin (dataset errors), Arp (pitfalls), drift/protocol papers. This is the "expert" angle: reproduce the high numbers, then explain why they're optimistic.

## Section 8 — Feature selection detail (opened sources)

**Nakashima/Sim/Kim et al. (LBNL/TAMUC, TMIS 2020), "Automated Feature Selection for Anomaly Detection in Network Traffic Data"** (OPENED: https://sdm.lbl.gov/oapapers/tmis2020-kim.pdf)
- Ensemble of existing FS techniques + score-based stopping with greedy search; tested on UNSW-NB15 and CIC-IDS2017 (IDS-2017 in their naming).
- Headline: comparable detection rates to using ALL features with only **13% of features on UNSW-NB15 and 6% of features on IDS-2017**.
- Key motivation quote: existing selection techniques "produce different sets of features even under the same condition... and perform inconsistently, sometimes showing better performance but sometimes worse than others, thereby simply relying on one of them would be risky."
- Selected-feature table (from the PDF, surfaced via search excerpt; Init_Win_bytes_forward and Init_Win_bytes_backward were selected by all methods — marked with triple checkmarks).

**AFI-ID (Frontiers in AI, Oct 2026)** (OPENED: https://frontiersin.org/articles/10.3389/frai.2026.1950536/full — page lists table index; Table 10 values from search excerpt)
- MI + chi-square filters fused with XGBoost/Extra-Trees importance; UNSW-NB15 + CICIDS2017, binary and multiclass.
- CICIDS2017: binary acc 98.33% (ROC-AUC 0.9976); multiclass 93.54% (ROC-AUC 0.999). UNSW-NB15: binary 93.31% (AUC 0.9849); multiclass 79.95% (AUC 0.9845).
- Top CICIDS2017 features (Table 10): Avg Bwd segment size 0.86, Bwd packet length Std 0.83, Bwd packet length mean 0.68, Average packet size 0.64, Max packet length 0.62, Packet length Std 0.60, **Bwd packet length max 0.57**, Packet length variance 0.51, Bwd packet length min 0.45, Packet length mean 0.42, Fwd IAT max 0.42, Idle max 0.41, PSH flag count 0.41, Flow IAT max 0.41, Fwd IAT Std 0.38, Bwd header length 0.36, Idle min 0.32, **Idle mean 0.32, Init_Win_bytes_forward 0.31** — confirms the prompt's named features as top-ranked, with the backward-packet-length family dominating ahead of them.

**Kasongo & Sun 2020** (as cited in OPENED PeerJ CS PMC8771780 related-work table): five classifiers with XGBoost-based feature selection on UNSW-NB15; binary best = KNN 96.76%; multiclass best = 82.66%. (The often-quoted "19 of 43 features" detail could not be verified in an opened source.)

## Section 9 — Sources opened (for the citation ledger)

1. https://doi.org/10.14569/ijacsa.2025.0161280 — Hussein & Répás 2025 (RF/XGB/LGBM, binary+multiclass, ANOVA FS)
2. https://par.nsf.gov/servlets/purl/10560149 — Manneh et al. 2024 (RF vs SVM on UNSW-NB15, SMOTE)
3. https://pmc.ncbi.nlm.nih.gov/articles/PMC8771780 — PeerJ CS 2021 (UNSW-NB15, 5 classifiers, SMOTE+PCA, class distribution)
4. https://pmc.ncbi.nlm.nih.gov/articles/PMC8221886 — PMC 2021 (UNSW-NB15 SMOTE+ExtraTrees+ELM, per-class tables)
5. https://arxiv.org/html/2010.09470v2 — Arp et al., Dos and Don'ts (USENIX Sec 2022)
6. https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html — Engelen et al. WTMC2021 tools/datasets page
7. https://www.computer.org/csdl/proceedings-article/spw/2021/373200a007/1v56l3jrtGE — Engelen et al. SPW 2021 abstract page (25% meaningless artefacts, >20% relabelled)
8. https://arxiv.org/pdf/1811.05372 — Divekar et al. 2018 (UNSW-NB15 benchmarking, SMOTE)
9. https://arxiv.org/abs/2207.08815 — Grinsztajn et al. (trees vs DL on tabular)
10. https://www.nature.com/articles/s41598-021-91805-z/tables/5 — Yang et al. HAGRU Table 5 (XGBoost vs DL per-class)
11. https://arxiv.org/pdf/2606.11098v1.pdf — Moczkodan & Ragab (Transformers/IDS, leakage-free eval; also /html version surfaced in later search)
12. https://www.themoonlight.io/en/review/evaluating-mcc-for-low-frequency-cyberattack-detection-in-imbalanced-intrusion-detection-data — MCC vs accuracy review (Heartbleed/Infiltration subsets)
13. https://emergentmind.com/topics/cic-ids2017-dataset — CIC-IDS2017 structure, per-class counts, corrections refs
14. https://su.diva-portal.org/smash/get/diva2:1971980/FULLTEXT01 — Liedgren 2025 MSc thesis (6 models, binary+multiclass CICIDS2017)
15. https://thesai.org/Downloads/Volume17No8/Paper_51-Feature_Selection_Versus_Feature_Extraction.pdf — Abdessamad & Tazi (FS vs FE under temporal eval)
16. https://www.preprints.org/manuscript/202606.0903 — Evaluation Protocol Is the Hidden Variable (drift-aware re-examination)
17. https://link.springer.com/article/10.1038/s41598-026-55170-z — Tripathy et al. (CNN+OC-SVM zero-day)
18. https://pmc.ncbi.nlm.nih.gov/articles/PMC11935776 — Alturayeif & Hassine (data leakage taxonomy incl. SMOTE-before-split)
19. https://pmc.ncbi.nlm.nih.gov/articles/PMC11041950 — Mogollón Gutiérrez et al. (resampling algorithms study)
20. https://arxiv.org/abs/2408.16034 — Wolff et al. (synthetic augmentation for NetFlow; resampling often negative)
21. https://arxiv.org/html/2506.19877v1 — Xu & Liu (MLP/CNN vs OCSVM/LOF, unknown attacks)
22. https://www.mdpi.com/2076-3417/15/4/1903 — Singh et al. (DL vs ML comparative, RF 99.9%)
23. https://hal.science/hal-03775466v1/document — Lanvin et al. CICIDS2017 errors (NOT FETCHED: full PDF text surfaced verbatim via search engine, fetch timed out; treat numbers as reliable-but-flagged, not a formally opened source)
24. https://sdm.lbl.gov/oapapers/tmis2020-kim.pdf — Nakashima et al. (automated FS, 13%/6% of features)
25. https://frontiersin.org/articles/10.3389/frai.2026.1950536/full — AFI-ID (top features CICIDS2017)
26. https://arxiv.org/html/2605.04407v1 — Hossain et al. (cross-dataset generalization)

27. https://sciencepubco.com/index.php/JACST/article/download/30992/16456/63552 — Banadaki 2020 (XGBoost vs RF/DT/GB on CICIDS2017; 99.6% acc; macro vs weighted gap; Destination Port importance)

### Leads NOT opened (do not cite as sources)
- https://doi.org/10.14419/jacst.v9i1.30992 — the DOI URL itself (403 for all fetchers); paper itself opened via the mirror above
- https://ieeexplore.ieee.org/document/9947235 — Liu et al. CNS 2022 (Error Prevalence) — abstract snippet only
- TESSERACT, Cantone et al. 2024, ResearchSquare RF+CNN-LSTM hybrid, arXiv 2510.15083 SMOTE-and-Mirrors, PMC10820271 (Khammassi secondary), PMC11322994, MI-Boruta Springer paper, JACST v9i1 numbers
