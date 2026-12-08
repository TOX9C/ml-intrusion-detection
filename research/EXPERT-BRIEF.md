# EXPERT BRIEF — Machine Learning-Based Intrusion Detection for Cybersecurity
## (CIC-IDS2017 / UNSW-NB15, one-semester student project)

> Compiled 2026-10-19 by Grad from 4 parallel research streams (datasets, methods/results, literature, implementation), ~4 hours of research, 50 sources opened and verified. Every bracketed citation [n] maps to the Sources list at the end — mechanically generated from a citation ledger, never hand-typed. Claims we could not verify are marked and collected in §14. Plain language throughout; the full raw research lives in 01–04 files beside this brief.

## 1. Where your project sits (the framing that anchors the report)

There are two families of IDS. **Misuse detection** learns from labeled examples of known attacks — precise on the known, blind to the genuinely new. **Anomaly detection** learns what normal looks like and flags deviations — can catch unknowns, at the price of more false alarms [43][44]. Your project as described — labeled dataset, supervised models separating normal from attack categories — is **multiclass misuse detection** [43]. That is the right scope for a class project: labeled data exists, results are measurable, and they compare directly with the literature. The anomaly-detection extension (train on BENIGN only; flag deviations with Isolation Forest, One-Class SVM, or an autoencoder threshold) is your "future work" paragraph — and it has published teeth: when three attack types were hidden as unknowns, supervised neural models' recall collapsed to ~0.18 while unsupervised detectors kept recall 0.69–0.84 on the same task [32].

## 2. The two datasets at a glance (all figures from official/verified pages)

| | CIC-IDS2017 | UNSW-NB15 |
|---|---|---|
| Origin | Canadian Institute for Cybersecurity, University of New Brunswick [1] | UNSW Canberra / ACCS Cyber Range Lab [3] |
| Paper | Sharafaldin, Lashkari & Ghorbani, ICISSP 2018, DOI 10.5220/0006639801080116 [2] (≈5,000 citations, OpenAlex Oct 2026) | Moustafa & Slay, MilCIS 2015, DOI 10.1109/MilCIS.2015.7348942 [3][16] (≈4,000 citations) |
| Capture | 5 days, Mon Jul 3 – Fri Jul 7 2017, 9am–5pm; ~51 GB of PCAPs [1] | 100 GB raw PCAPs, IXIA PerfectStorm generator, Jan 22 – Feb 17 2015 [3][16] |
| ML-ready data | 2,830,743 flow rows, ~80 flow features via CICFlowMeter [1][11] | 2,540,044 records, 49 features; official split 175,341 train / 82,332 test [3][4] |
| Classes | 15 attack labels + BENIGN (13 if the 3 web attacks merge) [5][11] | 9 attack families + Normal [3] |
| Worst imbalance | Heartbleed 11 flows, Infiltration 36 vs 2.27M BENIGN (ratio >200,000:1) [11] | Worms 174 / 2.54M full set; 130 train / 44 test in the split [4] |
| Official download | cicresearch.ca — now a registration form (name/email/institution); old direct URLs redirect to the form [1] | SharePoint link on the official page (untested); mirrors below are easier [3] |
| Easy mirrors | Kaggle dhoogla/cicids2017 — cleaned parquet, ~270 MB, CC BY-NC-SA 4.0 [12]; chethuhn/network-intrusion-dataset (CSVs) [13] | GitHub jamshaid120/UNSW_NB15-Complete-dataset — official train/test CSVs ready to load [14]; HF cards document the 44-feature layout [15][16] |
| License/citation | Free for research; must cite the ICISSP 2018 paper [1][2] | Academic use free in perpetuity; commercial use needs author agreement; cite the listed papers [3] |

**Practical verdict:** both fit a laptop without touching the multi-GB PCAPs — under 1 GB of CSV/parquet for both combined [12][14][15]. Recommended split of labor: **UNSW-NB15 official train/test CSVs as primary** (small, clean, ready-made defensible split, no published audit against it), **CIC-IDS2017 as the comparison** with its flaws stated explicitly [5][12]. If you prefer CIC-IDS2017 as primary (larger literature to compare against), use it knowingly — §5 is what you must say.

