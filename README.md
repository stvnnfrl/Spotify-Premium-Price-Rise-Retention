# Spotify Premium Price Rise Retention

This repository contains the raw extract, the cleaning workflow and the cancellation model for the August–November 2026 subscriber snapshots.

## Repository contents

- `data/raw/`: original August–November 2026 subscriber activity and billing extract.
- `data/processed/spotify_premium_retention_clean.csv`: cleaned dataset produced by notebook 01.
- `notebooks/01_clean_and_rank_premium_retention.ipynb`: cleaning workflow and single-column AUC ranking.
- `notebooks/02_cancel_model.ipynb`: XGBoost cancellation model, Optuna tuning, scores and SHAP reasons.
- `models/xgb_cancel.json`: fitted model. `models/xgb_cancel_features.json`: feature order and category levels.
- `notebooks/03_offer_list.ipynb`: offer list and gain.
- `reports/offer_list.csv`: ten-column import file.
- `reports/cancel_model_scores.csv`: risk scores and reasons used by notebook 03.
- `reports/offer_list_report.md`: gain and spec checks.
- `reports/univariate_auc_ranking.csv`: one-column-at-a-time AUC results.
- `reports/cancel_model_decision_note.md`: results, recommendation and limits.
- `reports/cancel_model_metrics.json`: validation and held-out AUC, parameters.
- `docs/retention_data_preparation_brief.md`: prompt for the cleaning stage.
- `docs/cancel_model_brief.md`: prompt for the modeling stage.

## Re-run

From the repository root:

```bash
python -m pip install -r requirements.txt
jupyter notebook
```

Run notebooks 01, 02 and 03 in that order. Notebook 01 rewrites the clean CSV and AUC ranking; notebook 02 writes the model, metrics, decision note and `reports/cancel_model_scores.csv`. Notebook 03 writes the offer list and report.

## Cleaning rules

1. Define `cancel = 1` only when `cancelled_at_renewal == 1` and `cancellation_survey_reason` is non-empty.
2. Exclude rows with `cancelled_at_renewal == 1` and no survey reason.
3. Preserve missing `price_rise_email_opened` values as missing.
4. Recompute `tenure_months` as completed calendar months from signup to snapshot.
5. Tag August/September as `train`; October/November as `holdout`.
6. Remove `cancellation_survey_reason` from the clean dataset because it is post-cancellation information.

## Model

- Target: `cancelled_at_renewal` on the clean table, where it equals `cancel`.
- Not used as features: `cancelled_at_renewal`, `cancel`, `cancellation_survey_reason`, `cohort`, `subscriber_id`, `snapshot_date`, `signup_date`, `next_renewal_date`.
- Tuning: Optuna with 5-fold cross-validation on August/September only.
- Test: October/November.
- Scores: August/September rows are scored out-of-fold; October/November rows by the final model.
- SHAP reasons: the three largest effects by absolute value, marked as raising or lowering risk (log-odds).

**Leakage warning:** `cancel` is an exact copy of the target in the clean table and `cancelled_at_renewal` is the target. Neither may be used as a feature.

## Offer list Generation

- Sample population: 4,911 unique subscribers across the August–November 2026 snapshots, ranked by predicted cancellation risk.
- Offer: HALF_PRICE_3M, with a simulated discount allocation of $18 per subscriber.
- Evaluation: Top-500 gain analysis by snapshot and across the combined population, measuring actual cancellations captured against random selection.
- Sample limitation: The dataset contains fewer than the requested 5,000 subscribers. The sample offer list therefore contains 4,911 rows, with a total allocated budget of $88,398.
- Production requirement: Use November 1 predictions from the full 200,000-subscriber base to generate the required 5,000-row offer list.