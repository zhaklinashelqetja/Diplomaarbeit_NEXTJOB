"""
analyzer.py - review analysis for the NextJob API.

    from ml.analyzer import analyze_review
    analyze_review("Erdhi në kohë, por çmimi ishte i kripur.", rating=3)
    -> {"sentiment": "mixed", "sentiment_confidence": 0.9,
        "categories": [{"category": "punctual",   "polarity": "positive", "score": 0.95},
                       {"category": "overpriced", "polarity": "negative", "score": 0.85}],
        "model_version": "2.0"}

The overall sentiment is not a second model, it follows from the categories:
only positive ones -> positive, only negative -> negative, both -> mixed.
If the text mentions none of the 10 categories ("Faleminderit!"), the stars
decide: 4-5 positive, 1-2 negative, 3 neutral (no stars: neutral).
sentiment_confidence = average score of the categories found
(0 = nothing found in the text, sentiment came from the stars).

The model is loaded once when the API starts, not on every request.
"""
import os

import joblib

from ml.common import predict

MODEL_VERSION = "2.0"   # raise after retraining -> /api/analysis/run redoes old results
_model = joblib.load(os.path.join(os.path.dirname(__file__), "models",
                                  "review_model.joblib"))


def overall_sentiment(categories, rating=None):
    positive = any(c["polarity"] == "positive" for c in categories)
    negative = any(c["polarity"] == "negative" for c in categories)
    if positive and negative:
        return "mixed"
    if positive:
        return "positive"
    if negative:
        return "negative"
    if rating is None or rating == 3:
        return "neutral"
    return "positive" if rating >= 4 else "negative"


def analyze_review(text, rating=None):
    categories = predict(_model, [text])[0] if (text or "").strip() else []
    scores = [c["score"] for c in categories]
    return {
        "sentiment": overall_sentiment(categories, rating),
        "sentiment_confidence": round(sum(scores) / len(scores), 4) if scores else 0.0,
        "categories": categories,
        "model_version": MODEL_VERSION,
    }


if __name__ == "__main__":   # quick manual test:  python3 -m ml.analyzer
    import json
    for text, stars in [("Erdhi fiks në orë dhe punoi shumë pastër.", 5),
                        ("Vonoi dy orë dhe çmimi ishte i kripur.", 2),
                        ("Nuk ishte i shtrenjtë, por foli ashpër.", 3),
                        ("Faleminderit!", 5)]:
        print(text, json.dumps(analyze_review(text, stars), ensure_ascii=False))
