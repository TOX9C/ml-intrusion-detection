# Literature deep-dive: ML-based intrusion detection (key papers, surveys, dataset criticisms, trends 2015–2026)

Researcher: parallel subagent (literature track, 03). Compiled: 2026-10-19.
Project: "Machine Learning-Based Intrusion Detection for Cybersecurity" (student, ethical-hacking class; datasets: CIC-IDS2017 / UNSW-NB15).
Method note: every fact below cites a page actually opened (web_extract). Search snippets were used only as leads, never as sources. Claims I could not verify are marked TODO/COULD NOT VERIFY. Where sources disagree, both readings are reported.

## 0. Fetch log (URLs actually opened, in order)

1. https://intrusion-detection.distrinet-research.be/WTMC2021/extended_doc.html — Engelen et al. WTMC2021 extended documentation (CICIDS2017/CICFlowMeter flaws)
2. https://hal.science/hal-03775466v1/document — Lanvin et al., "Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes"
3. https://dl.acm.org/doi/fullHtml/10.1145/3486622.3493973 — Rosay et al., "From CIC-IDS2017 to LYCOS-IDS2017" (WI-IAT '21)
4. https://www.unb.ca/cic/datasets/ids-2017.html — official CIC-IDS2017 dataset page (CIC/UNB)
5. https://research.unsw.edu.au/projects/unsw-nb15-dataset — official UNSW-NB15 dataset page (UNSW)
6. https://arxiv.org/pdf/2605.04407v1 — Hossain et al., "Assessing Generalisation Capability of ML Models for Intrusion Detection" (2026)
7. https://arxiv.org/html/2401.12262v1 — "ML-based network intrusion detection for big and imbalanced data using oversampling, stacking feature embedding and feature extraction"
8. https://arxiv.org/html/2509.09564v1 — "What Does Normal Even Mean? Evaluating Benign Traffic in Intrusion Detection Datasets"
9. https://arxiv.org/html/2609.36039v1 — "Multi-Class, Multi-Tier Network Intrusion Detection: A Comprehensive and Reproducible Benchmark" (2026)
10. https://par.nsf.gov/servlets/purl/10560149 — Manneh et al., "A Comparative Analysis of Random Forest and Support Vector Machine Techniques on the UNSW-NB15 Dataset" (ICR 2024, LNNS 1058)
11. https://www.nature.com/articles/s41598-024-84879-y — Abiramasundari & Ramaswamy, "DDoS attack detection using supervised ML algorithms", Scientific Reports 15:13098 (2025)
12. https://link.springer.com/article/10.1007/s10207-023-00682-2 — "A systematic literature review for network intrusion detection system (IDS)", Int. J. Information Security (2023)
13. https://epubl.ktu.edu/object/elaba:171314285/171314285.pdf — Bacevicius & Paulauskaite-Taraseviciene, "ML Algorithms for Raw and Unbalanced Intrusion Detection Data in a Multi-Class Classification Problem", Appl. Sci. 13:7328 (2023)
14. https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2024.1387354/full — "Unveiling machine learning strategies and considerations in IDS: a comprehensive survey", Frontiers in Computer Science (2024)
15. https://ijiset.com/vol13/v13s6/IJISET_V13_I06_06.pdf — "Comparative Assessment of Common ML Techniques for Network Intrusion Detection Using the CIC-IDS2017 Dataset", IJISET Vol 13 Issue 06 (June 2026)
16. https://arxiv.org/abs/2605.04407 — abstract page of source 6
17. https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/ntw2.12128 — Maseer et al., "Meta-analysis and systematic review for anomaly NIDS", IET Networks (2024)
18. https://intrusion-detection.distrinet-research.be/CNS2022/index.html — "Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018" (IEEE CNS 2022 companion page)
19. https://arxiv.org/html/2501.07475 — "A Novel Approach to Network Traffic Analysis: the HERA tool" (2025)

(Also consulted locally: 01-datasets.md from the sibling datasets track, for context only — not cited as a web source.)

## 1. The canonical "dataset criticism" strand (the most important literature for this project)

This is the single most consequential body of work for anyone using CIC-IDS2017: a series of papers (2021–2026) auditing the dataset and its flow-extraction tool (CICFlowMeter), finding that many published high-accuracy results are built on flawed ground truth.

