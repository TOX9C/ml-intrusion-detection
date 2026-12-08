# Datasets deep-dive: CIC-IDS2017 & UNSW-NB15 (ML-based IDS student project)

Researcher: parallel subagent (datasets track). Compiled: 2026-10-19 (final update after verification round).
Purpose: expert reference for "Machine Learning-Based Intrusion Detection for Cybersecurity" — dataset origins, exact figures, download URLs, known flaws, alternatives, preprocessing, citations.
Method note: every fact cites a page actually opened (web_extract / curl / browser). Search snippets are leads only, never cited. Unverified claims marked TODO/COULD NOT VERIFY; disagreements reported with both readings.

## 0. Fetch log (URLs actually opened)
1. https://www.unb.ca/cic/datasets/ids-2017.html — official CIC-IDS2017 page (schedule, sizes, IPs, download link)
2. https://research.unsw.edu.au/projects/unsw-nb15-dataset — official UNSW-NB15 page (origin, 49 features, 2,540,044 records, train/test 175,341/82,332, SharePoint download, licensing)
3. https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html — Engelen et al. WTMC2021 tools page (regenerated dataset, per-label flow counts, BibTeX)
4. https://www.unb.ca/cic/datasets/ids-2018.html — official CSE-CIC-IDS2018 page (7 attack scenarios, AWS S3 open bucket, 80 features)
5. https://www.unb.ca/cic/datasets/nsl.html — official NSL-KDD page ("no longer available" notice, advantages over KDD'99, file list)
6. https://research.unsw.edu.au/projects/toniot-datasets — official TON_IoT page (IoT/IIoT/OS telemetry + network datasets)
7. https://arxiv.org/pdf/2101.05067 — Zoghi & Serpen, "UNSW-NB15 Computer Security Dataset: Analysis through Visualization" (per-class train/test counts, full-set class counts)
8. https://www.kaggle.com/datasets/dhoogla/cicids2017 — Kaggle CIC-IDS2017 mirror (size, license, cleaning, AUROC .932 note)
9. https://huggingface.co/datasets/Mouwiya/UNSW-NB15 — HF UNSW-NB15 mirror (simulation dates, MilCIS 2015 citation w/ DOI)
10. https://www.emergentmind.com/topics/cic-ids2017-dataset — CIC-IDS2017 topic page (2,830,743 flows, 13-class label table, IR > 2×10^5, preprocessing norms)
11. https://www.scitepress.org/papers/2018/66398/66398.pdf — original ICISSP 2018 paper PDF (title, pages 108–116, DOI 10.5220/0006639801080116, 11 criteria, >80 features)
12. https://lirias.kuleuven.be/server/api/core/bitstreams/2a74aeb2-61cf-452e-ba5b-8ddaf88f0ed8/content — Engelen/Rimmer/Joosen WTMC2021 paper PDF (flaw quantification, 80 features, 15 classes, >2.8M traces, corrected-dataset URL). (Round 1 opened this via the lirias.kuleuven.be/retrieve/713070/ redirect; the DOI string 10.1109/SPW53761.00009 was recorded in round 1 via a doi.org lookup and is not re-verified this round.)
13. https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15 — Kaggle UNSW_NB15 mirror (reachable; lists NUSW-NB15_features.csv with feature descriptions)
14. https://huggingface.co/datasets/lacg030175/UNSW-NB15 — HF card of the official train/test CSVs (44 features excluding id; `random` config has 49 incl. IPs/ports; standard vs random split accuracy 85–93% vs 97–99.6%)
15. https://nvd.nist.gov/vuln/detail/CVE-2014-0160 — NVD Heartbleed entry (OpenSSL 1.0.1 before 1.0.1g heartbeat buffer over-read, CWE-125)

