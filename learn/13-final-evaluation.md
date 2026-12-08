# Lesson 13 — The final model, evaluated and explained

**Goal:** know the final numbers, what they mean for a real security team, and how to explain *why* the model
makes a decision.
Notebook: `ml-ids/notebooks/08_final_evaluation.ipynb`. Read Lessons 9–12 first.

---

## 13.1 The final model, in one line

**Top-30 features → XGBoost (600 trees, depth 6, learning rate 0.03) with square-root class weights.**
Every part of that line was chosen by cross-validation on training data: D10 (Lesson 9), D8 (Lesson 10),
tuning (Lesson 12).

## 13.2 The numbers

| | Final model | Ceiling |
|---|---|---|
| **Multi-class macro-F1** | **0.531** | 0.765 |
| Multi-class accuracy | 0.716 | 0.936 |

| Class | Precision | Recall | F1 | What it means |
|---|---|---|---|---|
| Generic | 1.00 | 0.97 | 0.98 | Nearly perfect |
| Reconnaissance | 0.89 | 0.84 | 0.86 | Strong |
| Normal | 0.99 | 0.65 | 0.78 | When it says "normal" it's right, but it flags a third of normal flows |
| Exploits | 0.76 | 0.66 | 0.70 | Good |
| Worms | 0.61 | 0.77 | 0.68 | 34 of 44 caught |
| DoS | 0.35 | 0.47 | 0.40 | Mixed up with Exploits/Backdoor (identical rows) |
| Fuzzers | 0.27 | 0.65 | 0.38 | Found, but the name is over-used (normal flows called Fuzzers) |
| Shellcode | 0.23 | 0.95 | 0.37 | Almost all found, name over-used |
| Analysis | 0.06 | 0.22 | 0.09 | Dataset limit (ceiling 0.16) |
| Backdoor | 0.04 | 0.16 | 0.06 | Dataset limit (ceiling 0.19) |

Chart: `figures/15_confusion_matrix_final.png`.

## 13.3 As an alarm system

A security team first asks: *does the alarm go off for attacks?* Count any non-"Normal" prediction as an alarm:

- **99.2% of attacks trigger the alarm.** Only 0.8% slip through.
- **35% of normal flows also trigger it** (false alarms). About 1 in 4.4 alarms is false.

The dedicated binary model from notebook 04 is better balanced (macro-F1 0.889 vs 0.825), because our final
model was built to take rare attacks seriously, which makes it suspicious of everything.
**Practical design:** a binary model raises the alarm, then the multi-class model names the attack. That's a
two-stage system, and we put it in future work.

## 13.4 Does memorizing help? No.

10.4% of test rows (8,560) are exact copies of training rows. A cheating model would score best on them. Ours
scores **worse** on them (macro-F1 0.40 vs 0.55 on new rows). Those copied rows come mostly from DoS, Exploits,
Generic and Reconnaissance, the groups where identical rows carry *different* labels. Having seen a row doesn't
help when it was labeled two different ways.

> Say it in the meeting: *"The 10% train/test overlap doesn't inflate our score. The overlapping rows
> actually score lower, because they're the contradictory ones."*

## 13.5 Explaining decisions: SHAP values

For each prediction, XGBoost can split the answer into **pushes from each feature**: "+1.1 towards
Reconnaissance because service = http, −0.2 because sbytes = 934…". These are **SHAP values**. The idea comes
from game theory: the features are players in a team, and the prediction is the team's score, shared fairly
by asking how much each player adds on average in every possible line-up.

**Which features drive which class** (`figures/16_shap_by_class.png`):

| Class | Main signal | Does it make sense? |
|---|---|---|
| Normal | `sttl` (TTL) | **No, it's the lab artefact.** Our biggest limitation |
| Generic | `service` (DNS) and `sbytes` | Yes: crypto attacks over DNS with fixed sizes |
| Shellcode | `ct_src_dport_ltm` | Yes: repeated connections to one port to deliver a payload |
| Analysis | `smean` (average packet size) | Yes: scans and spam have typical packet sizes |
| Worms | `sbytes` | Yes: worms carry a fixed-size payload |
| DoS | `smean`, `ct_srv_dst` | Yes: repeated hits on the same service |

**One decision explained** (`figures/17_one_flow_explained.png`): a flow was called Reconnaissance mainly
because it was HTTP, between two machines with only one recent connection (a single probe), with small
answers. An analyst can check each of those reasons. That's what makes an ML-based IDS trustworthy rather
than a black box.

## 13.6 Speed

About **15,000 flows per second** on a laptop. A busy company network makes roughly 1,000–10,000 new flows per
second, so it could keep up. The model file is about 180 MB.

---

## Check yourself

1. The model catches 99.2% of attacks. Why isn't that the headline number?
2. Why does the dedicated binary model have a better binary score than our final model?
3. Why do test rows seen in training score *worse*?
4. What's a SHAP value, in one sentence?
5. Which explanation reveals a weakness, and which ones show real learning?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-12-03, Claude, an expected question):** If TTL is the main signal for Normal, is the whole model
fake?
**A:** No. We removed all TTL features and retrained (Lesson 10): macro-F1 dropped only about 0.01. So the model
*uses* TTL when it's available, because it's the easiest signal, but other features carry nearly the same
information. The SHAP chart shows what the model prefers, not what it needs. Both facts go in the report.
