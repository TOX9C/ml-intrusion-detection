# Lesson 2 — What machine learning is

**Goal:** understand what "training a model" means, with no maths.

---

## 2.1 The idea in one example

Imagine teaching a child to tell apples from oranges. You don't write rules like "if the colour code is
#FF0000 then apple". You **show them many examples with the answer**, and they figure out the pattern
themselves.

Machine learning is the same:

| Word | Meaning | In our project |
|---|---|---|
| **Example (row)** | One thing we know about | One network flow |
| **Features** | The measurements of that thing | `dur`, `sbytes`, `proto` ... (42 columns) |
| **Label** | The correct answer | `Normal`, `DoS`, `Exploits` ... |
| **Model** | The thing that learns the pattern | Random Forest, for example |
| **Training** | Showing the model examples *with* answers | `.fit(train)` in the code |
| **Prediction** | The model guessing the answer for a new example | `.predict(test)` in the code |

Because every training example comes with the correct answer, this is called **supervised learning**.
The labels "supervise" the learning.

## 2.2 Classification: picking a box

When the answer is one of a fixed set of categories, the task is called **classification**. We do it two
ways:

- **Binary:** 2 boxes. *Normal* or *Attack*. Like a smoke detector: is something wrong, yes or no?
- **Multi-class:** 10 boxes. *Normal* plus the 9 attack families. Like a doctor: *which* illness is it?

Multi-class is much harder. It's easy to notice "something is off" and hard to name exactly what it is.
That's why our binary scores (around 0.89) are much higher than our multi-class scores (around 0.51).

## 2.3 The most important rule: training data vs test data

If you give students the exam questions to study from, a perfect exam score proves nothing. They
memorized; they didn't learn.

So we split the data in two:

- **Training set (175,341 flows):** the model studies these, with answers.
- **Test set (82,332 flows):** a **sealed exam**. The model never sees it while learning. We use it once,
  at the end, to measure how good the model really is.

> **Data leakage** means any information from the test set sneaking into training. It makes scores look
> great and means nothing. It is the number one way student projects lose marks. Lesson 4 shows the
> sneaky ways it happens.

## 2.4 Overfitting: memorizing instead of learning

A model can do *perfectly* on the training data and badly on new data. That's like a student who
memorized the practice questions word for word but can't answer a reworded one. It's called
**overfitting**.

The opposite is **generalizing**: learning the real pattern, so it works on flows it has never seen. The
test score tells us how well the model generalizes.

## 2.5 What our model can and can't do (Decision D3)

There are two kinds of ML-based detection:

| | **Misuse detection (ours)** | **Anomaly detection** |
|---|---|---|
| Learns from | Examples of normal traffic *and* each attack | Normal traffic only |
| Good at | Recognizing known attack types and naming them | Spotting brand-new attacks (zero-days) |
| Bad at | Attacks it never saw in training | Saying *which* attack; many false alarms |

**D3, our choice:** supervised multi-class (plus binary as the easier version), because the project
description asks us to "distinguish normal traffic from different categories of attacks". Anomaly
detection is a good **future work** item, and mentioning it ourselves shows we know the limits.

---

## Check yourself

1. What are the features and what is the label in our project?
2. Why can't we test the model on the data it trained on?
3. A model scores 100% on training data and 60% on test data. What happened?
4. Why is multi-class harder than binary?

---

## Questions & answers

> Add questions at the bottom. Format: **Q (date, name):** ... then **A:** ...

**Q (2026-11-27, Claude, an expected question):** Why don't we just write rules ourselves instead of
training a model?
**A:** With 42 features and 10 classes, the patterns are combinations like "short duration AND few bytes
AND service is dns AND many similar flows in the last minute". There are far too many for a human to find
and write down. Also, rules break when attackers change one detail. A model finds the combinations
automatically, and we can measure exactly how well it works.
