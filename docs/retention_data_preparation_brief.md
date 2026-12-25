# Claude Code prompt note

The following prompt is quoted verbatim so it can be used in Claude Code to reproduce the requested workflow. This note records the task specification.

> I'm in a Jupyter Notebook in the folder spotify-premium-price-rise-retention. Load the Premium Subscriber Activity & Billing Extract (Aug-Nov 2026 Snapshots).csv with pandas. Prediction date is 2026-11-01, look-ahead window is 2026-11-01 to 2026-12-01. Label cancel = 1 only where cancelled_at_renewal is 1 and cancellation_survey_reason has text. Exclude cancelled_at_renewal = 1 rows with no reason (payment-failure lapses). Keep blank price_rise_email_opened as missing, not 0, and recompute tenure_months from signup_date and snapshot_date. Tag Aug and Sep snapshots train and Oct and Nov holdout. Rank each column on its own by AUC against the label, show me the ranking, then drop the column that is only filled after cancelling. Save the clean table as a CSV and show the output.

