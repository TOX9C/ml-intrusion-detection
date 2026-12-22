---
title: "Machine Learning-Based Intrusion Detection for Cybersecurity"
subtitle: "Graduation Project Report — DRAFT"
author: "[Student name 1] · [Student name 2] · [Student name 3]"
date: "Supervisor: د. يونس انس يونس — [University, Department] — [Month Year]"
---

> **How to use this draft.** This report was drafted with AI assistance from the project's own notebooks
> and results. Before submitting: (1) check your university's rules on AI assistance and disclose it if
> required; (2) rewrite each chapter in your own words. You must be able to defend every sentence, and the
> `learn/` lessons explain each one. (3) Fill in the bracketed placeholders. Every number in this draft comes
> from `ml-ids/results/` or the notebooks named next to it.

# Abstract

Intrusion detection systems (IDS) that rely on hand-written signatures miss variants of known attacks. This
project builds and evaluates machine-learning classifiers that label network flows as normal traffic or as
one of nine attack families, using the UNSW-NB15 dataset with its official train/test split, and repeats
the final recipe on a corrected version of CIC-IDS2017. We put methodological honesty first. Every
preprocessing step is fitted on training data only. Model choices are made by stratified cross-validation
whose folds keep identical rows together, and the test set is used only for reporting. Results are reported
with macro-averaged F1 and per-class metrics instead of accuracy. On UNSW-NB15 the final model (top-30
features, XGBoost with square-root class weights) reaches a multi-class macro-F1 of **0.531**, against a
Random Forest baseline of 0.512. As a binary alarm it detects **99.2%** of attacks, at a 35% false-alarm rate
on normal traffic. We show that a perfect classifier could reach only 0.765 on these features, because 6.4%
of test flows are identical to flows of a different class. This locates the remaining error: two attack
families (Analysis and Backdoor) are inseparable in this dataset. Explanations based on SHAP values show
that most classes are recognized through plausible behavioural features, but that "normal" traffic is
recognized mainly through a time-to-live (TTL) artefact of the lab. The same recipe reaches a macro-F1 of
0.996 on CIC-IDS2017. A zero-day experiment shows that this near-perfect score does not carry over to
attacks absent from training: when one family is hidden, only 0–35% of its flows raise an alarm. We conclude that, on these benchmarks, decisions about the data
(imbalance handling, leakage control, feature choice) affect results 3–7 times more than model tuning, and
that very high benchmark scores should be read as a property of the dataset as much as of the model.

# 1. Introduction

## 1.1 Problem

Organizations protect their networks with firewalls and intrusion detection systems. Classic IDSs are
**signature-based**: experts write rules that match known attack patterns. Attackers routinely evade them by
changing small details of an attack. Machine learning (ML) offers an alternative: learn what each attack
*looks like* from labeled examples, and recognize new flows with similar behaviour.

## 1.2 Objectives

1. Build a reproducible preprocessing pipeline for labeled network-flow data.
2. Compare classical ML models (Logistic Regression, Decision Tree, Random Forest, XGBoost).
3. Evaluate honestly on imbalanced data: no leakage, macro-averaged metrics, per-class results.
4. Explain which features the model relies on, and check for shortcut learning.
5. Test whether the recipe transfers to a second dataset.

## 1.3 Contributions

- A leakage-safe pipeline in which every learned step (encoding, feature selection, oversampling) lives inside
  the model pipeline, and every model choice is made by duplicate-aware cross-validation.
- A quantitative **ceiling analysis** showing the best macro-F1 any classifier could reach on UNSW-NB15's
  features (0.765), and where the gap lies class by class.
- A controlled comparison of four imbalance strategies, five feature sets and sixteen hyper-parameter settings,
  with the finding that data decisions dominate model tuning.
- Shortcut checks (TTL on UNSW-NB15, destination port on CIC-IDS2017), SHAP-based explanations, and a
  zero-day (held-out family) experiment.

## 1.4 Report structure

Chapter 2 gives background. Chapter 3 reviews related work. Chapter 4 describes the datasets, Chapter 5 the
method, and Chapter 6 the results. Chapter 7 discusses them, Chapter 8 lists limitations, and Chapter 9
concludes.

# 2. Background

## 2.1 Network flows

