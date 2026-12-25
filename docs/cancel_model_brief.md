# Claude Code prompt note: cancellation model

The following prompt is quoted verbatim so it can be used in Claude Code to reproduce this stage.

> Train an XGBoost model on the clean subscriber table. Target is cancelled_at_renewal (0/1).
>
> Drop cancellation_survey_reason and cancelled_at_renewal from the features, and fix the tenure_months mismatch with signup_date first. Keep blanks as missing. Train on Aug and Sep snapshots, tune with Optuna on those months only, and test on Oct and Nov. Report validation AUC and held-out AUC with scikit-learn roc_auc_score. Return subscriber_id, a 0 to 1 risk score and the top three SHAP reasons for every row, and print the row count.
>
> Header for raw
>
> ```csv
> subscriber_id,snapshot_date,signup_date,country,plan_type,monthly_price,price_before_rise,tenure_months,days_since_last_listen,listening_minutes_30d,listening_minutes_31_60d,listening_minutes_61_90d,sessions_30d,active_days_30d,skip_rate_30d,playlists_created_90d,offline_downloads_30d,devices_used_30d,payment_method,payment_failures_90d,support_contacts_90d,price_rise_email_opened,next_renewal_date,cancelled_at_renewal,cancellation_survey_reason
> ```
>
> Header for processed
>
> ```csv
> subscriber_id,snapshot_date,signup_date,country,plan_type,monthly_price,price_before_rise,tenure_months,days_since_last_listen,listening_minutes_30d,listening_minutes_31_60d,listening_minutes_61_90d,sessions_30d,active_days_30d,skip_rate_30d,playlists_created_90d,offline_downloads_30d,devices_used_30d,payment_method,payment_failures_90d,support_contacts_90d,price_rise_email_opened,next_renewal_date,cancelled_at_renewal,cancel,cohort
> ```
>
> Use a new notebook for this stage, something like 02_cancel_model.ipynb, so it sits next to the cleaning notebook from last stage in the same repo. Put the Claude Code prompt in Docs and its outputs in reports then commit it with the model, scores and decision note. Update the README.md
