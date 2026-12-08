# TEAM PLAN — Supervisor Checkpoint (3 people, ~18 days)

> Written 2026-11-24. This replaces the solo schedule in `PROJECT_STATE.md` for the next ~3 weeks.
> **Project:** Machine Learning-Based Intrusion Detection for Cybersecurity
> **Supervisor:** د. يونس انس يونس
> **Next checkpoint:** meeting with the supervisor, **~Dec 12, 2026** (confirm exact date). Final defense date unknown (placeholder ~end of year).

---

## 0. TL;DR — what we walk into the meeting with

By ~Dec 12 the three of us show the supervisor **four things**:

1. **The decisions** we made and *why*: dataset, models, metrics, how we split the data. (§2)
2. **Real data on screen:** UNSW-NB15 loaded, a class-distribution chart, and a short "what the data looks like" summary. (EDA)
3. **A first result:** one baseline model plus a Random Forest on the official train/test split, with a per-class F1 table and a confusion matrix. They don't need to be good numbers, just real ones.
4. **The plan to the end:** a timeline, the risks, and a short list of questions for him. (§7, §8)

That's enough. We are **not** expected to finish the project. We need to show we understand it, made defensible choices, and have started.

---

## 1. The project in one paragraph (everyone should be able to say this)

Every network "conversation" between two machines (a *flow*) can be summarized as ~40–80 numbers: bytes, packets, duration, direction. Public research datasets contain hundreds of thousands of these flows, each **labeled** by researchers as *Normal* or as a specific attack type (DoS, Exploits, Reconnaissance, …). We train machine-learning models to read those numbers and predict the label. Hand-written rules miss new variants of attacks; a learned model can generalize from examples. The project measures how well it does that, **honestly**. That means per-class scores instead of a single inflated accuracy number, and it means admitting where these benchmark datasets are flawed.

---

## 2. The decisions (this is the heart of the meeting)

The supervisor's question will be *"why did you do it this way?"* Each row below is one slide's worth of justification. Sources are in `research/EXPERT-BRIEF.md`; the `§` numbers point there.

| # | Decision | Our choice | Why (one sentence to say out loud) | What we rejected and why |
|---|---|---|---|---|
| D1 | Primary dataset | **UNSW-NB15**, official train/test split (175,341 / 82,332 rows, 10 classes) | Small enough for a laptop or Colab, clean CSVs, and an **official split** so our numbers are comparable and leak-free. | **NSL-KDD / KDD99:** data from 1999, now withdrawn by its own host. **CIC-IDS2017 as primary:** 2.8M rows and documented label errors (§5). |
| D2 | Secondary dataset | **Corrected CIC-IDS2017** as a comparison. ✅ Done (notebook 09): macro-F1 0.996 with the same recipe; zero-day test 0–35% | The most-cited modern IDS dataset. Comparing against it shows the result isn't a one-dataset fluke. | Making it primary: ~25% artefact flows and a mislabeled port scan (Engelen 2021, Lanvin 2022). |
| D3 | Task type | **Supervised multi-class** (Normal + 9 attack families), plus binary (Normal vs Attack) as the easy version | Matches the project description: "distinguish normal traffic from different categories of attacks." | **Anomaly detection** (train on normal only): mention it as *future work* for zero-day attacks. |
| D4 | Models | **Baselines:** Logistic Regression, Decision Tree. **Main:** Random Forest, XGBoost | Tree ensembles are state-of-the-art on tabular data and are explainable. | **Deep learning (CNN/LSTM):** on tabular flow data it gives ≤1.4 F1 points of gain, costs more compute, and is harder to explain (EXPERT-BRIEF §11). |
| D5 | Metrics | **Macro-F1 (headline)**, per-class precision/recall/F1, confusion matrix, weighted-F1 (to compare with papers) | Most traffic is Normal, so a model that always says "Normal" gets high accuracy while catching nothing. | **Accuracy alone:** published models scored 99.8% accuracy while detecting **zero** Heartbleed attacks. |
| D6 | Data split | Keep the **official UNSW-NB15 split**. Fit scalers and encoders on train only and touch the test set once. | Random re-splits inflate scores (85–93% becomes 97–99%). Leakage is the #1 grade-killer. | Random 80/20 split of the full dataset. SMOTE before the split. |
| D7 | Class imbalance | `class_weight='balanced'` by default. SMOTE only as a later experiment, train-only | A 42-combination study found resampling usually *hurts*, so weights are the safer default. | SMOTE applied to the whole dataset (leakage). |
| D8 | Feature selection (tested, notebook 06) | **Top 30 features** by RF importance (selected inside each CV fold); rule: smallest set within 0.01 of best CV | Same CV score as all 42 (0.628) with 12 fewer features. Final test macro-F1 0.535. TTL used but not needed (−0.01 without). | Dropping >0.95-correlated columns (worst, 0.611); top20/top10 (lose 0.011/0.029); choosing by test score. |
| D10 | Rare-class handling, tested (notebook 05) | **XGBoost + square-root class weights**, chosen by duplicate-aware 3-fold CV on train | Best of 8 setups on CV (0.643). Test macro-F1 0.525 vs 0.512 baseline. Fixes the Backdoor over-guessing: DoS F1 0.25 → 0.35. | `balanced` (overshoots), none (ignores rare classes), SMOTE (worse in both models). |
| D11 | XGBoost hyper-parameters (notebook 07) | Random-search winner of 16 settings (600 trees, depth 6, lr 0.03, min_child_weight 3) | CV 0.628 → 0.640; test 0.535 → 0.531: no reliable gain, reported honestly. Final test macro-F1 **0.531**. | Choosing the default back because of its test score. |
| D9 | Tools | Python, pandas, scikit-learn, XGBoost, matplotlib. **Google Colab** + a shared **GitHub** repo | Free, standard, and everyone gets the same environment. | Local-only setups (three different laptops means three different bugs). |