Data crosses a network in small **packets**. All packets exchanged between two endpoints for one purpose
form a **flow** (a connection). Flow-export tools such as Argus, Zeek (formerly Bro) and CICFlowMeter
summarize each flow as numeric features: duration, packets and bytes in each direction, rates, inter-arrival
times, TCP flags, and counts of related recent connections. Both datasets used here consist of such flow
records, one row per flow.

## 2.2 Intrusion detection

An IDS monitors traffic and raises alerts. **Misuse (signature) detection** recognizes known attacks.
**Anomaly detection** models normal behaviour and flags deviations. It can catch unseen attacks but produces
more false alarms. Supervised ML classifiers trained on labeled attacks, as in this project, are a learned
form of misuse detection.

## 2.3 Supervised classification

A classifier learns a mapping from **features** (the flow's measurements) to a **label** (Normal or an attack
family) from training examples. Its quality is measured on a **held-out test set** it never saw. **Data
leakage** is any path by which test information influences training, and it produces optimistic, invalid
scores. **Overfitting** is memorizing the training data rather than learning patterns that generalize.

## 2.4 Models

- **Logistic Regression** combines weighted features into class scores. Its decision boundaries are linear.
- **Decision Tree** learns a sequence of threshold questions on features. It captures interactions but
  overfits easily.
- **Random Forest** (Breiman, 2001) averages many trees, each trained on a bootstrap sample with random
  feature subsets, which reduces variance.
- **XGBoost** (Chen & Guestrin, 2016) builds trees sequentially by gradient boosting, so each tree corrects the
  residual errors of the previous ones.

## 2.5 Metrics under class imbalance

With a dominant class, **accuracy** rewards predicting that class. For each class, **precision** is the share
of predictions of that class that are correct, and **recall** is the share of its true members that are found.
**F1** is their harmonic mean. **Macro-F1** averages F1 over classes with equal weight, so rare attacks count
as much as normal traffic. **Weighted-F1** weights by class size. The **confusion matrix** shows which classes
are mistaken for which.

# 3. Related work

**Datasets.** Early work relied on KDD Cup 99 and its revision NSL-KDD (Tavallaee et al., 2009). These are
built from 1998 traffic, and NSL-KDD has since been withdrawn by its host. Yet a 2024 survey found that 41% of
recent ML-IDS studies still test on them (Frontiers in Computer Science, 2024). UNSW-NB15 (Moustafa & Slay,
2015, 2016) and CIC-IDS2017 (Sharafaldin et al., 2018) are the most-used modern alternatives.

**Typical reported results.** Many studies report 98–99.9% accuracy with Random Forest or XGBoost on these
datasets. Examples are Random Forest at 99.64% on a balanced binary subset of UNSW-NB15 (Manneh et al., 2024)
and XGBoost at 99.6% multi-class accuracy on CIC-IDS2017 (Banadaki, 2020). Where macro metrics are reported,
the picture changes: Banadaki's 99.6%-accuracy model has a macro-F1 of 0.878, and Hussein & Répás (2025)
report weighted-F1 0.98 next to macro-F1 0.86. On UNSW-NB15 with all ten classes, Random Forest reaches about
0.74 macro-F1 on random subsamples (PeerJ CS, 2021). A 2026 MSc dissertation using the official split reports
a Random Forest macro-F1 of 0.448 (Saini, 2026), trained on a 60,000-row sample. Divekar et al. (2018) use the
same official split and publish per-class F1 scores. Averaging them gives a macro-F1 of about 0.47 for Random
Forest, 0.50 for a Decision Tree, and 0.53 for Random Forest with SMOTE, their best.

**Dataset flaws.** Engelen, Rimmer & Joosen (2021) showed that CIC-IDS2017's flow extractor terminates TCP
flows incorrectly, producing about 25% meaningless "appendix" flows, that labels rely on inaccurate time
windows, and that the DoS Hulk attack was misimplemented. Rosay et al. (2021) documented miscalculated
features and duplicated columns. Lanvin et al. (2023) found an entire unlabeled port scan, and showed that
correcting it changes detection results. Engelen et al. released a corrected dataset, which we use.

**Evaluation pitfalls.** Arp et al. (2022) found data snooping in most of the security-ML papers they
reviewed. Random splits over traffic containing near-duplicate flows inflate scores (Hossain et al., 2026
report Random Forest dropping from 95% to under 40% accuracy across datasets). Wolff et al. (2024) found that
most resampling strategies, including SMOTE, *hurt* multi-class NetFlow classification.

**Models.** Grinsztajn et al. (2022) showed that tree ensembles remain state of the art on tabular data
compared with deep networks, which supports our model choice.