## 3. CIC-IDS2017 in detail

Schedule: Monday benign only. Tuesday: FTP-Patator + SSH-Patator brute force. Wednesday: DoS slowloris, Slowhttptest, Hulk, GoldenEye; Heartbleed (CVE-2014-0160, OpenSSL heartbeat buffer over-read [20]) in the afternoon. Thursday: web attacks (Brute Force, XSS, SQLi) then Infiltration (Dropbox download + Metasploit + Nmap portscan). Friday: Botnet ARES, Port Scan, DDoS LOIT from three Windows machines [1].

Original-CSV class counts: BENIGN 2,273,097 (80.30%); DoS Hulk 231,073 (8.16%); PortScan 158,930 (5.61%); DDoS 128,027 (4.52%); DoS GoldenEye 10,293; FTP-Patator 7,938; SSH-Patator 5,897; DoS slowloris 5,796; DoS slowhttptest 5,499; Web attacks 2,180 (all three merged); Bot 1,966; Infiltration 36; Heartbleed 11 [11]. The WTMC-corrected version counts differently (e.g., DoS Hulk 158,469, Web Brute Force 151 effective + 1,214 "attempted", Benign 1,657,069) because payload-less "attempted" connections are relabeled [6].

Preprocessing it needs: `Flow Bytes/s` and `Flow Packets/s` contain NaN/Inf (divide-by-zero on zero-duration flows) — replace Inf, drop/impute; normalize label strings (the Web Attack labels have dash/whitespace variants across per-day files); **drop Flow ID, Source IP, Destination IP, Timestamp** — the identity columns enable shortcut learning [5][7][11]. Feature count readings differ by CSV variant ("more than 80" [1][2], 80 [5], 83 excluding label, 78 in one pipeline [11]) — say "~80" and name your exact file variant [11].

## 4. UNSW-NB15 in detail

