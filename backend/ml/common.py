"""Shared by training and the API: the 10 categories and the text cleaning.

The 10 categories are 5 topics, each said either good or bad. The model
answers one question per topic: is it mentioned, and if yes, good or bad?
So one review can never be "punctual" and "late" at the same time.
"""
import re
import unicodedata

# topic -> (category when good, category when bad)
TOPICS = {
    "price":       ("price_fair",    "overpriced"),
    "punctuality": ("punctual",      "late"),
    "quality":     ("high_quality",  "poor_quality"),
    "response":    ("fast_response", "slow_response"),
    "manner":      ("friendly",      "rude"),
}
POSITIVE = {good for good, _ in TOPICS.values()}
NEGATIVE = {bad for _, bad in TOPICS.values()}

# Words after a negation get the prefix "neg_", so "nuk u vonua" (was not
# late) and "u vonua" (was late) look different to the model.
# Classic method from Pang, Lee & Vaithyanathan (2002). Here the effect
# stops at punctuation, at "por"/"dhe"/"sepse" or after 4 words.
NEGATIONS = {"nuk", "s", "jo", "as", "mos", "pa"}
SCOPE_END = {"por", "dhe", "sepse"}
SCOPE_WORDS = 4


def clean(text):
    """Lowercase, ë->e and ç->c (many people type without them),
    "shumeee" -> "shume", then mark negated words."""
    text = unicodedata.normalize("NFC", text or "").lower()
    text = text.replace("ë", "e").replace("ç", "c")
    text = re.sub(r"(.)\1{2,}", r"\1", text)
    out, left = [], 0
    for tok in re.findall(r"[a-z0-9]+|[.,!?;:]", text):
        if not tok[0].isalnum() or tok in SCOPE_END:
            left = 0
            if tok in SCOPE_END:
                out.append(tok)
        elif tok in NEGATIONS:
            out.append(tok)
            left = SCOPE_WORDS
        elif left:
            out.append("neg_" + tok)
            left -= 1
        else:
            out.append(tok)
    return " ".join(out)


def predict(model, texts):
    """Run the trained model. For each text: the categories found,
    e.g. [{"category": "late", "polarity": "negative", "score": 0.91}],
    best first. score = probability the model gives its answer."""
    probas = model.predict_proba([clean(t) for t in texts])  # one table per topic
    estimators = model.named_steps["clf"].estimators_
    found = [[] for _ in texts]
    for (good, bad), est, table in zip(TOPICS.values(), estimators, probas):
        classes = list(est.classes_)                       # ["bad", "good", "none"]
        for i, row in enumerate(table):
            answer = classes[row.argmax()]
            if answer != "none":
                found[i].append({
                    "category": good if answer == "good" else bad,
                    "polarity": "positive" if answer == "good" else "negative",
                    "score": round(float(row.max()), 4),
                })
    for cats in found:
        cats.sort(key=lambda c: c["score"], reverse=True)
    return found