## 1. CIC-IDS2017
### Origin & paper
- Created by Canadian Institute for Cybersecurity (CIC), University of New Brunswick (UNB); authors Iman Sharafaldin, Arash Habibi Lashkari, Ali A. Ghorbani. Paper: "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", 4th International Conference on Information Systems Security and Privacy (ICISSP), Portugal, January 2018. [unb.ca/cic/datasets/ids-2017.html]
- Citation VERIFIED from the paper PDF itself: In Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP 2018), pages 108–116, ISBN 978-989-758-282-0, DOI: 10.5220/0006639801080116. [scitepress.org/papers/2018/66398/66398.pdf]
- Built on B-Profile system (Sharafaldin et al. 2016) profiling abstract behaviour of 25 users across HTTP, HTTPS, FTP, SSH, email protocols, to generate naturalistic benign background traffic. [unb.ca/cic/datasets/ids-2017.html]
- Design targeted 11 criteria for a reliable benchmark dataset (complete network config, complete traffic, labelled, complete interaction, complete capture, available protocols, attack diversity, heterogeneity, feature set, metadata) — confirmed in the paper itself, citing Gharib et al. 2016. [scitepress PDF; unb.ca page]
- Paper abstract: dataset "contains benign and seven common attack network flows" and "more than 80 network traffic features extracted ... by using CICFlowMeter". [scitepress PDF]

### Testbed & schedule (Mon Jul 3 – Fri Jul 7, 2017, 9 a.m.–5 p.m.)
- Capture period: started 9 a.m. Monday July 3, 2017, ended 5 p.m. Friday July 7, 2017 (5 days). Monday = benign only. Attacks executed mornings and afternoons Tue–Fri. [unb.ca/cic/datasets/ids-2017.html]
- Per-day PCAP sizes: Monday 11.0 GB, Tuesday 11 GB, Wednesday 13 GB, Thursday 7.8 GB, Friday 8.3 GB (total ≈ 51.1 GB). [unb.ca/cic/datasets/ids-2017.html]
- Monday: benign normal human activities only.
- Tuesday: Brute Force — FTP-Patator (9:20–10:20), SSH-Patator (14:00–15:00). Attacker: Kali 205.174.165.73; victim: web server Ubuntu (205.174.165.68 / 192.168.10.50).
- Wednesday: DoS slowloris (9:47–10:10), DoS Slowhttptest (10:14–10:35), DoS Hulk (10:43–11:00), DoS GoldenEye (11:10–11:23); Heartbleed on port 444 (15:12–15:32) vs Ubuntu12 server.
- Thursday: Web Attack – Brute Force (9:20–10:00), XSS (10:15–10:35), SQL Injection (10:40–10:42); Infiltration — Dropbox download/Metasploit on Win Vista (14:19–14:35), Cool disk on MAC (14:53–15:00), second Dropbox download on Vista + portscan via Nmap (15:04–15:45).
- Friday: Botnet ARES (10:02–11:02); Port Scan with firewall on/off incl. Nmap scan variants (13:55–15:29); DDoS LOIT (15:56–16:16) from three Win 8.1 machines (205.174.165.69–71). [unb.ca/cic/datasets/ids-2017.html]
- Testbed network: firewall 205.174.165.80/172.16.0.1, DNS+DC 192.168.10.3, attacker network (Kali + 3 Win), victim network with ~12 machines incl. Ubuntu servers, Win 7/8.1/Vista/10, Mac; NAT on firewall. [unb.ca/cic/datasets/ids-2017.html]
- DISAGREEMENT NOTED: emergentmind.com describes the CIC-IDS2017 testbed as "50 attacker machines, 420 victim servers, and five emulated departmental networks" — but per the official CSE-CIC-IDS2018 page that 50-attacker/420-victim/5-department infrastructure belongs to CSE-CIC-IDS2018, not IDS2017; the official 2017 page describes the small testbed above. Trust the official pages; emergentmind conflates the two. [emergentmind.com/topics/cic-ids2017-dataset vs unb.ca/cic/datasets/ids-2018.html]