**Our position.** Following the "careful minority" of this literature, we use corrected or official splits,
macro metrics, leakage-safe pipelines, explanations, and a second dataset. We add a ceiling analysis and
controlled comparisons that quantify where the remaining error comes from.

# 4. Datasets

## 4.1 UNSW-NB15 (primary)

UNSW-NB15 was generated in 2015 in the UNSW Canberra Cyber Range Lab using the IXIA PerfectStorm tool, which
mixes realistic normal traffic with nine attack families. Flows were extracted with Argus and Bro-IDS. We use
the authors' official partition: **175,341 training and 82,332 test flows**, 42 features, 10 classes.

| Class | Train | Test |
|---|---|---|
| Normal | 56,000 | 37,000 |
| Generic | 40,000 | 18,871 |
| Exploits | 33,393 | 11,132 |
| Fuzzers | 18,184 | 6,062 |
| DoS | 12,264 | 4,089 |
| Reconnaissance | 10,491 | 3,496 |
| Analysis | 2,000 | 677 |
| Backdoor | 1,746 | 583 |
| Shellcode | 1,133 | 378 |
| Worms | 130 | 44 |

*Table 1. UNSW-NB15 class distribution (official split).*

**Data-quality findings** (notebooks 02–03):

- 38.6% of training rows are exact duplicates (89.5% within Generic).
- 17.4% of training rows have the same features as a row with a different label.
- The `id` column encodes class order and was dropped.
- 10.4% of test rows (8,560) also appear in the training set.
- Normal is 32% of train but 45% of test.
- TTL features (`sttl`, `dttl`) separate attack and normal hosts almost perfectly in this lab, a suspected
  shortcut.

Our download code verifies per-class counts, because at least one public mirror has train and test swapped.

## 4.2 CIC-IDS2017, corrected version (comparison)

CIC-IDS2017 contains five days of traffic captured in July 2017. We use the version corrected by Engelen et al.
(2021), which marks failed attacks as "Attempted". After dropping identifier columns (IP addresses, source
port, timestamp, flow id) and the "Attempted" rows, and after grouping 14 labels into 8 families, it has
**2,087,997 flows** and 83 features. Benign traffic is 76% of flows, and Heartbleed has only 11. CIC-IDS2017
has no official split, so we created one: 2/3 train and 1/3 test, stratified by class, with identical rows
kept on the same side.

# 5. Methodology

## 5.1 Pipeline and leakage control

Every learned transformation lives inside a scikit-learn `Pipeline`: categorical encoding, feature
selection, and (when used) SMOTE oversampling via `imblearn`'s pipeline. It is therefore fitted on training
data only and merely applied to test data. Cleaning rules that learn nothing (renaming, type fixes) are applied
to both sets. Rare category values (<100 training occurrences) are mapped to "other", with the vocabulary
learned on train.

## 5.2 Model selection protocol

All choices (imbalance method, feature set, hyper-parameters) were made with **3-fold stratified group
cross-validation on the training set**, scored by macro-F1. *Groups* keep identical rows in the same fold,
so a row cannot be both studied and quizzed. For feature-set comparisons, groups were defined on the 10 most
important columns, because a model that sees fewer columns perceives more rows as identical. Our first run
grouped on all 42 columns and favoured small feature sets as a result (top-10: 0.637 vs 0.594 when grouped
correctly). Each selection rule was fixed **before** the experiment, and the test set was used only to report
the chosen configurations.

## 5.3 Experiments

1. **Baselines** (notebook 04): Logistic Regression, Decision Tree and Random Forest, each with
   `class_weight="balanced"`, for binary and multi-class tasks, with and without duplicate rows. We also ran a
   TTL-removal test.
2. **Imbalance handling, D10** (notebook 05): {no weights, balanced weights, square-root weights, SMOTE-NC to
   10,000 rows per rare class} × {Random Forest, XGBoost}.
3. **Ceiling analysis** (notebook 06): for every group of identical test rows, predict the group's majority
   label. This gives an upper bound for any classifier using these features.
4. **Feature selection, D8** (notebook 06): all 42 features; correlation-pruned (|r| > 0.95); and top-30/20/10 by
   Random Forest importance, ranked inside each fold. Each set was run with and without TTL features. Rule: the
   smallest set within 0.01 of the best cross-validation score.
