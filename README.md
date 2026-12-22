# Machine Learning-Based Intrusion Detection for Cybersecurity

Graduation project. We train models to read a summary of a network connection (a *flow*) and say whether it is
normal traffic or one of nine types of attack.

## Results

Main dataset: UNSW-NB15, with its official train/test split (175,341 / 82,332 flows, 10 classes).
Macro-F1 is the average score over all classes, so rare attacks count as much as common ones.

| Model | Macro-F1 |
|---|---|
| Logistic Regression | 0.356 |
| Decision Tree | 0.489 |
| Random Forest | 0.512 |
| **XGBoost, final model** | **0.531** |
| *Best possible with these features* | *0.765* |

- **As an alarm:** it catches 99.2% of attacks, but raises a false alarm on 35% of normal traffic.
- **Why the best possible is not 1.0:** 6.4% of test flows are identical to flows of a different class, so no
  model can get them all right.
- **Compared with others:** level with the best result we found on the same test (about 0.526, Divekar et al.,
  2018, averaged by us from their per-class table).
- **Second dataset:** the same recipe scores 0.996 on a corrected CIC-IDS2017, using our own split. When we hide
  an attack type during training, only 0–35% of it raises an alarm, so new kinds of attack remain a weak point.

![Final model: what each class was labelled as](ml-ids/figures/15_confusion_matrix_final.png)

## Where to look

| You want to | Open |
|---|---|
| Learn the project from zero | [`learn/html/index.html`](learn/html/index.html): 15 short lessons. Download the repo, then double-click the file |
| Read the longer lessons on GitHub | [`learn/README.md`](learn/README.md) |
| Read the report (draft) | [`report/REPORT.md`](report/REPORT.md), or [`REPORT.docx`](report/REPORT.docx) |
| See the code, notebooks and charts | [`ml-ids/README.md`](ml-ids/README.md) |
| Check the sources | [`research/`](research/) |

## Run it

```bash
cd ml-ids
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt jupyter
python -m src.data          # downloads and checks the data
pytest                      # all tests should pass
jupyter notebook            # open notebooks/ and run 01 to 09 in order
```

On a Mac, XGBoost also needs `brew install libomp`. The data and the trained model are too big for Git: notebook
01 downloads the main dataset and notebook 08 rebuilds the model.
