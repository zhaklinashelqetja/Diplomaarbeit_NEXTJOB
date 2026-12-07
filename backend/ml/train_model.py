"""
train_model.py - trains the NextJob review model on Albanian reviews.

One model for the 10 categories. For each of the 5 topics (price,
punctuality, quality, response, manner) it answers: none / good / bad.

  text -> clean()   lowercase, ë->e, ç->c, negated words get "neg_"
       -> features  TF-IDF of words and word pairs ("neg_vonua", "i shtrenjte")
                    + TF-IDF of 2-5 letter pieces ("vonoi", "vonese", typos)
       -> one logistic regression per topic

Trained on: ml/training_reviews.csv  (made by generate_data.py)
Tested on:  ml/test_reviews.csv      65 reviews written separately, never trained on
            ml/seed_reviews.csv      the 100 reviews of the seed. They were used
                                     while building the phrase bank, so this
                                     number is too optimistic.

Run from backend/:  python3 -m ml.train_model
Output:  ml/models/review_model.joblib
         ml/evaluation.md   (results for the documentation)
"""
import csv
import os
from datetime import date

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multioutput import MultiOutputClassifier
from sklearn.pipeline import FeatureUnion, Pipeline

from ml.common import TOPICS, clean, predict

HERE = os.path.dirname(__file__)
MODEL_FILE = os.path.join(HERE, "models", "review_model.joblib")
REPORT_FILE = os.path.join(HERE, "evaluation.md")
CATEGORIES = [c for pair in TOPICS.values() for c in pair]


def load(name):
    """[(text, {categories}), ...] from one of the csv files"""
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return [(r["text"], {c for c in r["labels"].split("|") if c})
                for r in csv.DictReader(f)]


def topic_answers(categories):
    """{"punctual", "rude"} -> ["none", "good", "none", "none", "bad"]"""
    return ["good" if good in categories else "bad" if bad in categories else "none"
            for good, bad in TOPICS.values()]


def build_model():
    return Pipeline([
        ("features", FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5),
                                     sublinear_tf=True)),
        ])),
        # "balanced": most reviews do NOT mention a given topic, so "none"
        # would win too often; this gives good/bad answers more weight
        ("clf", MultiOutputClassifier(
            LogisticRegression(C=5, class_weight="balanced", max_iter=2000))),
    ])


def evaluate(model, rows):
    """Count per category: right (tp), wrongly found (fp), missed (fn)."""
    counts = {c: {"tp": 0, "fp": 0, "fn": 0} for c in CATEGORIES}
    exact = 0
    for (_, truth), found in zip(rows, predict(model, [t for t, _ in rows])):
        got = {c["category"] for c in found}
        exact += got == truth
        for c in got & truth:
            counts[c]["tp"] += 1
        for c in got - truth:
            counts[c]["fp"] += 1
        for c in truth - got:
            counts[c]["fn"] += 1
    return counts, exact


def scores(tp, fp, fn):
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def report_table(title, rows, counts, exact):
    lines = [f"## {title}", "",
             "| Category | Reviews | Precision | Recall | F1 |",
             "|---|---|---|---|---|"]
    total = {"tp": 0, "fp": 0, "fn": 0}
    for c in CATEGORIES:
        k = counts[c]
        for key in total:
            total[key] += k[key]
        p, r, f = scores(k["tp"], k["fp"], k["fn"])
        lines.append(f"| {c} | {k['tp'] + k['fn']} | {p:.2f} | {r:.2f} | {f:.2f} |")
    p, r, f = scores(total["tp"], total["fp"], total["fn"])
    lines += [f"| **all (micro)** | {total['tp'] + total['fn']} | **{p:.2f}** | "
              f"**{r:.2f}** | **{f:.2f}** |", "",
              f"Completely right (all categories of the review): {exact} of "
              f"{len(rows)} ({exact / len(rows):.0%})", ""]
    return lines


def top_words(model, n=5):
    """Strongest words per category: shows WHY the model decides (explainability)."""
    names = model.named_steps["features"].get_feature_names_out()
    word_idx = [i for i, name in enumerate(names) if name.startswith("word__")]
    lines = ["## Strongest words per category", "",
             "| Category | Words |", "|---|---|"]
    for (good, bad), est in zip(TOPICS.values(), model.named_steps["clf"].estimators_):
        classes = list(est.classes_)
        for cat, answer in ((good, "good"), (bad, "bad")):
            weights = est.coef_[classes.index(answer)]
            best = sorted(word_idx, key=lambda i: weights[i], reverse=True)[:n]
            lines.append(f"| {cat} | " + ", ".join(names[i][6:] for i in best) + " |")
    return lines + [""]


def main():
    train = load("training_reviews.csv")
    model = build_model()
    model.fit([clean(t) for t, _ in train], [topic_answers(c) for _, c in train])
    os.makedirs(os.path.dirname(MODEL_FILE), exist_ok=True)
    joblib.dump(model, MODEL_FILE)

    report = ["# Review model - evaluation", "",
              f"Trained on {date.today():%d.%m.%Y} with {len(train)} generated "
              "Albanian reviews (`training_reviews.csv`).", ""]
    for title, name in (
            ("Test set: 65 reviews written separately, never used for training",
             "test_reviews.csv"),
            ("Seed reviews: the 100 reviews of the platform's test data "
             "(used while building the phrase bank, so optimistic)",
             "seed_reviews.csv")):
        rows = load(name)
        counts, exact = evaluate(model, rows)
        report += report_table(title, rows, counts, exact)
    report += top_words(model)

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print("\n".join(report))
    print(f"model saved to {MODEL_FILE}")


if __name__ == "__main__":
    main()