5. **Hyper-parameter tuning** (notebook 07): random search over 15 XGBoost settings plus the default.
6. **Final evaluation and explanation** (notebook 08): per-class metrics, a binary alarm derived from the
   multi-class output, seen vs unseen test rows, SHAP values computed natively by XGBoost, and throughput.
7. **Second dataset** (notebook 09): the same recipe without re-tuning, a destination-port removal check, and a
   zero-day test that holds out one attack family from training.

# 6. Results

## 6.1 Baselines

| Model | Binary acc. | Binary macro-F1 | Multi acc. | Multi macro-F1 |
|---|---|---|---|---|
| Logistic Regression | 0.867 | 0.863 | 0.620 | 0.356 |
| Decision Tree | 0.862 | 0.856 | **0.724** | 0.489 |
| Random Forest | **0.892** | **0.889** | 0.695 | **0.512** |
| "Always Normal" | 0.449 | — | 0.449 | 0.062 |

*Table 2. Baselines on the UNSW-NB15 official test set.*

![Accuracy vs macro-F1 for the baselines (figure 05).](05_accuracy_vs_macro_f1.png){width=80%}

The Decision Tree has the highest multi-class accuracy but a lower macro-F1 than the Random Forest. It is
better on Normal, which is 45% of test rows, and worse on rare attacks. Ranking by accuracy would have
chosen the weaker detector. Removing duplicates left macro-F1 unchanged (0.512 → 0.511). Removing TTL features
lowered it slightly (0.499). The main error was that DoS and Analysis flows were labeled Backdoor (58–59%),
a side effect of balanced class weights.

## 6.2 Imbalance handling

| Setup | CV macro-F1 | Test macro-F1 | Test accuracy |
|---|---|---|---|
| **XGBoost / square-root weights** | **0.643** | **0.525** | 0.728 |
| XGBoost / balanced | 0.623 | 0.517 | 0.698 |
| Random Forest / square-root | 0.621 | 0.505 | 0.729 |
| XGBoost / SMOTE | 0.615 | 0.505 | 0.756 |
| XGBoost / none | 0.610 | 0.512 | 0.764 |
| Random Forest / balanced | 0.607 | 0.512 | 0.695 |
| Random Forest / SMOTE | 0.586 | 0.496 | 0.743 |
| Random Forest / none | 0.569 | 0.474 | 0.755 |

*Table 3. Imbalance strategies (cross-validation on train; test for reporting).*

![Imbalance strategies ranked by cross-validation (figure 08).](08_imbalance_experiment.png){width=80%}

Both models rank the strategies identically: square-root > balanced > SMOTE > none. Accuracy runs the other way.
No weighting gives the highest accuracy and the lowest macro-F1. Square-root weights stopped the Backdoor
over-prediction, raising DoS F1 from 0.25 to 0.35 and Analysis F1 from 0.01 to 0.12. SMOTE never beat
class weights,
consistent with Wolff et al. (2024). Cross-validation scores are about 0.1 above test scores because of the
train/test distribution shift. The rankings largely agree.

## 6.3 The ceiling

A perfect classifier on UNSW-NB15's features would reach accuracy 0.936 and **macro-F1 0.765**. 6.4% of test
rows are unavoidably wrong. Per-class ceilings are 0.16 for Analysis, 0.19 for Backdoor and 0.68 for DoS, and
0.88–1.00 for every other class. Analysis and Backdoor are therefore essentially inseparable from Exploits and
DoS in this dataset. Conversely, Normal → Fuzzers confusion is *not* caused by identical rows (5 unavoidable
normal rows), so it is learnable.

![Per-class distance to the ceiling (figure 11).](11_ceiling_per_class.png){width=80%}

## 6.4 Feature selection

| Feature set | Features | CV macro-F1 | CV without TTL | Test macro-F1 |
|---|---|---|---|---|
| All | 42 | 0.628 | 0.617 | 0.525 |
| Correlation-pruned | 33 | 0.611 | 0.595 | 0.521 |
| **Top 30** | **30** | **0.628** | 0.619 | **0.535** |
| Top 20 | 20 | 0.617 | 0.601 | 0.554 |
| Top 10 | 10 | 0.599 | 0.581 | 0.538 |

*Table 4. Feature selection with strict cross-validation grouping.*

![Feature sets with and without TTL features (figure 12).](12_feature_selection.png){width=80%}

