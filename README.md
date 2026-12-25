# Spotify Premium Price Rise Retention

This repository contains the raw extract, the cleaning workflow and the cancellation model for the August–November 2026 subscriber snapshots.

## Repository contents

- `data/raw/`: original August–November 2026 subscriber activity and billing extract.
- `data/processed/spotify_premium_retention_clean.csv`: cleaned dataset produced by notebook 01.
- `notebooks/01_clean_and_rank_premium_retention.ipynb`: cleaning workflow and single-column AUC ranking.
- `notebooks/02_cancel_model.ipynb`: XGBoost cancellation model, Optuna tuning, scores and SHAP reasons.
- `models/xgb_cancel.json`: fitted model. `models/xgb_cancel_features.json`: feature order and category levels.
- `reports/univariate_auc_ranking.csv`: one-column-at-a-time AUC results.
- `reports/cancel_model_decision_note.md`: results, recommendation and limits.
- `docs/retention_data_preparation_brief.md`: prompt for the cleaning stage.
- `docs/cancel_model_brief.md`: prompt for the modeling stage.

## Re-run

From the repository root:

```bash
python -m pip install -r requirements.txt
jupyter notebook
```

Run notebook 01, then notebook 02. Notebook 01 rewrites the clean CSV and AUC ranking; notebook 02 writes the model, metrics and decision note; scores are kept in the `scores` table inside the notebook.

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