### 1.1 Engelen, Rimmer & Joosen — "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study" (IEEE SPW 2021) + extended doc
[Source 1]
- The findings affect the CSV files everyone trains on. Issues originate in the faulty CICFlowMeter tool and in the labelling process. Other CIC datasets relying on CICFlowMeter-V3 (CSE-CIC-IDS2018, CIC-DDoS2019) may also be affected.
- TCP flag counts in the entire dataset are 0 or 1 only — a bug that incremented flag counts only for the first packet of a flow; fixed by the original authors only on 15 Oct 2019.
- TCP flows are terminated on the first FIN packet, contrary to the TCP spec; combined with the 120-second timeout this inverts flow direction for subsequent flows, so genuinely malicious flows get labelled BENIGN.
- The attack time frames on the official CICIDS2017 webpage are not accurate; the labelling cannot be exactly reproduced from public info.
- DoS Hulk was misimplemented: the Python tool used urllib2, which forces `Connection: close` instead of `Keep-Alive`, rendering the attack "almost completely ineffective" — the web server kept responding (158,469 Hulk flows vs 7,567 GoldenEye flows). The authors recommend NOT using DoS Hulk as a malicious class; a model with high recall on it has learned the tool's behaviour, not a DoS pattern.
- Shortcut-learning warning: the victim Apache's KeepAliveTimeout=5s means models can learn "5-second keep-alive" as the DoS GoldenEye signature and won't generalise to other servers; same for Slowloris/SlowHTTPtest with server timeout settings.
- The regenerated (fixed) dataset and labelling code are public (WTMC2021-Code repo).

### 1.2 Rosay, Carlier, Cheval & Leroux — "From CIC-IDS2017 to LYCOS-IDS2017" (WI-IAT '21)
[Source 3]
- Five categories of CSV problems: duplicate features (4 pairs, e.g. "Fwd Header Length" duplicated), feature calculation errors (21 miscalculated features: integer division instead of float, NaN/Infinity without divide-by-zero checks, negative durations from misordered packets), incorrect protocol detection (assigns IPv4/IPv6 to ARP/LLDP/CDP packets by pattern-matching instead of Ethertype; ICMP/IGMP/SCTP misclassified), inappropriate TCP session termination (one TCP connection → ~3 flows; RST ignored), and labelling issues.
- Labelling was done with proprietary software that is not publicly available, so it cannot be repeated or reviewed. In some cases, traffic labelled benign "seems closer to the portscan attack pattern".
- The exact CICFlowMeter version that produced the shipped ISCX CSVs cannot be identified — it is impossible to exactly reproduce the CSVs from the PCAPs.
- They released LycoSTand (open extractor) + LYCOS-IDS2017, a corrected dataset; corrections "improve the standard metrics for all tested algorithms". Thursday-afternoon recording was dropped entirely because labels could not be decided.
- Feature-selection detail: with Pearson/Spearman correlation analysis they removed 34 features from LYCOS-IDS2017 (30 from CIC-IDS2017) at a 97% correlation threshold; they also dropped IPs/source ports/timestamps to prevent the model from learning testbed trivia (a leakage safeguard directly reusable in the student project).

### 1.3 Lanvin, Camaïs-Brouteau & Granboulan (HAL preprint) — "Errors in the CICIDS2017 dataset…"
[Source 2]
- Four further issues beyond Engelen et al.: (1) unsorted PCAPs make CICFlowMeter invert flow source/destination (SYN-ACK read before SYN) → wrong direction → wrong labels since labelling is IP-direction-based; (2) incoherent timestamps; (3) ~5% of captured packets are duplicated; (4) an entire port-scan attack during Thursday's infiltration window was never labelled — tens of thousands of flows ("only 36 network flows are labelled as part of the infiltration").
- Impact: after fixing the dataset and relabelling, models lose ~20% recall on the newly labelled port-scan attack — i.e., corrected ground truth measurably changes published-style results.
- They also released a fixed CICFlowMeter and corrected dataset, and investigate why some literature references still show high recall/precision despite the labelling issues.