The pre-set rule selected the top 30 features, which score the same as all 42. Top-20 has the best test score,
but it was not selected, because choosing by test score would bias the estimate. Correlation pruning was the
worst option: strongly correlated flow features still differ in the cases that separate classes. Removing TTL
features cost 0.010–0.017 at every size.

## 6.5 Hyper-parameter tuning

The best of 16 settings (600 trees, depth 6, learning rate 0.03, `min_child_weight` 3, subsample 0.85) improved
cross-validation macro-F1 from 0.628 to 0.640. That is about one fold-to-fold standard spread (0.015). On the
test set it scored 0.531, against 0.535 for the default. Following the pre-set rule, the tuned model is the
final model, and **tuning yielded no reliable improvement**. Individual hyper-parameters moved macro-F1 by
about 0.01. Data decisions moved it by 0.03–0.07.

## 6.6 Final model

| Class | Precision | Recall | F1 | Ceiling F1 |
|---|---|---|---|---|
| Generic | 0.998 | 0.971 | 0.984 | 0.999 |
| Reconnaissance | 0.888 | 0.836 | 0.861 | 0.948 |
| Normal | 0.985 | 0.647 | 0.781 | 1.000 |
| Exploits | 0.758 | 0.657 | 0.704 | 0.806 |
| Worms | 0.607 | 0.773 | 0.680 | 0.989 |
| DoS | 0.348 | 0.466 | 0.399 | 0.677 |
| Fuzzers | 0.270 | 0.652 | 0.382 | 0.883 |
| Shellcode | 0.229 | 0.950 | 0.369 | 0.999 |
| Analysis | 0.058 | 0.223 | 0.092 | 0.158 |
| Backdoor | 0.038 | 0.158 | 0.061 | 0.190 |
| **Macro average** | | | **0.531** | **0.765** |

*Table 5. Final model (top-30 → tuned XGBoost, square-root weights) on the official test set.*

![Final confusion matrix (figure 15).](15_confusion_matrix_final.png){width=70%}

![Mean |SHAP| per feature and class (figure 16).](16_shap_by_class.png){width=85%}

- **As a binary alarm** (any non-Normal prediction), the model detects 99.2% of attacks with 77.5% precision.
  35% of normal flows raise an alarm. The dedicated binary Random Forest is better balanced (macro-F1 0.889 vs
  0.825).
- **Memorization:** test rows that also occur in training score *lower* (macro-F1 0.40) than unseen rows
  (0.55), because they are concentrated in the contradictory groups.
- **Explanations:** mean absolute SHAP values show `service` (DNS) and `sbytes` driving Generic,
  `ct_src_dport_ltm` driving Shellcode, mean packet size driving Analysis, and payload size driving Worms. These
  are plausible behavioural signals. **Normal is driven mainly by `sttl`**, the lab's TTL artefact.
- **Throughput:** about 15,000 flows per second on a laptop, with a 180 MB model.

## 6.7 CIC-IDS2017

| Model | Accuracy | Macro-F1 |
|---|---|---|
| Random Forest / balanced | 0.9999 | 0.985 |
| Our recipe (top-30 → tuned XGBoost / sqrt) | 0.9999 | **0.996** |
| Ceiling | 1.000 | 1.000 |

*Table 6. Same recipe, no re-tuning, on corrected CIC-IDS2017.*

![Same recipe on both datasets (figure 18).](18_two_datasets.png){width=75%}

The recipe transfers: without any re-tuning it beats the baseline, most visibly on the rarest classes
(Infiltration F1 1.000 vs 0.909, WebAttack 0.971 vs 0.957). The ceiling is 1.0. No identical flows carry
different labels, unlike UNSW-NB15.

**Destination-port check.** Removing `Dst Port` lowers macro-F1 from 0.996 to 0.992. The port helps but is not
required.

**Zero-day check.** We retrained the model four times, each time without one attack family, and measured how
many of that family's test flows still received *any* attack label:

| Hidden family | Test flows | Raised an alarm | Labels given |
|---|---|---|---|
| DDoS | 31,715 | 35.2% | DoS 11,130 · Benign 20,564 |
| PortScan | 76,945 | 0.02% | Benign 76,927 |
| BruteForce | 2,311 | 0.09% | Benign 2,309 |
| Bot | 245 | 0% | Benign 245 |

*Table 7. Zero-day test on CIC-IDS2017.*

![Zero-day test (figure 19).](19_zero_day.png){width=75%}