Nine attack families + Normal. Full-set counts: Normal 2,218,761 (~87%); Generic 215,481; Exploits 44,525; Fuzzers 24,246; DoS 16,535; Reconnaissance 13,987; Analysis 2,677; Backdoor 2,329; Shellcode 1,511; Worms 174 [4]. Official split per class (train/test): Normal 56,000/37,000; Exploits 33,393/11,132; Generic 40,000/18,871; Fuzzers 18,184/6,062; DoS 12,264/4,089; Recon 10,491/3,496; Analysis 2,000/677; Backdoor 1,746/583; Shellcode 1,133/378; Worms 130/44 [4]. The official CSVs carry 44 features (49 minus id), plus binary `label` and `attack_cat` [15]. Two documented quirks: the split is a selected subset (train+test sums don't exactly match full-set counts [4]), and the Normal and Exploits classes overlap [4]. Preprocessing: encode proto/service/state, z-score the numerics, keep the official temporal split — papers report 85–93% accuracy on it vs 97–99.6% on random resplits of the same data, which is itself the warning [15].

## 5. The flaw literature — your differentiator (cite these; most 99% papers don't)

This is the body of work that separates an expert-grade report from another 99.9% claim.

- **Engelen, Rimmer & Joosen (IEEE SPW 2021, "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study", DOI 10.1109/SPW53761.2021.00009, ≈190 citations):** CICFlowMeter closes TCP flows at the first FIN, violating the TCP spec — the spurious "TCP appendix" flows are **25.9% of the entire dataset** and meaningless; labelling uses time-window + IP only, so payload-less failed connections get labelled as attacks; **DoS Hulk was misimplemented** (the deprecated tool forced Connection: Close, making the attack nearly ineffective — 158,469 Hulk flows vs 7,567 GoldenEye despite similar intent [7]); >20% of traces were reconstructed or relabelled in their corrected version; the same flaw persists in CSE-CIC-IDS2018 [5][6][10]. They recommend not treating DoS Hulk as a malicious class at all — a model with high recall on it has learned the broken tool, not a DoS pattern [7]. Corrected dataset + fixed CICFlowMeter are public [6][21].
- **Rosay et al. (WI-IAT 2021, LYCOS-IDS2017, DOI 10.1145/3486622.3493973):** five categories of CSV problems — 4 duplicated feature pairs, **21 miscalculated features**, wrong protocol detection, one TCP connection split into ~3 flows, and labelling done with proprietary unavailable software; they removed 30–34 features at a 97% correlation threshold and dropped IPs/ports/timestamps as leakage safeguards — both tricks directly reusable in your pipeline [8].
- **Lanvin et al. (CRiSIS 2022, LNCS, DOI 10.1007/978-3-031-31108-6_2):** unsorted PCAPs invert flow direction (SYN-ACK read before SYN) which breaks IP-direction-based labels; ~5% duplicated packets; and **an entire port-scan attack in Thursday's infiltration window was never labelled** — only 36 flows carry the Infiltration label while tens of thousands were affected; after relabelling, models lose ~20% recall on the newly labelled attack — corrected ground truth measurably changes published-style results [9].
- **Engelen et al. follow-up (IEEE CNS 2022):** the errors "destabilize the results and challenge the findings of numerous publications" that used these datasets as benchmarks; they recommend always publishing labelling logic [10].
- **2026 reproducible benchmark (arXiv 2609.36039):** fixes labels at PCAP level (the attacker's public IP becomes 172.16.0.1 after NAT, so literal public-address labelling misses or misassigns flows) and reports the honest ladder: binary macro-F1 0.999 → 9-class 0.980 → 15-class 0.955 for a tuned RF+XGBoost+LightGBM ensemble, with remaining errors concentrated in rare classes [45].
- **A 2024 survey found 41% of recent ML-IDS studies still test on KDD-Cup99/NSL-KDD** — data from 1999/2009 [43]; NSL-KDD is now formally **withdrawn** by its own host (CIC) [17]. This is your one-line justification for choosing CIC-IDS2017/UNSW-NB15.
- Context: CSE-CIC-IDS2018 exists (bigger testbed, 80 features, free AWS download with `aws s3 sync --no-sign-request s3://cse-cic-ids2018/` [18]) but carries the same CICFlowMeter artefacts [5]; TON_IoT is UNSW's newer IoT-focused option [19]. Neither beats the two named datasets for your scope.

## 6. What models actually achieve — both readings, always

**Reading A — the optimistic majority (random splits, headline accuracy):**
- CIC-IDS2017: RF and XGBoost at 0.99 accuracy in BOTH binary and multiclass [22]; XGBoost 99.6% multiclass [23]; RF/DT binary F1 > 0.998 [24]; even a paper advocating deep learning found its own best model was RF at 99.9% [25]; RF 98.9% with PCA feature selection [47].
- UNSW-NB15: RF 89.29% plain, 95.1% with SMOTE+PCA-24 [26]; RF 99.64% vs SVM 78.87% on a balanced binary subset [28]; with heavy oversampling + stacking embeddings, RF 99.59% / Extra Trees 99.95% [50].

**Reading B — the honest minority (corrected labels, macro metrics, all classes kept):**
- Same studies as Reading A show the gap: macro-F1 0.86 vs weighted-F1 0.98 on CIC multiclass [22]; macro recall 88.9% under imbalance [23]; performance drops sharply on rare classes [24].
- On raw imbalanced 28-class data: CART macro-F1 0.969, RF 0.839 (worst class: Infiltration F1 13%), MLP 0.271 (misses whole classes), Logistic Regression 0.136 — accuracy-style headlines hide all of this [46].
- On SMOTE-balanced CIC-IDS2017, XGBoost 94.43% / RF 93.67% / SVM 83.23% / LR 82.90% — a much more human set of numbers [see 03-literature.md §3].
- UNSW-NB15 multiclass in the wider literature spans 74–95% depending on method [40].

**Reconciliation for your report:** "accuracy" on these datasets mostly measures the ability to recognize benign traffic (80% of CIC rows [11][32]). The meaningful numbers are per-class and macro-averaged: tree ensembles honestly converge to roughly 0.85–0.97 macro-F1 multiclass, not 99.9% [22][45][46].

## 7. Why the 99% numbers happen (four mechanisms, all documented)

1. **Base-rate padding:** predicting BENIGN always scores ~80% on CIC-IDS2017 [11][32].
2. **Shortcut features:** Init_Win_bytes_forward/backward are selected by every feature-selection method in the LBNL study [41]; the backward-packet-length family dominates AFI-ID's rankings (Bwd packet length max 0.57, Idle mean 0.32, Init_Win_bytes_forward 0.31) [42]; Destination Port alone carries importance 0.10–0.19 [23]. These separate the attack VMs' TCP-stack behavior by construction — a model can hit near-ceiling scores without modeling intrusion [41][42].
3. **Artefact flows and duplicates:** ~25% of CIC flows are meaningless TCP appendices [5]; a trivial OneR model already hits AUROC 0.932 on the cleaned Kaggle mirror [12]; near-identical duplicate rows on both sides of a random split are memorization, not detection [9].
4. **The label errors themselves are learnable** — mislabeled systematic patterns are still patterns [5][9].

And the evaluation protocol multiplies all four: random splits over time-ordered traffic inflate macro-F1 by up to 0.24 vs leakage-free splits [31]; on the CSE-CIC-IDS2018 sibling, macro-F1 falls from 0.79–0.82 (random) to ~0.02 (class-blind chronological) because whole attack families fall after the split [38]; temporal splits flip feature-selection conclusions entirely (multiclass macro-F1 93.14% → 14.26% in one study) [39]; and cross-dataset, RF drops from 95% to ~38% accuracy [40]. Arp et al. found data-snooping in at least 73% of 30 reviewed security papers — every one suffered ≥3 of their 10 pitfalls [36].

## 8. The recommended build (one-semester, laptop, defensible)

- **Models:** Random Forest + XGBoost (or LightGBM) as the main pair; Logistic Regression + Decision Tree as baselines; optional small MLP to demonstrate DL parity. Skip SVM/KNN on full data (Liedgren had to subsample for linear SVM; KNN is slow at test) [24]. Trees match or beat deep learning on this tabular data [25][29][30][31].
- **Features:** drop identifiers (Flow ID, IPs, Timestamp) [5][8]; drop exact duplicates and >0.95-correlated columns [8][24]; keep ~20–40 via tree importance or mutual information — 6% of features preserved full detection on IDS2017 (13% on UNSW) [41], and ANOVA selection lifted macro recall 0.75→0.85 at constant accuracy [22]. Document shortcut features rather than silently keeping them [41][42].
- **Imbalance:** `class_weight='balanced'` as default; SMOTE only inside the training fold, only as an ablation — a 42-combination systematic study found most resampling strategies had a *negative* impact [34], and SMOTE-before-split is textbook "overlap leakage" [35][36]. Example of correct practice: oversample train only, never the test set [48].
- **Metrics:** never accuracy alone. Per-class precision/recall/F1, macro-F1 as headline, weighted-F1 for literature comparison, confusion matrix, ROC-AUC **and** PR-AUC, MCC for binary. The canonical cautionary tale: classifiers hit 99.8% accuracy on the Heartbleed subset while detecting zero attacks (MCC=0) [37].
- **Splits:** stratified 5-fold CV for the comparable number; PLUS a day-based split on CIC-IDS2017 (train Mon–Thu, test Fri) as the honesty check — expect and explain the drop [38][39]. On UNSW-NB15, keep the official temporal split [15].
- **Say in the report:** which dataset version you used and why; the 99% numbers are real but measure the benchmark — cite §5 and §7 to show you know that [5][36][38].

## 9. Pipeline (12 steps; details and per-step hours in 04-implementation.md)

Environment → download (form or mirror) → EDA (log-scale class chart, NaN/Inf audit) → cleaning (Inf fix, label normalization, drop identifiers/duplicates) → **split first, everything after** → baselines → main models → feature selection → imbalance ablation → evaluation (per-class + macro) → error analysis (tiny classes, Web-vs-BENIGN confusions) → SHAP explanation → persist model + demo script. Fit scalers/encoders on train only; test set touched once [35][36].

## 10. Mistakes that cost grades (each with its fix)

Leakage — scaling/SMOTE/feature-selection fitted before the split [35][36]; accuracy-only reporting on 80%-benign data [11][37]; duplicate/correlated flows straddling the split [9]; test-set tuning (fix: tune via CV, touch test once) [36]; ignoring tiny classes (report Heartbleed/Infiltration/Worms explicitly even when they fail) [11][37]; cherry-picked metrics (fix: declare the metric set in Methods before Results); silently using a flawed dataset version (fix: name the version, cite §5) [5][9].

## 11. Defense prep

**Plot order (one story):** class distribution (log scale) → pipeline diagram → confusion matrix → per-class F1 with macro vs weighted bars → SHAP top-20 → random-vs-day-split comparison (the money slide).

**3-sentence plain-English model explanation (rehearse verbatim):** "The dataset records millions of network conversations, each summarized by ~80 numbers — bytes, packets, timing. We train a model on labeled examples of normal traffic and known attacks until it learns which number patterns belong to which activity. Given a new conversation, it votes: normal, or one of the attack types we taught it."

**Professor questions, with honest answers:**
- *Would this catch real attacks?* Not guaranteed — lab capture, known tools, documented label errors; the same model drops to ~38% across datasets [5][9][40]. Say it before they ask; it reads as literature awareness, not weakness.
- *Why not deep learning?* Tree ensembles remain state-of-the-art on tabular data [29]; even DL-vs-ML papers' own best accuracy was RF 99.9% [25]; DL edges are ≤1.4 macro-F1 points and protocol-fragile — under leakage-free evaluation RF is the most robust model and a transformer's false-alarm rate grew 67× [30][31].
- *What about zero-days?* Supervised misuse detection only recognizes taught classes — hidden-attack recall collapsed to 0.175 for supervised MLPs while anomaly detectors held 0.69–0.84 [32]; semi-supervised CNN+One-Class-SVM is the published bridge [33].
- *Why these metrics?* Predicting BENIGN always scores 80%; 99.8% accuracy with zero detections happened [11][37].

## 12. Effort plan (estimates, one student)

Setup+EDA 6–10h; cleaning+pipeline 8–12h; models 8–12h; feature selection+imbalance 6–10h; evaluation+error analysis+SHAP 6–8h; day-split experiment 3–5h; report 12–20h; slides+demo+rehearsal 6–10h. Total ~55–87h; plan ~70. Cut in order: LightGBM comparison → SMOTE ablation → SHAP depth → beyond-5-fold CV. **Never cut:** the day-split honesty experiment, the per-class F1 table, and the dataset-flaws discussion — they are the cheapest way to look like an expert. Minimum-viable top-grade version: one dataset, RF+XGBoost vs LogReg/DT baselines, class weights, 20–40 features, macro/per-class F1 + confusion matrix + PR-AUC, one SHAP plot, the honesty slide, and a report that explains why 99% is a property of the benchmark.

## 13. Reading list (ranked for you)

1. Engelen et al. extended doc — what is actually wrong with the CSVs; read first [7]. 2. Rosay et al. LYCOS — the five problem categories + feature tricks to copy [8]. 3. Lanvin et al. — the unlabelled port scan; why fixing labels changes scores [9]. 4. Bacevicius et al. — what multiclass on raw imbalanced data really looks like [46]. 5. Frontiers survey — background + the 41%-outdated-datasets stat [43]. 6. Hossain et al. — why cross-dataset testing is the honest test [40]. 7. arXiv 2609.36039 — the template for a reproducible honest pipeline [45]. 8. Hussein & Répás + Manneh et al. + Singh et al. — typical comparative studies to model your experiments on [22][28][25].

## 14. What is NOT verified (do not cite these as fact)

The Liu et al. "per-attack corruption above 90% in web attacks" claim — seen only secondhand [45]. UNSW-NB15's "196 features" (42 one-hot encoded) — snippets only. The UNSW SharePoint link's current validity — unopened; use the GitHub/HF mirrors [14][15]. Heartbleed counted as 11 vs 21 in some papers — a CSV-variant discrepancy we could not fully reconcile [11]. The 11–15% "labelling inconsistency" figure from Liu et al. CNS 2022 — abstract snippet only. GAN-augmentation evidence on these specific datasets is thin (the systematic evaluation covered generative augmentation and found mostly negative effects [34]). IJISET (one comparative study) is a low-tier venue — weight its numbers accordingly. Exact column lists per CSV variant require opening the files — do it in week 1 and record them. Full gap lists: each 0X file's final section.

## Sources

[1] https://www.unb.ca/cic/datasets/ids-2017.html — Official CIC-IDS2017 dataset page (UNB CIC): schedule, sizes, license
[2] https://www.scitepress.org/papers/2018/66398/66398.pdf — Sharafaldin et al. ICISSP 2018 paper PDF (CIC-IDS2017, DOI verified)
[3] https://research.unsw.edu.au/projects/unsw-nb15-dataset — Official UNSW-NB15 dataset page (counts, split, license)
[4] https://arxiv.org/pdf/2101.05067 — Zoghi and Serpen: UNSW-NB15 per-class count tables
[5] https://lirias.kuleuven.be/server/api/core/bitstreams/2a74aeb2-61cf-452e-ba5b-8ddaf88f0ed8/content — Engelen/Rimmer/Joosen WTMC2021 paper PDF (CIC-IDS2017 flaws)
[6] https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html — WTMC2021 tools page: corrected dataset, per-label counts, BibTeX
[7] https://intrusion-detection.distrinet-research.be/WTMC2021/extended_doc.html — Engelen et al. WTMC2021 extended documentation
[8] https://dl.acm.org/doi/fullHtml/10.1145/3486622.3493973 — Rosay et al.: From CIC-IDS2017 to LYCOS-IDS2017 (WI-IAT 2021)
[9] https://hal.science/hal-03775466v1/document — Lanvin et al.: Errors in the CICIDS2017 dataset (CRiSIS 2022)
[10] https://intrusion-detection.distrinet-research.be/CNS2022/index.html — Error Prevalence in NIDS datasets (IEEE CNS 2022 companion page)
[11] https://www.emergentmind.com/topics/cic-ids2017-dataset — CIC-IDS2017 topic page: 13-class label distribution, preprocessing norms
[12] https://www.kaggle.com/datasets/dhoogla/cicids2017 — Kaggle cleaned CIC-IDS2017 mirror (270MB parquet, OneR AUROC 0.932 warning)
[13] https://www.kaggle.com/datasets/chethuhn/network-intrusion-dataset — Kaggle CIC-IDS2017 CSV mirror (reachable, HTTP 200)
[14] https://github.com/jamshaid120/UNSW_NB15-Complete-dataset — GitHub mirror: UNSW-NB15 official train/test CSVs ready to use
[15] https://huggingface.co/datasets/lacg030175/UNSW-NB15 — HF card: 44-feature official CSVs; temporal-vs-random split pitfall
[16] https://huggingface.co/datasets/Mouwiya/UNSW-NB15 — HF mirror: UNSW-NB15 simulation dates, MilCIS 2015 citation
[17] https://www.unb.ca/cic/datasets/nsl.html — Official NSL-KDD page: dataset withdrawn by CIC
[18] https://www.unb.ca/cic/datasets/ids-2018.html — Official CSE-CIC-IDS2018 page: AWS open-data bucket, no signup
[19] https://research.unsw.edu.au/projects/toniot-datasets — Official TON_IoT page (UNSW IoT/IIoT alternative)
[20] https://nvd.nist.gov/vuln/detail/CVE-2014-0160 — NVD: CVE-2014-0160 Heartbleed
[21] https://github.com/CanadianInstituteForCybersecurity/CICFlowMeter — Official CICFlowMeter repo
[22] https://doi.org/10.14569/ijacsa.2025.0161280 — Hussein and Repas 2025: ANOVA FS, RF/XGB 0.99 acc, macro-F1 0.86
[23] https://sciencepubco.com/index.php/JACST/article/download/30992/16456/63552 — Banadaki 2020: XGBoost 99.6%, macro-vs-weighted gap, Dst Port importance
[24] https://su.diva-portal.org/smash/get/diva2:1971980/FULLTEXT01 — Liedgren 2025 MSc thesis: 6 models on CICIDS2017 binary+multiclass
[25] https://www.mdpi.com/2076-3417/15/4/1903 — Singh et al. 2025: DL vs ML comparative, RF 99.9% wins
[26] https://pmc.ncbi.nlm.nih.gov/articles/PMC8771780 — PeerJ CS 2021: UNSW-NB15 5 classifiers, SMOTE+PCA, class distribution
[28] https://par.nsf.gov/servlets/purl/10560149 — Manneh et al. 2024: RF 99.64% vs SVM 78.87% on UNSW-NB15
[29] https://arxiv.org/abs/2207.08815 — Grinsztajn et al. NeurIPS 2022: trees beat DL on tabular data
[30] https://www.nature.com/articles/s41598-021-91805-z/tables/5 — HAGRU Table 5: XGBoost vs CNN/LSTM per-class comparison
[31] https://arxiv.org/pdf/2606.11098v1.pdf — Moczkodan and Ragab 2026: leakage-free eval, RF most robust, FAR 67x
[32] https://arxiv.org/html/2506.19877v1 — Xu and Liu 2025: supervised DL collapses on unknown attacks
[33] https://link.springer.com/article/10.1038/s41598-026-55170-z — Tripathy et al.: CNN features + One-Class SVM for zero-day
[34] https://arxiv.org/abs/2408.16034 — Wolff et al. 2024: 42 resampling combos mostly negative
[35] https://pmc.ncbi.nlm.nih.gov/articles/PMC11935776 — Alturayeif and Hassine: data leakage taxonomy (SMOTE-before-split)
[36] https://arxiv.org/html/2010.09470v2 — Arp et al. USENIX Sec 2022: Dos and Don'ts, 73% data snooping
[37] https://www.themoonlight.io/en/review/evaluating-mcc-for-low-frequency-cyberattack-detection-in-imbalanced-intrusion-detection-data — MCC review: 99.8% accuracy, zero Heartbleed detections, MCC=0
[38] https://www.preprints.org/manuscript/202606.0903 — Evaluation Protocol Is the Hidden Variable: macro-F1 0.79 to 0.02 chronological
[39] https://thesai.org/Downloads/Volume17No8/Paper_51-Feature_Selection_Versus_Feature_Extraction.pdf — Abdessamad and Tazi: FS conclusions invert under temporal splits
[40] https://arxiv.org/html/2605.04407v1 — Hossain et al. 2026: cross-dataset collapse 95% to 38%
[41] https://sdm.lbl.gov/oapapers/tmis2020-kim.pdf — LBNL/Nakashima: 6% of features on IDS2017 preserve detection
[42] https://frontiersin.org/articles/10.3389/frai.2026.1950536/full — AFI-ID: top CICIDS2017 feature rankings
[43] https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2024.1387354/full — Frontiers CS survey 2024: 41% of studies use outdated datasets
[44] https://link.springer.com/article/10.1007/s10207-023-00682-2 — IJIS PRISMA systematic review of NIDS literature
[45] https://arxiv.org/html/2609.36039v1 — 2026 reproducible benchmark: NAT label fix, macro-F1 tiers
[46] https://epubl.ktu.edu/object/elaba:171314285/171314285.pdf — Bacevicius 2023: raw imbalanced 28-class macro-F1 (CART 0.97, MLP 0.27)
[47] https://www.nature.com/articles/s41598-024-84879-y — Abiramasundari and Ramaswamy 2025: RF 98.9% CICIDS2017
[48] https://arxiv.org/pdf/1811.05372 — Divekar et al. 2018: UNSW-NB15 benchmarking, SMOTE train-only
[50] https://arxiv.org/html/2401.12262v1 — Oversampling + stacking embedding on UNSW-NB15 (optimistic reading)
