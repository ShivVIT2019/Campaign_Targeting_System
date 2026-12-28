# Campaign Targeting — Ground-Truth Evaluation

## Headline

On a held-out 2,466-session split, contacting only the 26% of sessions the model scored 0.50 or above reached real buyers 45% of the time, against 15.5% for random contact of the same 652 sessions. Real lift: 2.93x.

## Provenance

- Dataset: UCI Online Shoppers Intention (ml/data/online_shoppers_intention.csv, 12,330 rows, 15.47% base conversion rate)
- Split: train_test_split(X, y, test_size=0.2, random_state=42, stratify=y) -> 2,466 held-out sessions, 382 real buyers (15.49%)
- Model: backend/model.joblib (sklearn 1.6.1 Pipeline, dict with keys model, num_cols, cat_cols, base_rate)
- Threshold: predict_proba >= 0.50
- Random arm seed: numpy.random.RandomState(42)

## Result

| Arm                               | Contacted | Real buyers | Precision |
|-----------------------------------|-----------|-------------|-----------|
| ML (top 26% by model score)       | 652       | 296         | 45.4%     |
| Random (same 652-size sample)     | 652       | 101         | 15.5%     |

Lift ratio: 45.4% / 15.5% = 2.93x

## Note on /simulate-ab-test-synthetic

The API endpoint /simulate-ab-test-synthetic runs a self-consistency check: it treats the model's own predicted probabilities as the truth signal. It is useful for visualizing contact-size vs expected-conversion curves on a user-uploaded CSV where no labels are present, but it does not measure real lift. The 2.93x figure above is the one to cite externally.

## Reproduce

See eval_real_lift.py in the repo root. Run it from the project root with the trained model and the UCI CSV in place.