> **Ask the supervisor to confirm D1 and D5.** These are the two choices that shape everything else (see §8).

---

## 3. Who does what (mixed skills, three people)

Roles are about **ownership**: one person is responsible for each piece. Everyone still has to be able to explain all of §1 and §2 in the meeting.

| Role | Best for | Owns | Meeting deliverable |
|---|---|---|---|
| **A: Pipeline lead** | The teammate who codes comfortably | Repo and Colab setup, data loading, preprocessing, baseline and RF training, results table | "Here's our pipeline and our first results" (2–3 slides) |
| **B: Data and EDA** | Beginner #1 (learns the most by doing) | Exploring the data: class counts, charts, feature descriptions, data-quality checks (missing values, duplicates) | "Here's what the data looks like" (2 slides + charts) |
| **C: Research and story** | Beginner #2 | Literature summary, the decisions table (§2), the methodology diagram, timeline, slides, assembling the meeting deck | "Why this matters, what others found, our plan" (3–4 slides) |

**Pairing rule:** A spends ~1 hour with B and with C in week 1 walking through the notebook. Beginners don't need to write the pipeline, but they **must be able to run it** and explain each cell. The supervisor may ask anyone anything.

---

## 4. Timeline: Nov 24 → ~Dec 12

### Week 1 (Nov 24 – Nov 30): Setup, learn, look at the data
| Who | Tasks | Done when |
|---|---|---|
| **All** | Read `START-HERE.md` (20 min). Watch the 3 StatQuest videos: Decision Trees, Random Forests, XGBoost (~50 min). | Each person can explain the 6 concepts in START-HERE §2 to the others. |
| **All** | 1-hour kickoff call: agree on roles, create a WhatsApp/Discord group, and fix one weekly sync time (e.g. Sun + Thu, 30 min). | Roles agreed. |
| **A** | Create a GitHub repo (structure in §6) and add B and C. Make a Colab notebook `01_load_data.ipynb` that downloads the UNSW-NB15 train/test CSVs and prints shapes. | B and C can open it and run it end-to-end. |
| **B** | In Colab: class counts for train and test, a bar chart (**log scale**), the % Normal vs Attack, a table of the 44 features with plain-English meanings (from `NUSW-NB15_features.csv`), and a missing/duplicate check. **Expect a surprise:** 67,601 of the 175,341 training rows (39%) are exact duplicates once `id` is dropped. That's a real finding worth a slide: what it means and whether we should remove them. | `02_eda.ipynb` + 3–4 saved PNG charts in `figures/`. |
| **C** | Read the abstracts of Moustafa & Slay 2015 (UNSW-NB15) and Sharafaldin 2018 (CIC-IDS2017), plus EXPERT-BRIEF §5–§7. Start `docs/literature.md`: 6–8 papers, each with dataset, model, result, and our one-line takeaway. | 6+ papers summarized. |

