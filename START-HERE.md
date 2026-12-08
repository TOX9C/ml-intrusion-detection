# START HERE — read this before anything else

> **New (2026-11-27):** beginners, start with [`learn/`](learn/README.md): 15 step-by-step lessons from zero, each with a Q&A section that grows as the team asks questions.

> Written 2026-10-26. This is the map. Everything else (EXPERT-BRIEF, the 4 research files) is territory you consult later — do NOT read them cover to cover.

## 1. What your project actually is, in one story

Every device on a network talks to other devices in **conversations** (one browser loading one webpage = one conversation). Each conversation can be summarized as **~80 numbers**: how many bytes, how many packets, how fast, how long, in which direction.

Your dataset = **millions of these conversations**, each one **tagged** by security researchers: "this is normal" or "this is a DDoS attack" or "this is a port scan," etc.

Your project: **teach a computer program to look at those 80 numbers and guess the tag.** That's it. That's the whole project. Everything else — preprocessing, feature selection, metrics — is doing that one job well and proving you did it honestly.

**Why it matters:** classic intrusion detection uses rules written by hand ("if you see X, alert"). Attackers just change X. Machine learning instead *learns what attacks look like* from examples, so it can catch variants nobody wrote rules for. Your project tests that idea on real labeled data.

## 2. The six concepts you need (everything else is detail)

1. **Network flow** — one conversation between two devices, summarized as numbers. You never look at raw "packets" in this project; the dataset is already flows.
2. **Label / class** — the tag on each flow: BENIGN, DDoS, PortScan, etc. Because tags exist, this is called **supervised learning** (the program studies answered examples).
3. **Training vs testing** — you hide a portion of the data (the test set), let the program study the rest, then quiz it on the hidden part. If you quiz it on examples it already saw, the score is fake — this single mistake ("data leakage") is the #1 way students lose marks.
4. **Decision tree → Random forest → XGBoost** — a tree is a game of 20 questions ("bytes > 500? yes → ..."). A random forest = 100 trees voting, each trained on a random slice of the data. XGBoost = trees built in sequence, each new one focusing on the previous ones' mistakes. These three are your models. (StatQuest videos below make this visual in ~30 min.)
5. **Class imbalance & why accuracy lies** — the dataset is ~80% normal traffic. A program that always says "normal" scores 80% while catching zero attacks. Published models scored 99.8% accuracy on the Heartbleed subset while detecting **zero** of its 11 attacks. That's why we report per-class F1, not accuracy. This one fact is your edge in the defense.
6. **Misuse vs anomaly detection** — your project learns known attack types (= misuse detection, works only for what it studied). The alternative learns "normal" and flags anything odd (anomaly detection — catches unknown attacks but more false alarms). One sentence on this in the report, one backup slide in the defense; you're building the first kind.

If you understand these six, you understand your project. Everything in EXPERT-BRIEF.md hangs off them.

## 3. Your first week of research (ordered, with hours)

**Step 1 — today, 30 min:** read this file once more, then read EXPERT-BRIEF.md sections 1, 5 and 6 only. Skip the rest for now.

**Step 2 — this week, 2-3 h (watch, don't read):**
- StatQuest: "Decision and Classification Trees, Clearly Explained" (~18 min)
- StatQuest: "Random Forests Part 1 — Building, Using and Evaluating" (~10 min)
- StatQuest: "XGBoost" (~20 min) — optional but worth it
Index of all: https://statquest.org/video_index.html — these are the friendliest explanations that exist; the search I ran confirms the series order (trees → forests → boosting).
- Optional reading: Google's "Classification" page from their ML crash course (search: "machine learning crash course classification") — text alternative if you prefer reading.

**Step 3 — this week, 1 h (skim, don't study):** open 01-datasets.md §1 and §3 and skim for the shape of your two datasets. Then read ONLY the abstracts of the two dataset papers (links in the brief): Sharafaldin et al. 2018 (CIC-IDS2017) and Moustafa & Slay 2015 (UNSW-NB15). Abstracts are enough for now.

**Step 4 — the fun one, this week (starts week 1 of the build):** download the UNSW-NB15 CSVs, open them in Excel/pandas, and **look**: what do the rows look like? Count the classes. Plot the distribution. 30 minutes of touching real data teaches more than 3 hours of reading.

**Step 5 — when the dataset feels real (~week 2):** read the "what's wrong with CIC-IDS2017" story (EXPERT-BRIEF §5, the Engelen/Rosay/Lanvin papers). This is the part that makes you sound like an expert instead of a student who ran sklearn.

## 4. What NOT to do right now

- Don't read the 4 research files cover to cover — they're reference material, not textbooks.
- Don't read 50 papers. The full reading list is 8 items, ranked, in EXPERT-BRIEF §13, and 3 of them are optional.
- Don't study deep learning / neural networks theory — you're not using it; one paragraph in the report explains why trees win here.
- Don't start coding the model before you've looked at the data. EDA first, always.

## 5. How to use me

Ask in plain Arabic or English — "explain feature selection like I'm 5", "what's a macro F1", "write the download script", "why is my accuracy weird". I hold the expert knowledge (4 research files, 50 verified sources) so you don't have to. Your job is understanding and decisions; my job is everything mechanical. Week-by-week plan: PROJECT_STATE.md.
