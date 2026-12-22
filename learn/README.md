# Learn the project from zero

This folder teaches the whole project to someone who knows nothing about networks or machine learning.
Read the lessons **in order**. Each one builds on the one before it.

| # | Lesson | What you'll be able to explain afterwards | Decisions it covers | Time |
|---|---|---|---|---|
| 1 | [Networks and attacks](01-networks-and-attacks.md) | What a packet and a flow are, and what each of the 9 attack types does | — | 25 min |
| 2 | [What machine learning is](02-what-is-machine-learning.md) | Features, labels, training, testing, and why the test set is sacred | D3 | 25 min |
| 3 | [Our dataset: UNSW-NB15](03-the-dataset.md) | Where the data comes from, what one row means, and why we picked it | D1, D2 | 25 min |
| 4 | [Preparing the data](04-preparing-the-data.md) | The problems we found in the data and how we fixed each one | D6 | 30 min |
| 5 | [The models](05-the-models.md) | How Logistic Regression, a Decision Tree, a Random Forest and XGBoost work | D4, D7, D8 | 30 min |
| 6 | [Measuring a model](06-measuring-a-model.md) | Accuracy, precision, recall, F1, macro-F1 and the confusion matrix | D5 | 30 min |
| 7 | [Reading our results](07-reading-our-results.md) | Why each score is high or low | — | 30 min |
| 8 | [All decisions, one card each](08-decisions.md) | Every choice we made, why we made it, and what we rejected | D1–D10 | reference |
| 9 | [The rare-class experiment](09-the-imbalance-experiment.md) | How we compared 8 setups fairly with cross-validation, and why XGBoost + sqrt weights won | D10 | 30 min |
| 10 | [The ceiling and feature selection](10-ceiling-and-features.md) | The best score any model could reach, where our errors come from, and which features we kept | D8 | 30 min |
| 11 | [Reading our code](11-reading-our-code.md) | What every file in `ml-ids/src` does, and how to read a test | — | 30 min |
| 12 | [Tuning the model's settings](12-tuning.md) | Hyper-parameters, random search, and why tuning barely helped | D11 | 25 min |
| 13 | [The final model, evaluated and explained](13-final-evaluation.md) | Final numbers, the alarm view, memorization check, SHAP explanations | — | 30 min |
| 14 | [Second dataset: CIC-IDS2017](14-cicids2017.md) | Why the same recipe scores 0.996 there, and the zero-day test | D2 | 25 min |
| 15 | [The report, the meeting and the defense](15-report-and-defense.md) | The 60-second story, who presents what, and answers to hard questions | — | 30 min |
| — | [Glossary](glossary.md) | Every word, in one line | — | reference |

## Start with the short version

Open **`learn/html/index.html`** in any browser (double-click it). It has the same 15 lessons, rewritten to be
short and visual, about 3 minutes each. Each page is one self-contained file, so you can send a single lesson
to a teammate and it opens offline.

The `.md` files in this folder are the **long version**, with more detail and the team's Q&A.

The short lessons are written in `learn/lessons/`. After changing one, rebuild the pages:

```bash
ml-ids/.venv/bin/python learn/build_site.py     # needs: pip install markdown
```

## How to use these files

1. **Read a lesson, then try to explain it out loud** to a teammate without looking. The parts where you get
   stuck are the parts to re-read.
2. **Every lesson ends with a "Questions & answers" section.** When something isn't clear:
   - ask Claude in chat, for example *"Lesson 6: why is precision for Backdoor so low?"*
   - Claude answers in chat **and adds the question and answer to the bottom of that lesson**, with the date
     and who asked.
   - Teammates can do the same, or write their question directly in the file and leave the answer empty.
     Claude fills it in next time.
3. **Before the supervisor meeting**, read the Q&A sections of all lessons. They are the questions real
   people on the team had, which makes them likely questions from the supervisor too.

## The rule for these files

Every number here comes from our own notebooks (`ml-ids/notebooks/`) or from the research notes
(`research/`). If a number in a lesson ever disagrees with a notebook, the notebook wins. Tell Claude, and the
lesson gets fixed.