### Week 2 (Dec 1 – Dec 7): First results
| Who | Tasks | Done when |
|---|---|---|
| **A** | `03_baseline.ipynb`: encode `proto`/`service`/`state`, scale numerics (fit on train only), drop `id`. Train **Logistic Regression + Decision Tree + Random Forest** (class_weight balanced). Output a per-class F1 table, macro-F1, weighted-F1, accuracy, and a confusion matrix, for both **binary and multi-class**. | One results table + one confusion-matrix PNG. |
| **B** | Run A's notebook yourself (yes, really). Then add: a correlation heatmap of the top features and RF feature importance (top 15 bar chart). Write 5 bullet "observations about the data" (e.g. *"Worms has only 130 training rows, so expect poor recall"*). | 2 more charts + observations list. |
| **C** | Draw the **methodology diagram** (data → clean → split → train → evaluate → explain) in draw.io or Excalidraw. Build the **timeline/Gantt to the final defense** (§7). Turn §2 into slides. Draft the meeting deck skeleton (§5). | Deck skeleton with all slides titled. |

### Final days (Dec 8 – ~Dec 12): Assemble and rehearse
| Who | Tasks |
|---|---|
| **All** | Drop real charts and numbers into the deck. **One full rehearsal** (15 min talk + 10 min fake questions, with C playing the supervisor). Fix whatever didn't make sense. |
| **A** | Freeze results (commit the notebook with outputs). Keep a Colab tab ready to show live if he asks. |
| **B + C** | Prepare answers to the likely questions in §5.2. |

**Time budget:** ~6–8 hours per person per week. That's realistic next to classes.

---

## 5. The meeting

### 5.1 Slide outline (~10 slides, ~15 minutes)
1. **Title**: project name, three names, supervisor, date. *(C)*
2. **Problem**: rule-based IDS can't keep up, so we use ML to learn attack patterns. *(C)*
3. **Objectives**: (1) build a preprocessing pipeline, (2) compare classical ML models, (3) evaluate honestly on imbalanced data, (4) explain which features matter. *(C)*
4. **Dataset choice**: UNSW-NB15 vs CIC-IDS2017 vs NSL-KDD comparison table, and why we picked UNSW (D1, D2). *(C)*
5. **The data**: class-distribution chart (log scale) and "this is what one row looks like." *(B)*
6. **Data observations**: imbalance, rare classes, feature types. *(B)*
7. **Methodology diagram** + the decisions D3–D8 in one table. *(A + C)*
8. **First results**: baseline vs RF table (macro-F1 bold) + confusion matrix + 2 sentences on what it means. *(A)*
9. **Plan to the final**: Gantt chart, plus what comes next (XGBoost, feature selection, CIC-IDS2017 comparison, SHAP explainability, report). *(C)*
10. **Questions for you**: the §8 list. *(anyone)*

### 5.2 Questions he will probably ask, and our answers
- **"Why not accuracy?"** Classes are very uneven: Generic has 40,000 training rows while Worms has 130. A model can score high accuracy while missing the rare attacks entirely. Macro-F1 treats every class equally.
- **"Why not deep learning?"** On tabular data, tree ensembles match or beat deep learning (Grinsztajn et al., NeurIPS 2022), train in minutes, and are explainable. We can add a small neural net as a comparison if he wants.
- **"Why UNSW-NB15 and not CIC-IDS2017?"** It has an official split, is smaller and cleaner, and CIC-IDS2017 has published labeling errors (Engelen 2021, Lanvin 2022). We still plan to use CIC-IDS2017 as the comparison.
- **"Would this detect real attacks?"** Not guaranteed. It's lab traffic with known attack tools. Detecting brand-new attacks is anomaly detection, which is our future-work extension. Saying this ourselves shows maturity.
- **"What's new / your contribution?"** An honest, reproducible comparison: per-class metrics, leak-free split, feature-importance explanation, and an explicit discussion of dataset flaws. Most student projects just report 99% accuracy.

---

## 6. How we work together