The model that scores 0.996 on known attacks recognizes almost none of an unseen family. The exception is DDoS,
which resembles the known DoS family. A supervised classifier learns the attacks it was shown, not a general
notion of malicious traffic.

# 7. Discussion

**Why the two datasets differ so much.** UNSW-NB15 contains many flows that are identical across attack
families. Its ceiling is 0.765, and our model reaches about 70% of it. Corrected CIC-IDS2017 has no such
contradictions (ceiling 1.0), and each attack tool produces highly regular traffic, so near-perfect scores are
reachable. The same recipe gives 0.53 on one benchmark and 0.996 on the other. This difference reflects the
datasets more than any modelling choice, and it warns against comparing headline numbers across papers.

**Data decisions matter more than model tuning.** Imbalance handling changed macro-F1 by up to 0.07, feature
and TTL choices by about 0.03, and hyper-parameter tuning by about 0.01 on cross-validation and nothing on the
test set.

**Honest numbers against the literature.** Our UNSW-NB15 macro-F1 (0.531) is lower than the 74–99% figures common
in the literature. Those figures typically come from random subsamples, resampling before splitting, or
accuracy alone. On the same official split it is above the 0.448 of Saini (2026) and level
with the best result we found, about 0.526 (Divekar et al., 2018, averaged by us from their rounded per-class
table). We therefore claim a comparable score, not a new record.

**Direct comparison on another protocol.** Mezher et al. (2026) pool the official files and re-split them 80/20 at
random (stratified, seed 42). Under that easier protocol our final recipe, not re-tuned, reaches macro-F1 0.619
against their 0.592 (their 95% interval is 0.576–0.605), with lower accuracy (0.810 against 0.834). Our settings
were chosen on the official training file, part of which falls in this test split, so we report this only as a
comparison with that paper (`src/pooled.py`).

**Shortcuts.** Both datasets carry lab artefacts: TTL in UNSW-NB15, and destination ports and tool-specific
timing in CIC-IDS2017. Our models use them when available. The removal experiments show they are *convenient
but not necessary*, and the SHAP analysis makes the dependence visible rather than hidden.

**Practical design.** A deployment would use a binary model as the alarm (high recall) and the multi-class model
to name the attack and explain it.

# 8. Limitations and threats to validity

- Both datasets are generated in labs with a small set of attack tools. Real traffic is more diverse.
- UNSW-NB15's labels contain contradictions that cap achievable performance. Its official split differs in
  class proportions between train and test.
- CIC-IDS2017 has no official split. Our grouped random split keeps identical rows together but not time order.
  Rare classes (Heartbleed: 4 test rows; Infiltration: 12; WebAttack: 35) make macro-F1 unstable.
- Feature selection, tuning and imbalance were decided on UNSW-NB15 and only transferred to CIC-IDS2017.
- Supervised detection cannot recognize attack families absent from training: on CIC-IDS2017, 0–35% of a
  hidden family raised an alarm (Section 6.7).
- The TTL artefact is the main signal for normal traffic in UNSW-NB15.

# 9. Conclusion and future work

We built a leakage-safe, reproducible ML intrusion-detection pipeline and evaluated it honestly on two modern
datasets. On UNSW-NB15 the final XGBoost model reaches macro-F1 0.531 against a ceiling of 0.765, and detects 99.2%
of attacks as a binary alarm. On corrected CIC-IDS2017 the same recipe reaches 0.996. The analysis shows where
errors come from (dataset contradictions vs learnable confusions), which choices matter (data over tuning), and
what the model relies on (behavioural features plus a TTL artefact).

**Future work:**

1. A two-stage system (binary alarm, then attack naming).
2. Anomaly detection, for example Isolation Forest or an autoencoder trained on normal traffic, for unseen
   attacks.
3. Cross-dataset training with a shared feature set.
4. Time-ordered splits.
5. Reducing Normal → Fuzzers false alarms, the largest learnable error.

# References

