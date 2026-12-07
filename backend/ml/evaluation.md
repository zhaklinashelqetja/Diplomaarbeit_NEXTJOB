# Review model - evaluation

Trained on 07.12.2026 with 3000 generated Albanian reviews (`training_reviews.csv`).

## Test set: 65 reviews written separately, never used for training

| Category | Reviews | Precision | Recall | F1 |
|---|---|---|---|---|
| price_fair | 10 | 0.91 | 1.00 | 0.95 |
| overpriced | 8 | 0.88 | 0.88 | 0.88 |
| punctual | 7 | 0.88 | 1.00 | 0.93 |
| late | 8 | 0.89 | 1.00 | 0.94 |
| high_quality | 12 | 0.85 | 0.92 | 0.88 |
| poor_quality | 7 | 0.67 | 0.57 | 0.62 |
| fast_response | 10 | 1.00 | 1.00 | 1.00 |
| slow_response | 5 | 1.00 | 0.80 | 0.89 |
| friendly | 6 | 1.00 | 1.00 | 1.00 |
| rude | 7 | 1.00 | 1.00 | 1.00 |
| **all (micro)** | 80 | **0.90** | **0.93** | **0.91** |

Completely right (all categories of the review): 55 of 65 (85%)

## Seed reviews: the 100 reviews of the platform's test data (used while building the phrase bank, so optimistic)

| Category | Reviews | Precision | Recall | F1 |
|---|---|---|---|---|
| price_fair | 28 | 1.00 | 1.00 | 1.00 |
| overpriced | 9 | 1.00 | 1.00 | 1.00 |
| punctual | 34 | 1.00 | 1.00 | 1.00 |
| late | 4 | 1.00 | 1.00 | 1.00 |
| high_quality | 36 | 1.00 | 1.00 | 1.00 |
| poor_quality | 4 | 1.00 | 1.00 | 1.00 |
| fast_response | 34 | 1.00 | 1.00 | 1.00 |
| slow_response | 8 | 1.00 | 1.00 | 1.00 |
| friendly | 27 | 1.00 | 1.00 | 1.00 |
| rude | 5 | 1.00 | 1.00 | 1.00 |
| **all (micro)** | 189 | **1.00** | **1.00** | **1.00** |

Completely right (all categories of the review): 100 of 100 (100%)

## Strongest words per category

| Category | Words |
|---|---|
| price_fair | cmim, neg_i neg_shtrenjte, neg_shtrenjte, lire, cmim mire |
| overpriced | shtrenjte, shume shtrenjte, neg_i neg_lire, neg_lire, cmim fryre |
| punctual | perpikte, kohe, ne kohe, ne orar, orar |
| late | vonua, me, vonese, vonua shume, na la |
| high_quality | pune, pune shume, pune mire, cilesi larte, punoi me |
| poor_quality | pune keqe, be keq, puna be, doli shtrember, gjithcka doli |
| fast_response | shpejte, menjehere, neg_la pa, reagoi, reagoi menjehere |
| slow_response | pergjigj shume, shume vone, neg_reagoi, neg_reagoi neg_fare, nuk neg_reagoi |
| friendly | njeri, njeri shume, shume sjellshem, sjellshem, miqesor |
| rude | pasjellshem, shume vrazhde, vrazhde, ashper, foli ashper |