### 1.4 Engelen et al. follow-up — "Error Prevalence in NIDS datasets" (IEEE CNS 2022)
[Source 18]
- Critical review of CIC-IDS-2017 AND CSE-CIC-IDS2018; "a large number of previously undocumented errors throughout the dataset creation lifecycle, including in attack orchestration, feature generation, documentation, and labeling. The errors destabilize the results and challenge the findings of numerous publications that have relied on it as a benchmark."
- Recommendation: always release labelling logic for any dataset. A corrected/improved version of CICIDS2017 (WTMC2021 group) is linked from this page.

### 1.5 2026 reproducible benchmark — "Multi-Class, Multi-Tier Network Intrusion Detection" (arXiv 2609.36039)
[Source 9]
- States plainly: many existing studies "produced inflated results and unreliable benchmarks due to critical oversights… from data collection and labeling to feature engineering and model training and evaluation."
- Documents the NAT problem: the public attack description lists attacker 205.174.165.73, but traffic in the captured subnet is post-NAT (source IP 172.16.0.1); a literal implementation of the public address rules "can miss attack flows or assign them to the wrong class". They fix labels via timestamp-aware 5-tuple exact matching from PCAPs.
- Cites prior work reporting "per-attack corruption above 90% in some web-attack settings" (Liu et al. audit — I only saw this secondhand, see Gaps).
- Argues accuracy/weighted-F1 are "dominated by benign traffic" and hide minority-class failure (Bot, Web Attack, Heartbleed, SQL Injection); uses macro-F1 at three tiers (binary / 9-class family / 15-class fine).
- Best fine-tier result: soft-voting ensemble of Random Forest + XGBoost + LightGBM, macro-F1 0.955 (fine), 0.980 (coarse), 0.999 (binary). Gradient-boosted trees and simple ensembles consistently strongest; remaining errors concentrate in rare attacks.
- Recommendation for future work: don't publish yet another tabular model comparison unless it adds new data, richer features, rare-class methodology, or cross-dataset validation — a useful framing for how the student's project can be honest and still valuable.

### 1.6 HERA tool paper (2025) — the flaws propagate
[Source 19]
- Datasets generated with CICFlowMeter "contain inaccuracies… incorrect flow descriptions, incoherent timestamps, duplicate data, and omitted attacks"; despite this, recent datasets (CRCDDoS2022, 5GC PFCP, CIPMAIDS2023-1) were still created with CICFlowMeter.
- Introduces HERA, an open-source flow/feature/labelling generator validated on UNSW-NB15.
- Notes a flow-count discrepancy of ~23,204 flows in UNSW-NB15's Argus CSVs and ~339,727 additional flows in the final labelled set likely added by Bro-IDS/Zeek processing — evidence that even UNSW-NB15's published flow counts depend on tool pipeline details.

## 2. Surveys & the state of the field