- Arp, D. et al. (2022). Dos and Don'ts of Machine Learning in Computer Security. *USENIX Security*.
- Banadaki, Y. M. (2020). Evaluating the performance of machine learning algorithms for network intrusion detection systems in IoT infrastructure. *J. Advanced Computer Science & Technology*, 9(1).
- Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1), 5–32.
- Chen, T. & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *KDD*.
- Divekar, A. et al. (2018). Benchmarking datasets for Anomaly-based Network Intrusion Detection: KDD CUP 99 alternatives. arXiv:1811.05372.
- Engelen, G., Rimmer, V. & Joosen, W. (2021). Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study. *IEEE SPW*. doi:10.1109/SPW53761.2021.00009
- Frontiers in Computer Science (2024). Survey of ML-based intrusion detection (41% of studies on outdated datasets). doi:10.3389/fcomp.2024.1387354
- Grinsztajn, L., Oyallon, E. & Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on typical tabular data? *NeurIPS Datasets & Benchmarks*.
- Hossain, et al. (2026). Cross-dataset generalisation of ML intrusion detection. arXiv:2605.04407.
- Hussein, & Répás (2025). An AI-Driven Framework for Network Intrusion Detection Using ANOVA-Based Feature Selection. *IJACSA*, 16(12). doi:10.14569/ijacsa.2025.0161280
- Lanvin, M. et al. (2023). Errors in the CICIDS2017 Dataset and the Significant Differences in Detection Performances It Makes. *CRiSIS 2022, LNCS*. doi:10.1007/978-3-031-31108-6_2
- Lundberg, S. & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. *NeurIPS*.
- Manneh, et al. (2024). Random Forest vs SVM on UNSW-NB15. *ICR 2024, LNNS 1058*.
- Mezher, A. E., Tayyeh, H. K., AbdulRazzaq, A. A. & AL-Jumaili, A. S. A. (2026). Reproducible Multiclass Intrusion Detection on UNSW-NB15 Using XGBoost: A Leakage-Safe Pipeline with χ² Feature-Selection Ablations. *IJSSE*. doi:10.18280/ijsse.160714
- Moustafa, N. & Slay, J. (2015). UNSW-NB15: a comprehensive data set for network intrusion detection systems. *MilCIS*. doi:10.1109/MilCIS.2015.7348942
- Moustafa, N. & Slay, J. (2016). The evaluation of Network Anomaly Detection Systems: Statistical analysis of the UNSW-NB15 data set and the comparison with the KDD99 data set. *Information Security Journal*. doi:10.1080/19393555.2015.1125974
- PeerJ Computer Science (2021). Network intrusion detection using oversampling technique and machine learning algorithms. 7:e820.
- Rosay, A. et al. (2021). From CIC-IDS2017 to LYCOS-IDS2017: A corrected dataset for better performance. *WI-IAT*. doi:10.1145/3486622.3493973
- Saini, N. (2026). Network intrusion detection, MSc dissertation, University of Bath. github.com/NamanSaini04/Network-Intrusion-detection-msc-dissertation
- Sharafaldin, I., Lashkari, A. H. & Ghorbani, A. A. (2018). Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization. *ICISSP*. doi:10.5220/0006639801080116
- Tavallaee, M. et al. (2009). A detailed analysis of the KDD CUP 99 data set. *IEEE CISDA*. doi:10.1109/CISDA.2009.5356528
- Wolff, et al. (2024). Systematic Evaluation of Synthetic Data Augmentation for Multi-class NetFlow Traffic. arXiv:2408.16034.

> Before submitting, open each reference and complete missing author names and page numbers. Entries marked
> "et al." or with a missing first author were recorded that way in our research notes.

# Appendix A — Decision log

| # | Decision | Choice | Evidence |
|---|---|---|---|
| D1 | Primary dataset | UNSW-NB15, official split | Comparable, leak-free, laptop-sized |
| D2 | Second dataset | Corrected CIC-IDS2017 | Section 6.7 |
| D3 | Task | Supervised multi-class + binary | Project brief |
| D4 | Models | LR, DT baselines; RF, XGBoost main | Grinsztajn et al. 2022; Table 3 |
| D5 | Headline metric | Macro-F1 + per-class | Table 2 |
| D6 | Split / leakage | Official split; pipeline-internal fitting; grouped CV | Section 5.1–5.2 |
| D7/D10 | Imbalance | Square-root class weights | Table 3 |
| D8 | Features | Top 30 by importance | Table 4 |
| D9 | Tools | Python, scikit-learn, XGBoost, imbalanced-learn | — |
| D11 | Hyper-parameters | Random-search winner (no reliable gain) | Section 6.5 |

# Appendix B — Reproducing the results

```
cd ml-ids
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt jupyter
pytest                                   # all checks pass
jupyter notebook                         # run notebooks 01 → 09 in order
```

Long experiments cache their results in `results/`. To recompute: `python -m src.d10`, `src.d8`, `src.tuning`,
`src.cicids`, `src.d2`, `src.d2_checks`.
