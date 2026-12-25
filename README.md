# Spotify Premium Price Rise Retention — data preparation

This folder contains the raw extract, a reproducible cleaning notebook with saved outputs, the cleaned CSV, the individual-column AUC ranking, and the original workflow prompt note.

## Repository contents

- `data/raw/`: original August–November 2026 subscriber activity and billing extract.
- `notebooks/01_clean_and_rank_premium_retention.ipynb`: executable cleaning workflow with outputs saved in the notebook.
- `data/processed/spotify_premium_retention_clean.csv`: cleaned dataset produced by the notebook.
- `reports/univariate_auc_ranking.csv`: one-column-at-a-time AUC results on the October/November holdout.
- `docs/retention_data_preparation_brief.md`: quoted prompt used to specify the workflow.

## Re-run

From the repository root, install the dependencies and open the notebook in Jupyter or VS Code:

```bash
python -m pip install -r requirements.txt
jupyter notebook
```

Run all cells in `notebooks/01_clean_and_rank_premium_retention.ipynb`. It reads the raw file from `data/raw/` and rewrites the clean CSV and AUC ranking.

## Cleaning rules

1. Define `cancel = 1` only when `cancelled_at_renewal == 1` and `cancellation_survey_reason` is non-empty.
2. Exclude rows with `cancelled_at_renewal == 1` and no survey reason.
3. Preserve missing `price_rise_email_opened` values as missing.
4. Recompute `tenure_months` as completed calendar months from signup to snapshot.
5. Tag August/September as `train`; October/November as `holdout`.
6. Remove `cancellation_survey_reason` from the clean dataset because it is post-cancellation information.

**Leakage warning:** `cancelled_at_renewal` is part of the target definition and must not be used as a prediction feature. The AUC table shows it as a diagnostic only. `cancellation_survey_reason` is also shown in the diagnostic ranking as a post-outcome leakage field, then removed from the clean dataset.

The November 1 prediction cohort is checked against the half-open look-ahead interval `[2026-11-01, 2026-12-01)`. The requested AUC ranking uses the combined October/November holdout.