### 2.1 Systematic literature review (Int. J. Information Security, 2023)
[Source 12]
- PRISMA-compliant review of anomaly-, signature-, and hybrid-based NIDS across 7 databases; 776 items identified, 71 selected for synthesis. Prior reviews skewed toward anomaly/deep-learning; signature and hybrid approaches were under-reviewed.
- Identifies unresolved challenges and unexplored areas (used here to justify the project's scope: supervised anomaly-style detection on modern datasets is mainstream and well-supported).

### 2.2 Frontiers in Computer Science survey (2024)
[Source 14]
- Key quotable finding: "41% of proposed methodologies were tested on outdated datasets such as KDD Cup'99 and NSL-KDD, limiting their effectiveness in detecting modern network attacks" — i.e., nearly half the recent literature still benchmarks on data from 1999/2009.
- Also finds: recent developments favour DL approaches for accuracy gains, but DL complexity demands significant compute, challenging real-time deployment; binary classification generally outperforms multi-class (precise results, low FP/FN), while multi-class is more computationally intensive and less effective.
- Practical implication for the report: justify choosing CIC-IDS2017/UNSW-NB15 precisely because they are the "modern" alternatives to KDD99/NSL-KDD.

### 2.3 IET Networks meta-analysis & systematic review (2024)
[Source 17]
- Maseer et al., meta-analysis of anomaly-NIDS studies 2017–2022; compares DL vs traditional ML quantitatively (algorithms, datasets, validation methodology, classification tasks, detection time); discusses dataset-driven trends and challenges. (Full results tables were not captured in my fetch — see Gaps.)

## 3. Typical published results (both readings reported)

Numbers vary widely between papers — preprocessing, splits, class merging, and balancing choices differ. Two honest readings:

Reading A (the optimistic majority): tree ensembles reach 98–99.9% accuracy.
- Abiramasundari & Ramaswamy (Sci Rep 2025) [Source 11]: on CICIDS2017, RF best at 98.9% accuracy (PCA-based feature selection; SVM/LR/KNN/DT compared; datasets CICIDS2017/2018, CICDDoS2019).
- Manneh et al. (ICR 2024) [Source 10]: UNSW-NB15, RF 99.64% accuracy (4454 TP, 31 FP, 1 FN) vs SVM 78.87% (1815 FN); with SMOTE, RF 99.63% vs SVM 89% — RF robust to imbalance, SVM not.
- Chen et al. (arXiv 2401.12262, 2024) [Source 7]: with oversampling + stacking feature embedding, RF 99.59% and Extra Trees 99.95% accuracy on UNSW-NB15.

Reading B (the careful minority): with corrected labels, macro metrics, and all classes kept, headline accuracy is much lower and rare classes are the problem.
- Bacevicius & Paulauskaite-Taraseviciene (Appl. Sci. 2023) [Source 13]: 28-class task on raw imbalanced CIC-IDS2017 + CSE-CIC-IDS2018; CART decision tree best with average macro F1 0.96878; RF macro F1 0.83882; MLP macro F1 0.27127 (misses whole attack classes); LR macro F1 0.13566 (fails to detect Bot, Heartbleed, Infiltration, PortScan, SSH/FTP-Patator at all). RF's lowest per-class score: Infiltration at F1 13.45%.
- IJISET (June 2026) [Source 15]: LR 82.90%, SVM 83.23%, RF 93.67%, XGBoost 94.43% accuracy (ROC-AUC 98.13%) on SMOTE-balanced CIC-IDS2017, with SHAP showing flow duration features most influential; emphasizes accuracy alone is misleading under imbalance, and XAI (SHAP) to fix the black-box problem for SOC analysts.
- 2026 benchmark [Source 9]: fine-grained 15-class macro-F1 tops out at 0.955 even with a tuned ensemble and corrected labels; binary is 0.999. The gap between binary and fine-grained numbers IS the literature's inflation story.

Reconciliation for the student's report: "accuracy" on this dataset mostly measures the ability to recognise benign traffic (~80% of rows); the meaningful numbers are per-class/macro F1 on the attack classes, and honest papers converge to roughly 0.85–0.97 macro F1 with tree ensembles, far from the 99.9% headlines.

## 4. Cross-dataset generalisation (recent trend, 2025–2026)

- Hossain et al. (arXiv 2605.04407, 2026) [Sources 6, 16]: RF gets 95.08% accuracy on UNSW-NB15 and 99.79% on TON_IoT same-dataset, but under 40% accuracy when trained on one and tested on the other. "High accuracy within a single dataset does not necessarily guarantee reliable performance in unseen network environments." (Cross-dataset tests used only 7 common features, which partly explains the drop — both readings noted.)
- "What Does Normal Even Mean?" (arXiv 2509.09564) [Source 8]: questions the single monolithic BENIGN class; clusters benign traffic and evaluates whether sub-classing improves detection. Also states CIC-IDS2017 contains 2,830,742 instances — 2,273,097 benign vs 557,646 attack instances across 14 attack categories with 80 features (usable as sanity-check figures).
- The 2026 benchmark [Source 9] similarly argues future work must include cross-dataset validation; the WTMC/CNS2022 group's whole program is about label quality destabilising benchmarks.
- Trend summary for the report: the field's frontier (2022–2026) has moved from "another 99% accuracy model" to (a) fixing datasets, (b) honest metrics (macro-F1, per-class), (c) explainability (SHAP/LIME), and (d) generalisation testing. A student project that acknowledges label flaws, reports per-class results, and tries one cross-dataset or corrected-dataset experiment is aligned with where the literature is heading.

## 5. Official dataset pages (anchor citations for the report's background section)

- CIC-IDS2017 [Source 4]: created by the Canadian Institute for Cybersecurity (UNB); 5 days of captures (Mon Jul 3 – Fri Jul 7, 2017); labeled flows + full-payload PCAPs; MachineLearningCSV.zip and GeneratedLabelledFlows.zip publicly available; cite the ICISSP 2018 paper (Sharafaldin, Lashkari, Ghorbani).
- UNSW-NB15 [Source 5]: created with IXIA PerfectStorm in the Cyber Range Lab of the Australian Centre for Cyber Security; 100 GB of raw pcap; 49 features via Argus/Bro-IDS + 12 custom algorithms; nine attack families (Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode, Worms); free for academic research in perpetuity, commercial use prohibited; cite Moustafa & Slay papers.

## 6. Reading list for the student (ranked, plain-language)

1. Engelen et al. extended doc [1] — what's actually wrong with CIC-IDS2017's CSVs; plain, concrete, with pictures. Read first.
2. Rosay et al. LYCOS-IDS2017 [3] — the five categories of CSV problems + feature-selection ideas you can copy.
3. Lanvin et al. [2] — the unlabelled port scan; why "fix the labels" changes your scores.
4. Bacevicius & Paulauskaite-Taraseviciene [13] — what multi-class on imbalanced data really looks like, with XAI.
5. Frontiers survey [14] — one-stop background; the "41% use outdated datasets" stat.
6. Hossain et al. [6/16] — why cross-dataset testing is the honest test.
7. 2026 benchmark [9] — the template for a reproducible, honest evaluation pipeline (macro-F1, tiers, corrected labels).
8. Sci Rep [11] + Manneh et al. [10] + IJISET [15] — typical comparative studies to model the experiments on (and to cite for "RF/XGBoost are the strong baselines").

## 7. Disagreements between sources (report both)

- Headline accuracy: 98.9–99.9% (Sources 7, 10, 11) vs 83–94% under SMOTE-balanced multi-class protocols (Source 15) and macro-F1 0.84–0.97 (Sources 9, 13). Both are "true"; they measure different things.
- Whether UNSW-NB15 or CIC-IDS2017 is "better": LYCOS/WTMC authors treat CIC-IDS2017's flaws as disqualifying without fixes; the Frontiers survey and most 2024–2026 comparative papers still use it as the default modern benchmark. UNSW-NB15 is less audited in this literature strand (HERA [19] notes its own flow-count quirks).
- Nature Sci Rep [11] reports SVM as best on CICIDS2018 (98.7%) while Manneh et al. [10] report SVM far behind RF on UNSW-NB15 — dataset-dependent, not a contradiction, but shows model choice must be justified per dataset.

## 8. Gaps / could not verify

- Liu et al. audit ("per-attack corruption above 90% in web-attack settings") — cited secondhand in [9]; I did not open the primary source. COULD NOT VERIFY.
- Springer IJIS review [12]: fetch captured abstract + references only; the 71 selected studies' detailed findings were in the truncated middle. Category-level claims above rely on the abstract.
- IET meta-analysis [17]: fetch captured metadata/authors, not the numeric meta-analysis tables.
- Peer-review status of arXiv 2609.36039 and arXiv 2605.04407 (both 2026 preprints) is unconfirmed.
- I did not open any primary source on KDD-Cup99/NSL-KDD criticisms (they appear only as background in opened papers).
- No deep-learning-primary paper was opened in full (CNN/LSTM comparisons appear only inside surveys and my search leads).
- IJISET's own quality metrics (e.g., "Impact Factor 6.72") are the journal's self-description; treat the venue as low-tier and weight its numbers accordingly.

## 9. Verified citation metadata for the canonical papers (added by lead agent)

> Queried live via the OpenAlex API (api.openalex.org, retrieved 2026-10-19). Citation counts change daily — cite as "approx., OpenAlex, Oct 2026". These are the report-ready anchor references with verified DOIs.

| # | Paper | Venue / Year | DOI | Citations |
|---|---|---|---|---|
| 1 | Sharafaldin, Lashkari & Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization" | ICISSP 2018 | 10.5220/0006639801080116 | ~4,970 |
| 2 | Moustafa & Slay, "UNSW-NB15: a comprehensive data set for network intrusion detection systems" | MilCIS 2015 | 10.1109/MilCIS.2015.7348942 | ~3,980 |
| 3 | Moustafa & Slay, "The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set" | Inf. Security Journal: A Global Perspective, 2016 | 10.1080/19393555.2015.1125974 | ~1,100 |
| 4 | Tavallaee, Bagheri, Lu & Ghorbani, "A detailed analysis of the KDD CUP 99 data set" | IEEE CISDA 2009 (the NSL-KDD paper) | 10.1109/CISDA.2009.5356528 | ~5,330 |
| 5 | Engelen, Rimmer & Joosen, "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study" | IEEE SPW 2021 | 10.1109/SPW53761.2021.00009 | ~192 |
| 6 | Rosay, Carlier, Cheval & Leroux, "From CIC-IDS2017 to LYCOS-IDS2017: A corrected dataset for better performance" | WI-IAT 2021 | 10.1145/3486622.3493973 | ~24 |
| 7 | Lanvin, Gimenez, Han, Majorczyk, Mé & Totel, "Errors in the CICIDS2017 Dataset and the Significant Differences in Detection Performances It Makes" | CRiSIS 2022, Springer LNCS (published 2023) | 10.1007/978-3-031-31108-6_2 | ~43 |
| 8 | Grinsztajn, Oyallon & Varoquaux, "Why Do Tree-Based Models Still Outperform Deep Learning on Typical Tabular Data?" | NeurIPS 2022 (Datasets & Benchmarks) | (arXiv 2207.08815; OpenAlex DOI record 10.52202/068431-0037) | ~780 |
| 9 | Arp, Quiring, Pendlebury, Warnecke, Pierazzi, Wressnegger, Cavallaro & Rieck, "Dos and Don'ts of Machine Learning in Computer Security" | USENIX Security 2022 (arXiv 2010.09470) | 10.48550/arxiv.2010.09470 | ~220 (arXiv record) |
| 10 | Liu, Ting & Zhou, "Isolation-Based Anomaly Detection" (Isolation Forest) | ACM TKDD 6(1), 2012 | 10.1145/2133360.2133363 | ~2,080 |
| 11 | Pendlebury, Pierazzi, Jordaney, Kinder & Cavallaro, "TESSERACT: Eliminating Experimental Bias in Malware Classification across Space and Time" | USENIX Security 2019 (arXiv 1807.07838) | 10.48550/arxiv.1807.07838 | ~266 (arXiv record) |

Correction to the research brief: the 2016 UNSW-NB15 evaluation paper is by Moustafa & Slay (two authors — no "Hu"); OpenAlex confirms. Also note: the DOI sometimes written "10.1109/SPW53761.00009" resolves to the same SPW 2021 paper as "10.1109/SPW53761.2021.00009" (item 5 above).

## 10. Framing for the report: misuse vs anomaly detection (added by lead agent)

- **Misuse detection** (a.k.a. signature-based): learn from labeled examples of known attacks; excellent precision on known attacks, blind to genuinely novel ones. **Anomaly detection** (a.k.a. behavior-based): learn what "normal" looks like and flag deviations; can catch unknown attacks but produces more false positives. Standard taxonomy, as covered by the two opened surveys [Sources 12, 14], which also note hybrid systems.
- **This project, as described, is supervised multiclass classification = misuse detection** on flow features. That is the right scope for a class project: labeled data exists, results are measurable and comparable with the literature.
- **The anomaly-detection extension** (one paragraph in the report / one defense answer): train on BENIGN flows only, flag deviations — classic methods are Isolation Forest (Liu, Ting & Zhou 2012, ~2,080 citations, item 10), One-Class SVM, or an autoencoder reconstruction-error threshold. Evidence this matters: when three attack types were hidden as "unknown", supervised models' recall collapsed (0.175) while unsupervised anomaly detectors kept recall 0.69–0.84 on the same task (Xu & Liu, opened in 02-methods-results.md §2); and CNN features + One-Class SVM reached >98% metrics for zero-day-style detection (Tripathy et al., opened in 02 §2).