### Attack categories (as implemented per official page)
1. BENIGN — normal human background traffic (all 5 days)
2. FTP-Patator — brute-force password guessing against FTP service (Tue)
3. SSH-Patator — brute-force password guessing against SSH service (Tue)
4. DoS slowloris — slow DoS holding many partial HTTP headers open (Wed)
5. DoS Slowhttptest — slow HTTP DoS variant holding HTTP headers open (Wed)
6. DoS Hulk — high-rate HTTP DoS generating many unique requests (Wed; misimplemented, see §2)
7. DoS GoldenEye — high-rate HTTP DoS variant keeping many sessions alive (Wed)
8. Heartbleed — OpenSSL memory-disclosure (Wed). CVE VERIFIED: CVE-2014-0160, "TLS and DTLS implementations in OpenSSL 1.0.1 before 1.0.1g do not properly handle Heartbeat Extension packets ... buffer over-read", CWE-125; in CISA Known Exploited Vulnerabilities catalog. [nvd.nist.gov/vuln/detail/CVE-2014-0160]
9. Web Attack – Brute Force (Thu)
10. Web Attack – XSS (Thu)
11. Web Attack – SQL Injection (Thu)
12. Infiltration — Dropbox download exploit + Metasploit meterpreter, then internal portscan (Thu)
13. Botnet ARES (Fri)
14. Port Scan — internal port scanning (Nmap variants) (Fri)
15. DDoS LOIT — distributed DoS from 3 attacking Windows hosts (Fri)

### Features & formats
- Official page: "more than 80 network flow features" extracted with CICFlowMeter; flows CSV. MachineLearningCSV.zip (ML/DL CSVs) and GeneratedLabelledFlows.zip (labeled flows) publicly available; full PCAPs with payloads. [unb.ca/cic/datasets/ids-2017.html]
- Feature-count readings (report both): Engelen et al. paper text says "a feature vector of 80 extracted high-level statistical features" and "over 2.8 million traffic traces categorized into 15 classes" [lirias PDF]; round-1 notes recorded "83 features excluding label" for CICFlowMeter output (CICFlowMeter produces 83 columns + label in some builds); emergentmind says "CICFlowMeter-V3 produces 80 numeric flow features" and one pipeline uses "78-dimensional, real-valued feature vector" [emergentmind]. Exact per-file column lists of the released CSV variants (MachineLearningCSV.zip vs GeneratedLabelledFlows.zip vs the Kaggle "MachineLearningCVE" variant) — COULD NOT VERIFY without opening the files; treat "~80–85 columns incl. identifiers + label" as the honest range.
- Flow definition: bidirectional exchange of packets with same 5-tuple within a time period; timeout 120 s; TCP flows closed on first FIN (flawed, see §2). [lirias PDF]

### Row counts (original vs corrected — report both)
- Original CIC-IDS2017 ML CSVs (commonly circulated variant): 2,830,743 flow records; 13 label rows when the 3 web attacks are merged: BENIGN 2,273,097 (80.30%); DoS Hulk 231,073 (8.16%); PortScan 158,930 (5.61%); DDoS 128,027 (4.52%); DoS GoldenEye 10,293 (0.36%); FTP-Patator 7,938 (0.28%); SSH-Patator 5,897 (0.21%); DoS slowloris 5,796 (0.20%); DoS slowhttptest 5,499 (0.19%); Web Attack (all 3 merged) 2,180 (0.08%); Bot 1,966 (0.07%); Infiltration 36; Heartbleed 11 — imbalance ratio (benign:Heartbleed) > 2×10^5. [emergentmind.com/topics/cic-ids2017-dataset]
- Engelen et al. count 15 classes for the same 2.8M+ traces (web attacks split into 3 labels). Disagreement is presentational (merged vs split web-attack labels), not factual. [lirias PDF]
- WTMC2021 regenerated dataset effective counts per label (after removing corrupted/NaN rows and relabelling payload-less flows "Attempted"): Benign 1,657,069; FTP-Patator 3,973 (+11 attempted); SSH-Patator 2,980 (+8); DoS GoldenEye 7,567 (+80); DoS Hulk 158,469 (+579); DoS SlowHttpTest 1,742 (+3,367); DoS Slowloris 4,001 (+1,706); Heartbleed 11 (0); Web Attack-Brute Force 151 (+1,214); Web Attack-XSS 27 (+652); Web Attack-SQL Injection 12 (0); Infiltration 32 (+16); Bot 738 (+1,470); Portscan 159,023; DDoS 95,123; total Attempted 9,103. [distrinet tools_datasets.html]

