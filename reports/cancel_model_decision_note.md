# Cancellation Model: Decision Note

## Decision

Use the score to rank who to contact first, as a pilot with a randomly held-back control group.

Rule applied:
- Below 0.60 held-out AUC: do not use.
- Less than 0.02 improvement: prefer the simple rule.
- Otherwise: pilot with a control group.

These thresholds are judgment calls.

## Results

- Validation AUC (Aug-Sep, 5-fold): 0.8381
- Held-out AUC (Oct-Nov): 0.7196
  - October: 0.7164
  - November: 0.7233
- Best individual feature: `days_since_last_listen`
  - Individual held-out AUC: 0.6526
- Top 10% cancellation rate: 29.6%
- Overall cancellation rate: 18.3%
- Share of cancellers captured by top 10%: 16.3%
- Average held-out score: 16.4%

## Five Most Important Features

- `price_rise_email_opened`: 0.538 mean absolute SHAP (log-odds)
- `listening_minutes_30d`: 0.278 mean absolute SHAP (log-odds)
- `days_since_last_listen`: 0.269 mean absolute SHAP (log-odds)
- `active_days_30d`: 0.116 mean absolute SHAP (log-odds)
- `sessions_30d`: 0.091 mean absolute SHAP (log-odds)

## Limitations

- August has far fewer cancellations than September
  (1.6% vs. 17.3%).
  It has no price-rise email values and shows the old price.
  Half the training data is therefore unlike the test months.
  A blank email flag effectively marks August.

- Scores are for ranking. Check the average score against
  the actual cancellation rate before interpreting them
  as probabilities.

- SHAP explanations describe what influenced the model's
  score, not why someone cancels or what would retain them.

- The model does not establish whether an offer changes
  cancellation outcomes. That requires a control group.

- Payment-failure lapses are excluded. This model covers
  cancellations with a survey reason only.

- October and November outcomes should be evaluated only once.
  Changing features or parameters after seeing them makes
  the held-out AUC optimistic.
