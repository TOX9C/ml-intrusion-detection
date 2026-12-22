# ml-ids — Machine Learning-Based Intrusion Detection (UNSW-NB15)

Graduation project code. Teaches a model to tell normal network traffic from 9 attack families.

## Where we are (2026-12-03)

| Step | Notebook | Status |
|---|---|---|
| 1. Download + verify data | `notebooks/01_download_and_first_look.ipynb` | ✅ done |
| 2. Explore the data (EDA) | `notebooks/02_eda.ipynb` | ✅ done, 4 charts in `figures/` |
| 3. Clean + save | `notebooks/03_cleaning.ipynb` | ✅ done, clean files in `data/processed/` |
| 4. Baseline models | `notebooks/04_baselines.ipynb` | ✅ done, results in `results/`, 3 charts |
| 5. Rare classes + XGBoost (decision D10) | `notebooks/05_imbalance_and_xgboost.ipynb` | ✅ done, winner: XGBoost + sqrt weights |
| 6. Ceiling + feature selection (decision D8) | `notebooks/06_ceiling_and_features.ipynb` | ✅ done, ceiling 0.765, top-30 features |
| 7. Tune XGBoost settings (D11) | `notebooks/07_tuning.ipynb` | ✅ done, no reliable gain (reported) |
| 8. Final evaluation + SHAP explanations | `notebooks/08_final_evaluation.ipynb` | ✅ done, 99.2% of attacks raise an alarm |
| 9. Second dataset: CIC-IDS2017 (D2) + zero-day test | `notebooks/09_cicids2017.ipynb` | ✅ done, 0.996, blind to unseen families |
| Report draft + slides | `../report/REPORT.md` (`.docx`), slide deck link in `PROJECT_STATE.md` | ✅ draft, needs your own words |

### Current best (official test set)
| Task | Accuracy | Macro-F1 |
|---|---|---|
| Binary (normal vs attack), Random Forest | 0.892 | 0.889 |
| Multi-class (10 classes), Random Forest / balanced (notebook 04) | 0.695 | 0.512 |
| Multi-class (10 classes), XGBoost / sqrt weights (notebook 05) | 0.728 | 0.525 |
| Multi-class (10 classes), top-30 features → XGBoost / sqrt (notebook 06) | 0.729 | 0.535 |
| Multi-class, **final model: + tuned settings** (notebooks 07–08) | 0.716 | **0.531** |
| CIC-IDS2017, same recipe (notebook 09) | 0.9999 | 0.996 |
| *Ceiling: best any model could do on these features* | *0.936* | *0.765* |

Notebook 05 chose the winner from 8 setups by cross-validation on the training data, never by test score.

Good on Generic / Reconnaissance / Normal / Exploits; weak on Shellcode / Fuzzers / DoS / Backdoor / Analysis.
Removing duplicates: no change (0.511). Removing the TTL features: barely any change (0.499).

**Read the notebooks in order.** Each one explains what it does and why, in plain English, between
the code cells. You don't need to understand every line of code, but you do need to understand every text cell.

## The 5 things we learned about the data (for the supervisor)

1. Format is clean: no missing values, no infinities, labels consistent.
2. **Extremely uneven classes** (Normal 56,000 rows vs Worms 130), so we report macro-F1, not accuracy.
3. **39% of training rows are exact duplicates** (Generic is 90% copies), so we keep two training sets.
4. **17% of training rows are "impossible"**: identical features, different labels. Some errors can't be avoided.
5. **`sttl` looked like a shortcut** (TTL 254/62 almost always means attack in this lab). We tested it in
   notebook 04: removing the TTL features barely changes the results, so the model isn't relying on it.

## Folder map

```
ml-ids/
├── notebooks/       01, 02, 03 ... — open the .ipynb files. (.py = same content, for clean Git diffs)
├── src/
│   ├── data.py      download + load + VERIFY the official split (refuses swapped/wrong files)
│   ├── clean.py     the cleaning rules (each one explained in notebook 03)
│   ├── models.py    the 3 models, each = preprocessing + classifier in one Pipeline
│   ├── evaluate.py  the fixed scores + duplicate-aware cross-validation
│   ├── d10.py       the rare-class experiment (8 setups), cached in results/d10_*
│   ├── features.py  feature selection steps (near-copy removal, top-k, TTL removal)
│   ├── d8.py        the feature-selection experiment, cached in results/d8_*
│   ├── tuning.py    random search over XGBoost settings, cached in results/tuning_xgboost.csv
│   ├── pooled.py    our final model under another paper's easier split, for a direct comparison
│   ├── cicids.py    load + clean + split corrected CIC-IDS2017
│   ├── d2.py        the same recipe on CIC-IDS2017;  d2_checks.py: port + zero-day checks
│   └── plots.py     shared chart style
├── tests/           automatic checks for cleaning, models and scoring  → run: pytest
├── figures/         every chart as PNG — ready for slides
├── results/         cleaning report + every model score (baselines*.csv, ttl_shortcut_test.csv)
└── data/            NOT in Git (too big) — recreated by notebook 01
    ├── raw/unsw/          original CSVs
    ├── raw/cicids2017/    corrected CIC-IDS2017 zip (comparison dataset, for later)
    └── processed/         train_clean, train_clean_dedup, test_clean (.parquet)
```

## How to run it

### Option A — Google Colab (easiest, nothing to install)
1. Upload this `ml-ids` folder to your Google Drive (or push it to GitHub).
2. Open a notebook in Colab and run this first cell:
   ```python
   from google.colab import drive; drive.mount('/content/drive')
   %cd /content/drive/MyDrive/ml-ids
   !pip -q install pyarrow
   ```
3. Run all cells. Notebook 01 downloads the data (~50 MB) by itself.

### Option B — your own laptop
```bash
cd ml-ids
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt jupyter
python -m src.data          # download + verify the data
pytest                      # all checks should pass
jupyter notebook            # open notebooks/ and run 01 → 02 → … → 09 in order
```

## Rules we follow (so our results are honest)
- **The test set is a sealed exam.** Anything learned from data is learned from train only.
- **Never report accuracy alone.** Macro-F1 + per-class F1 + confusion matrix.
- `random_state=42` everywhere, so all three of us get identical numbers.
- One notebook = one owner. Tell the owner before editing their notebook.