### Download URLs
- Official download (CIC): http://cicresearch.ca/CICDataset/CIC-IDS-2017/ — the "Download this dataset" target of the official page. [unb.ca/cic/datasets/ids-2017.html] Server itself NOT opened by me (lead-agent verification in 04-implementation.md says it is form-gated).
- Kaggle mirror (opened): https://www.kaggle.com/datasets/dhoogla/cicids2017 — ~270 MB (270,655,555 bytes), license CC BY-NC-SA 4.0, updated 2022-08-11, ~19.9k downloads; per-day parquet files (Benign-Monday, Bruteforce-Tuesday, DoS-Wednesday, WebAttacks-Thursday, Portscan/DDoS/Botnet-Friday); V2 parquet has 0 missing records, cleaned dtypes; the card notes a simple ensembled OneR model already reaches AUROC 0.932 (shortcut-learning warning relevant to §2). Also points to related mirrors: Distrinet-CIC-IDS2017 (the WTMC-corrected flows) and CSE-CIC-IDS2018. [kaggle.com/datasets/dhoogla/cicids2017]

## 2. Known flaws & label quality (CIC-IDS2017)
### Engelen, Rimmer & Joosen 2021 (WTMC2021, IEEE SPW 2021, pp. 7–12)
- Paper: "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study", 2021 IEEE Security and Privacy Workshops (SPW), pp. 7–12. Authors: Gints Engelen, Vera Rimmer, Wouter Joosen, imec-DistriNet, KU Leuven. DOI 10.1109/SPW53761.00009 recorded in round 1 (not re-verified this round); venue/pages/year confirmed by the opened paper PDF. [lirias PDF]
- Findings VERIFIED from paper PDF: "we uncover a series of problems with traffic generation, flow construction, feature extraction and labelling that severely affect the aforementioned properties"; "more than 20 percent of original traffic traces are reconstructed or relabelled"; "more than 25% of all flows in the dataset turn out to be meaningless artefacts carrying no real identifying characteristics. For several attack categories, their fraction reaches 50%"; "the issue is still present in the newest version of the dataset — CIC-CSE-DS2018". [lirias PDF]
- Specific flaws documented (round-1 notes from the same paper text):
  - TCP appendices: CICFlowMeter closes TCP flow at first FIN (violates TCP spec — connection ends only after FIN from both sides); subsequent ACK/FIN packets form spurious extra flows = 25.9% of entire dataset. [paper §III-A]
  - Labelling by time-window + IP only, not by content: flows with no forward payload (failed/empty connections) labelled as attacks; e.g. DoS Hulk web-server-down empty TCP connections labelled as HTTP DoS. Authors add "X - Attempted" labels for payload-less flows. [paper §III-B]
  - DoS Hulk misimplementation: deprecated Hulk tool sets Connection: Close instead of Keep-Alive → server FINs immediately → attack ineffective as implemented. [paper §III-C]
  - Feature extraction / shortcut learning: original CSVs still contain Flow ID, Source IP, Destination IP (identity columns) → ML models can learn shortcut (IP-based) instead of behaviour. [paper §III-D]
  - Time frames on dataset page not precise; authors retuned them to reproduce labelling. [paper §III-B]
- Corrected version: regenerated dataset + fixed CICFlowMeter at downloads.distrinet-research.be/WTMC2021 (page: intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html). UPDATE 18/11/2022 on that page points to "most recent version of CICIDS2017 (improved ground-truth labelling and additional features)" and a fixed CSECICIDS2018. Server itself not opened this round; URL recorded from the tools page and the paper footnote. [lirias PDF footnote 10; tools_datasets.html]
- Per-label flow counts of regenerated dataset: see §1. Heartbleed only 11 effective flows (0 attempted) — extreme class imbalance persists. Infiltration 32 effective (+16 attempted). [tools_datasets.html]

### Later audits (beyond WTMC2021)
- COULD NOT VERIFY directly: emergentmind's "Known Issues" section mentions labeling errors, packet misordering, flow-level duplication in original PCAPs and cites post-hoc corrections "cicidsfix, liu2022error", advising users to apply fixes before benchmarking — but I did not open those cited works myself. [emergentmind.com/topics/cic-ids2017-dataset — page opened; the cited fixes are named there, their papers were NOT opened by me]
- Preprocessing norms the literature applies to CIC-IDS2017 (as summarized on the opened emergentmind page): drop rows with missing/infinite values (the Flow Bytes/s & Flow Packets/s NaN/Inf problem), deduplicate, sanitize column names, downcast dtypes, z-score standardization, label encoding, oversampling of minority classes, optional PCA (often to 10 components). [emergentmind.com/topics/cic-ids2017-dataset]

