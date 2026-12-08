# Glossary

One line each. The lesson number in brackets is where it's explained properly.

| Word | Meaning |
|---|---|
| **Accuracy** | Correct predictions ÷ all predictions. Misleading when classes are uneven. [6] |
| **Anomaly detection** | Learn only "normal" and flag anything unusual. Our future work. [2] |
| **Baseline** | A simple model trained first, so better models have something to beat. [5] |
| **Binary classification** | Two possible answers: Normal or Attack. [2] |
| **Class** | One possible answer (Normal, DoS, Worms …). We have 10. [2] |
| **Ceiling** | The best score any model could reach on these features; identical rows with different labels make 100% impossible. Ours: macro-F1 0.765. [10] |
| **Class imbalance** | Some classes have far more rows than others (Generic 40,000 vs Worms 130). [3] |
| **`class_weight="balanced"`** | Makes mistakes on rare classes cost more during training. [5] |
| **Confusion matrix** | Table of true class vs predicted class; shows exactly which mistakes happen. [6] |
| **Correlation** | How strongly two columns move together. >0.95 means they're near-copies. [4] |
| **Cross-validation (CV)** | Split the training data into parts, train on some, quiz on the rest, rotate, and average. Used to *choose* setups without touching the test set. [9] |
| **Hyper-parameter** | A setting chosen before training (number of trees, depth); tuned with cross-validation. [12] |
| **Data leakage** | Test-set information sneaking into training, which makes scores fake. [2, 4] |
| **Decision Tree** | A model that asks a sequence of yes/no questions. [5] |
| **Duplicate row** | A row exactly identical to another one. 38.6% of our training set. [4] |
| **EDA** | Exploratory data analysis: studying the data with counts and charts before modelling. [4] |
| **Encoding** | Turning text categories (tcp, udp) into numbers. Ordinal or one-hot. [4] |
| **F1 score** | One number combining precision and recall; low if either is low. [6] |
| **Feature** | One measured column of a flow (`dur`, `sbytes` …). We have 42. [2] |
| **Feature importance** | How much a model relied on each feature. [5] |
| **Feature selection** | Keeping only the useful features. Decision D8. [5] |
| **Fit / train** | Let the model learn from the training data (`.fit()`). [2] |
| **Flow** | One conversation between two machines, summarized as numbers. One row in our data. [1] |
| **Fold** | One of the parts in cross-validation. We use 3. [9] |
| **Generalize** | Work well on data the model has never seen. [2] |
| **IDS** | Intrusion Detection System: watches traffic and alerts on attacks. [1] |
| **Label** | The correct answer for a row (`attack_cat`, or `label` 0/1). [2] |
| **Logistic Regression** | A model that adds up weighted features; can only draw straight boundaries. [5] |
| **Macro-F1** | Average F1 over classes, every class counted equally. Our headline score. [6] |
| **Misuse detection** | Learning known attack types from examples. What we build. [2] |
| **Model** | The program that learns a pattern from examples and makes predictions. [2] |
| **Multi-class classification** | More than two possible answers; for us, 10. [2] |
| **Official split** | The fixed train/test files published by the dataset authors. [3] |
| **Overfitting** | Memorizing the training data instead of learning the pattern. [2] |
| **Packet** | A small piece of data sent across a network, like an envelope. [1] |
| **Pipeline** | Preprocessing plus model glued together so they're always learned from train only. [4] |
| **Precision** | When the model says X, how often is it really X? [6] |
| **Protocol** | The rules packets follow (TCP, UDP). Column `proto`. [1] |
| **Random Forest** | Many decision trees, each trained a little differently, voting. [5] |
| **Recall** | Of all the real X, how many did the model find? [6] |
| **Random search** | Trying random combinations of hyper-parameters instead of all of them. [12] |
| **Scaling** | Putting numeric columns on similar ranges. Needed by Logistic Regression, not by trees. [4] |
| **Service** | What a connection is for (http, dns, ftp …). [1] |
| **SMOTE** | Creates synthetic rows for rare classes. Must be done on training data only. Didn't help us. [5, 9] |
| **Square-root (sqrt) weights** | Halfway between no weights and balanced weights. Our winner. [9] |
| **SHAP value** | How much one feature pushed one prediction towards a class; explains decisions. [13] |
| **Supervised learning** | Learning from examples that come with the correct answer. [2] |
| **Test set** | The sealed exam: 82,332 rows used once to measure the model. [2] |
| **Training set** | The 175,341 rows the model studies from. [2] |
| **TTL** | Time to live: a per-packet counter that drops at each router. `sttl`/`dttl`. [1, 4] |
| **Weighted-F1** | Average F1 where big classes count more. [6] |
| **XGBoost** | Trees built one after another, each fixing the previous ones' mistakes. [5] |
| **Zero-day attack** | An attack type never seen before; a supervised model wasn't trained on it. [14] |
