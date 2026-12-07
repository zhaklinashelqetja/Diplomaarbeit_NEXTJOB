# NextJob - Review analysis (Data-Science module)

Finds out what an Albanian review talks about. There are 10 categories,
5 good and 5 bad, one pair per topic:

| Topic       | Good           | Bad            |
|-------------|----------------|----------------|
| price       | price_fair     | overpriced     |
| punctuality | punctual       | late           |
| quality     | high_quality   | poor_quality   |
| response    | fast_response  | slow_response  |
| manner      | friendly       | rude           |

Every new review is analyzed automatically right after it is saved
(`POST /api/problems/<id>/review`). If the analysis fails, the review is
still saved and `POST /api/analysis/run` analyzes it later.

## How it works

```
"S'ishte i shtrenjtë, por u vonua."
   │  clean():  lowercase, ë→e, ç→c, words after "nuk/s'/jo/as/pa" get "neg_"
   ▼
"s neg_ishte neg_i neg_shtrenjte por u vonua"
   │  TF-IDF: words + word pairs   ("neg_shtrenjte", "u vonua")
   │        + 2-5 letter pieces    ("vonu", "vones" → also catches "vonoi", "vonesë", typos)
   ▼
5 logistic regressions, one per topic, each answers  none / good / bad
   ▼
price: good → price_fair      punctuality: bad → late      (others: none)
```

- **One model, 5 questions.** Each topic can only be good, bad or not
  mentioned, so a review can never be "punctual" and "late" at once.
- **Overall sentiment** is not a second model. It follows from the
  categories: only good → positive, only bad → negative, both → mixed.
  Nothing found (e.g. "Faleminderit!") → the stars decide (4-5 positive,
  1-2 negative, 3 neutral).
- **Negation:** the "neg_" marking is the method of Pang, Lee &
  Vaithyanathan (2002). Without it the model got 4 of 14 negated test
  sentences right, with it 12 of 14.
- **German reviews** are analyzed through their Albanian translation
  (`review_text_translations.sq`) when there is one.
- **Fake reviews** (`reviews.is_flagged`) stay out of strengths,
  weaknesses and the admin statistics.

## Files

```
ml/
  common.py              the 10 categories, clean(), predict(): used by training AND the API
  generate_data.py       Albanian phrase bank -> training_reviews.csv (3000 reviews)
  train_model.py         trains, tests, writes models/review_model.joblib + evaluation.md
  analyzer.py            analyze_review(text, rating) for the API
  batch_analyze.py       same as POST /api/analysis/run, from the command line
  training_reviews.csv   generated training data
  test_reviews.csv       65 reviews written separately, never used for training
  seed_reviews.csv       the 100 seed reviews with their labels
  evaluation.md          results per category (for the documentation)
  models/review_model.joblib
routes/analysis_routes.py          /api/analysis/*
database/02_review_analysis.sql    2 tables + 3 views
```

## Results

See `evaluation.md`: precision, recall and F1 per category on the test set
and on the seed reviews, plus the strongest words per category
(why the model decides what it decides).

The seed number is too optimistic: the seed reviews were used while
building the phrase bank. The test set number is the honest one.

## Retraining

From `backend/`:

```bash
python3 -m ml.generate_data    # after changing the phrase bank
python3 -m ml.train_model      # prints the results, writes evaluation.md
```

Then raise `MODEL_VERSION` in `analyzer.py`, restart the API and call
`POST /api/analysis/run`: it re-analyzes every review with an older result.

The model must be trained with the scikit-learn version in
`requirements.txt` (1.8.0), the same one the server runs.

## Known limits (for the documentation)

- The training reviews are generated from a phrase bank, and the test
  reviews were written by the same people. Real customers will write in
  ways neither file has, so the real accuracy will be lower. Best next
  step: label real reviews as they come in and add them to the training data.
- Describing a defect without judging it ("bojleri prapë pikon",
  "kondicioneri nuk ftoh") is often missed: the model learned how people
  judge work, not every way a device can break.
- The word "punë" leans towards high_quality, so a short negative sentence
  about the work can be read as positive.
- Comparisons ("shtrenjtë krahasuar me të tjerët") can confuse the model.
- The negation rule is simple: it covers the next 4 words and stops at
  punctuation, "por", "dhe" and "sepse".