## 3. UNSW-NB15
### Origin
- Raw packets created by IXIA PerfectStorm traffic generator in the Cyber Range Lab of UNSW Canberra (ACCS — Australian Centre for Cyber Security); authors Nour Moustafa & Jill Slay. [research.unsw.edu.au/projects/unsw-nb15-dataset]
- tcpdump captured 100 GB of raw traffic (PCAP). Nine attack types: Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode, Worms. [research.unsw.edu.au page]
- Argus + Bro-IDS tools + twelve algorithms generate 49 features with class label (UNSW-NB15_features.csv describes them). [research.unsw.edu.au page]
- Simulation dates VERIFIED: "The source files of the data set were divided based in the date of the simulation 22-1-2015 and 17-2-2015, respectively." [huggingface.co/datasets/Mouwiya/UNSW-NB15 — HF mirror of the official description text]
### Files & counts
- Total 2,540,044 records in four CSVs: UNSW-NB15_1.csv … UNSW-NB15_4.csv; ground truth UNSW-NB15_GT.csv; events UNSW-NB15_LIST_EVENTS.csv. [research.unsw.edu.au page]
- Partition: UNSW_NB15_training-set.csv = 175,341 records; UNSW_NB15_testing-set.csv = 82,332 records (attack + normal) → 257,673 combined. [research.unsw.edu.au page]
- Column counts VERIFIED via HF card of the official CSVs: official train/test CSVs contain 44 features (all features except `id`), plus binary `label` and multi-class `attack_cat`; the full-set `random` config carries 49 features including IP addresses and ports. Feature families: Flow (dur, proto, state, service, sbytes, dbytes…), Content (sttl, sload…), Time (Sjit, tcprtt…), Additional (ct_srv_src…), Generated (trans_depth, swin…). [huggingface.co/datasets/lacg030175/UNSW-NB15]
- 196-feature set: COULD NOT VERIFY from any opened page — the "42 features one-hot encoded to 196" figure appears only in search snippets (IEEE Access 10.1109/access.2020.2983568; Springer 10.1186/s13638-021-01893-8), whose pages I did not open. Treat as unverified.
### Per-class row counts (VERIFIED from opened arXiv paper, Table 1)
- Full 2,540,044-record set: Normal 2,218,761 (~87%); Fuzzers 24,246; Analysis 2,677; Backdoors 2,329; DoS 16,535; Exploits 44,525; Generic 215,481; Reconnaissance 13,987; Shellcode 1,511; Worms 174 (smallest, ~0.007%). [arxiv.org/pdf/2101.05067]
- Train/test split per class (train 175,341 / test 82,332): Normal 56,000 / 37,000; Analysis 2,000 / 677; Backdoor 1,746 / 583; DoS 12,264 / 4,089; Exploits 33,393 / 11,132; Fuzzers 18,184 / 6,062; Generic 40,000 / 18,871; Reconnaissance 10,491 / 3,496; Shellcode 1,133 / 378; Worms 130 / 44. Note the split is a selected subset (257,673 of 2.54M), so per-class train+test sums (e.g. DoS 16,353) can differ slightly from full-set counts (DoS 16,535) — both readings reported. [arxiv.org/pdf/2101.05067]
- HF card adds: standard (temporal) split typically yields 85–93% accuracy in papers, while random resplits of the full 2.28M deduplicated records yield 97–99.6% — a known evaluation pitfall. [huggingface.co/datasets/lacg030175/UNSW-NB15]
### Download URLs
- Official: UNSW page "can be downloaded from HERE" → https://unsw-my.sharepoint.com/:f:/g/personal/z5025758_ad_unsw_edu_au/EnuQZZn3XuNBjgfcUu4DIVMBLCHyoLHqOswirpOQifr1ag (page "Last Updated: 02 June 2021" still lists it; SharePoint itself NOT opened by me). [research.unsw.edu.au/projects/unsw-nb15-dataset]
- Kaggle mirror (opened): https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15 — reachable, lists UNSW-NB15_features.csv (feature name/type/description table) among files. [kaggle.com/datasets/mrwellsdavid/unsw-nb15]
- Licensing: "Free use of the UNSW-NB15 dataset for academic research purposes is hereby granted in perpetuity. Use for commercial purposes should be agreed by the authors." Cite the listed papers. [research.unsw.edu.au page]