```
ml-ids/                       ← one GitHub repo, all three are collaborators
├── notebooks/
│   ├── 01_load_data.ipynb    (A)
│   ├── 02_eda.ipynb          (B)
│   └── 03_baseline.ipynb     (A)
├── figures/                  ← every chart saved as PNG here (used in slides + report)
├── results/                  ← metrics tables as CSV
├── docs/
│   ├── literature.md         (C)
│   ├── decisions.md          (C, copy of §2, kept up to date)
│   └── meeting-notes.md      (everyone, write down what the supervisor says)
└── README.md                 ← how to run it
```

- **Don't commit the dataset** (it's large). The first notebook cell downloads it.
- **One notebook = one owner.** Edit someone else's notebook only after telling them. Notebooks conflict badly in Git.
- Use `random_state=42` everywhere so all three of us get the same numbers.
- After each sync, add 3 lines to `docs/meeting-notes.md`: what's done, what's next, what's blocked.

**Starter code (A's first cell, adjust the paths after checking the download source):**
```python
import pandas as pd
from sklearn.preprocessing import OrdinalEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, f1_score, ConfusionMatrixDisplay

BASE = "https://raw.githubusercontent.com/Nir-J/ML-Projects/master/UNSW-Network_Packet_Classification"
train = pd.read_csv(f"{BASE}/UNSW_NB15_training-set.csv", encoding="utf-8-sig")   # utf-8-sig strips a hidden BOM
test  = pd.read_csv(f"{BASE}/UNSW_NB15_testing-set.csv",  encoding="utf-8-sig")
print(train.shape, test.shape)                    # MUST be (175341, 45) and (82332, 45); if reversed, files are swapped
print(train["attack_cat"].value_counts())

target = "attack_cat"                              # multi-class; use "label" for binary
drop   = ["id", "label", "attack_cat"]
cat    = ["proto", "service", "state"]

X_tr, X_te = train.drop(columns=drop), test.drop(columns=drop)
y_tr, y_te = train[target], test[target]

enc = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
X_tr[cat] = enc.fit_transform(X_tr[cat])          # fit on TRAIN only
X_te[cat] = enc.transform(X_te[cat])

rf = RandomForestClassifier(n_estimators=200, class_weight="balanced",
                            n_jobs=-1, random_state=42).fit(X_tr, y_tr)
pred = rf.predict(X_te)
print(classification_report(y_te, pred, digits=3))
print("macro-F1:", f1_score(y_te, pred, average="macro"))
ConfusionMatrixDisplay.from_predictions(y_te, pred, normalize="true", xticks_rotation=90)
```
(Trees don't need scaling. Add `StandardScaler`, fit on train only, for Logistic Regression.)

**What to expect.** We ran exactly this code on the real data on 2026-11-24. It takes under 10 seconds on a laptop:

| Task | Model | Accuracy | Macro-F1 | Weighted-F1 |
|---|---|---|---|---|
| Binary (Normal vs Attack) | Decision Tree | 0.860 | 0.854 | 0.857 |
| Binary | Random Forest | **0.892** | **0.889** | 0.891 |
| Multi-class (10 classes) | Decision Tree | 0.728 | 0.496 | 0.765 |
| Multi-class | Random Forest | 0.696 | **0.512** | 0.745 |

RF per-class F1 (multi-class): Generic 0.98, Reconnaissance 0.86, Normal 0.77, Exploits 0.70, Worms 0.69, Shellcode 0.39, Fuzzers 0.37, DoS 0.25, Backdoor 0.09, **Analysis 0.01**.

**This is your best slide**, not a failure. The headline numbers look decent, but the model almost never recognizes Analysis, Backdoor or DoS. That's exactly why we report macro-F1. A 2026 MSc dissertation using the same official split reports RF macro-F1 0.448, so our 0.51 is in the normal range. Improving these rare classes (feature selection, XGBoost, merging confusable classes, tuning) is the story of the rest of the project.

---

## 7. After the meeting: rough road to the final

| Period | Work |
|---|---|
| Dec 12 – Dec 20 | Apply supervisor feedback. XGBoost. Feature selection (top 20–30). Binary + multi-class final tables. |
| Late Dec | CIC-IDS2017 comparison (stretch). Explainability (SHAP or RF importance). Error analysis on rare classes. |
| Next phase | Report chapters (Intro, Literature, Methodology, Results, Discussion, Conclusion), final slides, demo (`predict.py` labels a few test flows live). |

Re-plan once the final defense date is announced. Cut in this order if time gets short: CIC-IDS2017 comparison, then the SMOTE experiment, then SHAP depth. **Never cut:** the per-class F1 table and the "accuracy lies" discussion.

---

## 8. Questions to ask the supervisor (write his answers down)

1. Is UNSW-NB15 OK as the main dataset, or does he prefer CIC-IDS2017?
2. Is classical ML (RF/XGBoost) enough, or does he expect a deep-learning model too?
3. What's the **final defense date** and the **report format**: template, length, English, required chapters?
4. Does he expect a demo or a small interface (e.g. upload a CSV and get predictions), or are notebooks enough?
5. How often should we meet him, and what should the next checkpoint contain?

---

## 9. Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Beginners fall behind on the code | Medium | Pairing sessions. Colab means zero setup. Beginners own EDA and story, which don't need ML depth. |
| Everything left to the last 3 days | High (it's always high) | Two fixed syncs per week. Each week has one "done when" per person. |
| Supervisor wants CIC-IDS2017 or deep learning | Medium | Our pipeline is dataset-agnostic, and we have the arguments ready (§5.2). Adapt after the meeting. |
| Download link dead | Low | Several mirrors exist (GitHub, Kaggle, Hugging Face; see §11). |
| Colab RAM limits | Low for UNSW, medium for CIC-IDS2017 | UNSW is small. For CIC, use the parquet mirror and `float32` dtypes. |

---

## 10. Where to look in this folder

- `START-HERE.md`: the mental model (6 concepts) plus a learning path. **Everyone reads this first.**
- `research/EXPERT-BRIEF.md` (+ PDF): all the evidence and citations behind §2. C's main source.
- `research/04-implementation.md`: the 12-step pipeline in detail. A's main source.
- `research/01-datasets.md`: dataset details. B's main source.
- `PROJECT_STATE.md`: the older solo schedule (superseded by this plan until the meeting).

---

## 11. Data download links (re-checked 2026-11-24)

**UNSW-NB15 (primary): use these two files.**
- Train: https://raw.githubusercontent.com/Nir-J/ML-Projects/master/UNSW-Network_Packet_Classification/UNSW_NB15_training-set.csv (32 MB, 175,341 rows)
- Test: https://raw.githubusercontent.com/Nir-J/ML-Projects/master/UNSW-Network_Packet_Classification/UNSW_NB15_testing-set.csv (15 MB, 82,332 rows)
- ⚠️ **Don't use the split files from `jamshaid120/UNSW_NB15-Complete-dataset`** (the mirror our October research recommended). We downloaded both and counted the rows: its "training-set" file has 82,332 rows and its "testing-set" file has 175,341, so they're **swapped**. The full 4-part dataset in that repo is fine. Whatever source you use, check the row counts.
- Official page (citation rules, SharePoint download): https://research.unsw.edu.au/projects/unsw-nb15-dataset
- Kaggle alternative: https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15

**CIC-IDS2017 (comparison, after the meeting)**
- Easiest: Kaggle cleaned parquet, https://www.kaggle.com/datasets/dhoogla/cicids2017 (live; fits Colab with float32)
- **Corrected version** (fixed labels, ~328 MB): https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CICIDS2017_improved.zip. Using it is a strong point in the defense.
- Official page: https://www.unb.ca/cic/datasets/ids-2017.html (the flow CSVs sit behind a registration form)

**Reference projects using the official UNSW split**
- MSc dissertation, Bath 2026 (RF macro-F1 0.448): https://github.com/NamanSaini04/Network-Intrusion-detection-msc-dissertation
- Notebook loading the official CSVs with RF/XGB/LightGBM: https://github.com/alik604/cyber-security/blob/master/Intrusion-Detection/UNSW_NB15.ipynb

**Colab:** UNSW-NB15 fits comfortably in the free tier, and RF trains in seconds. CIC-IDS2017 (2.8M rows) is tight but feasible with parquet + `float32`. Save intermediate files to Google Drive, because free sessions disconnect.

*Research for this update: two Devin SWE-2 Flash Medium agents (dataset links + supervisor-meeting expectations); the swapped files and the baseline numbers were verified by downloading the data and running the code.*
