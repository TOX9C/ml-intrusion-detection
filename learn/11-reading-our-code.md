# Lesson 11 — Reading our code

**Goal:** be able to open any file in `ml-ids/` and say what it does and why it's built that way. You don't
need to write Python. You need to *read* it well enough to answer "show me where you do X".

---

## 11.1 The map

```
ml-ids/
├── src/            the real code: small files, each with one job
├── notebooks/      the story: run src/ code, show results, explain them in plain English
├── tests/          automatic checks that the code does what we say it does
├── results/        every score as a CSV/JSON file (never typed by hand)
├── figures/        every chart as PNG (for slides and the report)
└── data/           downloaded and cleaned data (not in Git, too big; re-created by notebook 01)
```

**The rule:** notebooks *call* `src/`, never the other way around. If you want to know *how* something
works, read `src/`. If you want to know *why* we did it and what came out, read the notebook.

## 11.2 Every file in `src/`, in the order the data flows through them

| File | Its one job | Key names to look for | Lesson |
|---|---|---|---|
| `data.py` | Download UNSW-NB15 and **refuse wrong files** by checking the row count of every class | `download`, `load_split`, `EXPECTED_COUNTS` | 3 |
| `clean.py` | The cleaning rules: drop `id`, fix `service "-"`, rare categories → `other` | `clean_frame`, `CategoryVocabulary` | 4 |
| `models.py` | Build every model as a **Pipeline** (preparation + model glued together) | `build_model`, `WEIGHTINGS`, `XGBWithLabels` | 5, 9 |
| `evaluate.py` | The fixed scores, fair cross-validation, and the ceiling | `evaluate`, `cv_macro_f1`, `best_possible_predictions` | 6, 9, 10 |
| `features.py` | Feature selection steps that live *inside* the pipeline | `build_selected_model`, `DropCorrelated` | 10 |
| `d10.py` | Run the rare-class experiment (8 setups) and cache the results | `run` | 9 |
| `d8.py` | Run the feature-selection experiment (10 setups) and cache the results | `run` | 10 |
| `tuning.py` | Search XGBoost's settings with cross-validation | `candidates`, `best_params` | 12 |
| `cicids.py` | Load and clean CIC-IDS2017, our second dataset | `family_of`, `clean`, `split` | 14 |
| `plots.py` | One chart style for every figure | `use_style`, `save` | — |

## 11.3 Five ideas that appear everywhere in the code

**1. Pipelines.** Look at the end of `models.py`:

```python
return Pipeline([("prep", prep), ("clf", clf)])
```

`prep` (encoding/scaling) and `clf` (the model) are glued together. Calling `.fit(train)` learns *both* from
training data only, and `.predict(test)` only *applies* them. That's how the "learn from train only" rule
(D6) is enforced by the code instead of by memory.

**2. Fail loudly.** `data.py` checks the exact row count per class and **stops with an error** if a file is
wrong (remember the swapped mirror). `cicids.py` stops if it meets a label it doesn't know. A wrong
result that looks right is the worst outcome, and an error message is much better.

**3. Caching.** `d10.py`, `d8.py` and `tuning.py` save their results in `results/`. The first run takes
10–30 minutes. After that, opening the notebook just reads the saved file. To recompute, run
`python -m src.d10` (or `d8`, `tuning`).

**4. Constants with names.** `SEED = 42` (so all three of us get identical numbers), `SMOTE_TARGET = 10_000`,
`CORRELATION_LIMIT = 0.95`. No magic numbers hidden in the middle of code: each one has a name and a
comment.

**5. A wrapper to make XGBoost fit in.** XGBoost wants labels as numbers (0, 1, 2…) and has no
`class_weight` option. `XGBWithLabels` in `models.py` translates text labels to numbers and back, and turns
class weights into per-row weights. Then XGBoost can be used exactly like the scikit-learn models.

## 11.4 How to read a test

Tests are the easiest way into the code, because each one is a tiny example with an answer. From
`tests/test_models.py`:

```python
def test_macro_f1_punishes_ignoring_a_rare_class():
    y = pd.Series(["Normal"] * 9 + ["Worms"])
    pred = pd.Series(["Normal"] * 10)
    m = evaluate(y, pred)
    assert m["accuracy"] == 0.9
    assert m["macro_f1"] < 0.5
```

Read it like a sentence: *"9 Normal and 1 Worms; the model says Normal every time; accuracy is 90% but
macro-F1 is below 0.5."* That's Lesson 6 in five lines. Run all checks with `pytest` in the `ml-ids` folder.
Every one should pass.

## 11.5 Exercise: find it yourself

Open the files and find:
1. Where `id` is dropped. *(Hint: `clean.py`.)*
2. Where the square-root weights are calculated. *(Hint: `class_weight_for` in `models.py`.)*
3. Where SMOTE is told to run only during training. *(Hint: the comment above `ImbPipeline`.)*
4. Where identical rows are kept in the same cross-validation fold. *(Hint: `duplicate_groups`.)*
5. Which test proves the ceiling uses the majority label. *(Hint: `tests/test_features.py`.)*

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-12-03, Claude, an expected question):** Why is the code split into many small files instead of
one notebook?
**A:** Three reasons. (1) Every notebook uses the same `build_model`, so all experiments are guaranteed to use
the same preparation. (2) Code in `src/` can be tested automatically, and notebook cells can't easily.
(3) Notebooks stay readable: they tell the story, and the mechanics live elsewhere.