## 4. Alternative datasets
- NSL-KDD (2009; Tavallaee, Bagheri, Lu, Ghorbani): official CIC page now states "We apologize, this dataset is no longer available." — CIC has stopped distributing it. Page still documents why it was made (remove KDD'99 redundancy/duplicates, difficulty-level-proportional sampling, manageable train/test size) and that it "still suffers from some of the problems discussed by McHugh and may not be a perfect representative of existing real networks". File list: KDDTrain+.TXT/.ARFF, KDDTrain+_20Percent, KDDTest+.TXT/.ARFF, KDDTest-21. → For a 2026 project, NSL-KDD is a legacy fallback at best; base data is 1998 DARPA traffic. [unb.ca/cic/datasets/nsl.html]
- CSE-CIC-IDS2018 (VERIFIED): "A collaborative project between the Communications Security Establishment (CSE) & the Canadian Institute for Cybersecurity (CIC)". Seven attack scenarios (Brute-force, Heartbleed, Botnet, DoS, DDoS, Web attacks, Infiltration); attacking infrastructure 50 machines; victim organization 5 departments, 420 machines, 30 servers; 80 features via CICFlowMeter-V3. Download from the AWS Open Data bucket: `aws s3 sync --no-sign-request --region <your-region> "s3://cse-cic-ids2018/" dest-dir` (no signup needed for --no-sign-request). License: redistribution allowed with citation + link. WTMC2021 found the same TCP-appendix artefacts persist here. [unb.ca/cic/datasets/ids-2018.html; lirias PDF]
- TON_IoT (VERIFIED): UNSW Canberra's newer heterogeneous IoT/IIoT datasets (telemetry of IoT/IIoT sensors, Windows 7/10 + Ubuntu 14/18 OS logs, network pcaps + Zeek logs), from the Cyber Range and IoT Labs; attacks incl. DoS, DDoS, ransomware, scanning, MITM, XSS, password cracking, data injection; use requires citing 8 listed papers (Moustafa et al.); academic use free in perpetuity. Relevant only if the project pivots to IoT threat detection. [research.unsw.edu.au/projects/toniot-datasets]
- 2022–2026 successor datasets (e.g., CICIoT2022/2023, BCCC variants): named on the Kaggle CIC-IDS2017 page ("CIC-IoT-Dataset2022", "BCCC-CIC-IDS-2017" mirrors exist) — their own official pages were NOT opened by me; COULD NOT VERIFY details. [kaggle.com/datasets/dhoogla/cicids2017 names them]

## 5. Practical choice for a one-semester laptop project
- Both named datasets are workable on a laptop via their CSV/tabular mirrors, WITHOUT the multi-GB PCAPs: Kaggle CIC-IDS2017 cleaned parquet ≈ 270 MB [kaggle.com/datasets/dhoogla/cicids2017]; UNSW-NB15 train+test CSVs ≈ 44 features × 257,673 rows (HF mirror totals ~262 MB for the full-set variant) [huggingface.co/datasets/Mouwiya/UNSW-NB15; lacg030175 card].
- CIC-IDS2017 pros: realistic benign background, per-day structure, huge literature, ~80 flow features, official page documents everything. Cons (documented in opened sources): >25% meaningless TCP-appendix flows, time-window+IP-only labelling, misimplemented DoS Hulk, identity-column shortcut risk (OneR already hits AUROC 0.932 on the Kaggle version — beware trivial baselines), extreme imbalance (Heartbleed 11 vs BENIGN 2.27M). [lirias PDF; kaggle card; emergentmind]
- UNSW-NB15 pros: official ready-made train/test split (175,341/82,332), 44-feature CSVs are small and clean, 9 attack families + normal, per-class counts known, no publishedWTMC-style audit of its labels found. Cons: synthetic IXIA traffic, 2015-era, extreme imbalance in full set (Worms 174 of 2.54M; in the split, Worms 130 train/44 test), Normal/Exploits class overlap documented in the visualization paper. [arxiv 2101.05067; research.unsw.edu.au page]
- Recommendation for the student: use UNSW-NB15 official train/test CSVs as the primary dataset (simplest clean tabular path, defensible split), and CIC-IDS2017 as the second dataset for comparison — but state the Engelen et al. caveats in the report and, if comparing, either use the WTMC-corrected flows (downloads.distrinet-research.be/WTMC2021) or explicitly note the flaws. Preprocessing either way: drop NaN/Inf rows (CIC's Flow Bytes/s & Flow Packets/s columns are notorious), drop identity columns (Flow ID, IPs, ports per Engelen's shortcut-learning finding), encode categoricals (UNSW proto/service/state), z-score scale numerics, keep the original temporal split (never random resplit), report per-class precision/recall/F1 + confusion matrix rather than accuracy, and handle imbalance via class weights or SMOTE-on-train-only (test sets never resampled). [emergentmind preprocessing norms; lirias PDF; arxiv 2101.05067; lacg030175 card on split pitfalls]
- Budget: disk < 1 GB for both CSV sets; RAM: pandas loads 2.8M×~80 CIC flows in a few GB — downcasting dtypes or chunked loading handles it (per emergentmind norms). No GPU required for tree ensembles; a small neural net trains in minutes on the UNSW split.

## 6. Citations (BibTeX-grade, verified)
- CIC-IDS2017: Iman Sharafaldin, Arash Habibi Lashkari, Ali A. Ghorbani. "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization." In Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP 2018), pages 108–116, ISBN 978-989-758-282-0, DOI: 10.5220/0006639801080116. VERIFIED from the paper PDF header. [scitepress.org/papers/2018/66398/66398.pdf]
- UNSW-NB15: N. Moustafa and J. Slay, "UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)," 2015 Military Communications and Information Systems Conference (MilCIS), Canberra, ACT, Australia, 2015, pp. 1–6, doi: 10.1109/MilCIS.2015.7348942. VERIFIED from the HF dataset card citation block (matches IEEE record). [huggingface.co/datasets/Mouwiya/UNSW-NB15]
- UNSW-NB15 companion statistical paper: Moustafa & Slay, "The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 dataset and the comparison with the KDD99 dataset." Information Security Journal: A Global Perspective (2016): 1–14 — listed on the official UNSW page. [research.unsw.edu.au page]
- WTMC2021/Engelen: Gints Engelen, Vera Rimmer, Wouter Joosen. "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study." 2021 IEEE Security and Privacy Workshops (SPW), pp. 7–12, 2021. (BibTeX verbatim from tools page; DOI 10.1109/SPW53761.00009 recorded round 1, not re-verified.) [tools_datasets.html; lirias PDF]
- Zoghi & Serpen, "UNSW-NB15 Computer Security Dataset: Analysis through Visualization" (arXiv 2101.05067) — source of the per-class count tables; notes record_start_time/record_last_time are redundant given `dur`, and documents Normal/Exploits overlap. [arxiv.org/pdf/2101.05067]

## 7. Disagreements log (both readings always)
1. CIC-IDS2017 class count: 13 classes (web attacks merged; emergentmind table) vs 15 classes (web attacks split; Engelen paper + original CSV labels). Same underlying data.
2. CIC-IDS2017 feature count: "more than 80" (official page & ICISSP paper), "80 statistical features" (Engelen paper text), "83 excluding label" (round-1 note on CICFlowMeter output), "78-dimensional vector" (one pipeline, via emergentmind). Treat as ~80±5 columns depending on CSV variant.
3. CIC-IDS2017 testbed scale: small lab (official 2017 page) vs "50 attackers/420 victims" (emergentmind — actually the 2018 infra per official 2018 page). Trust official pages.
4. UNSW-NB15 DoS total: 16,535 (full set) vs 16,353 (train+test sum) — the official split is a subset, not a partition of all records.
5. CIC-IDS2017 row total: 2,830,743 (emergentmind, matches the common MachineLearningCVE variant) vs "over 2.8 million" (Engelen) — consistent; exact figure depends on CSV variant.

<!-- APPEND -->
