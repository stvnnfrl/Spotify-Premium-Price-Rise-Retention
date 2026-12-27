# Claude Code prompt note: offer list

Use this prompt in Claude Code to rebuild the offer list. The reject rules are the ones checked in notebook 03; compare them with the import spec before a real upload.

> I'm in the folder spotify-premium-price-rise-retention. Write notebooks/03_offer_list.ipynb, which builds reports/offer_list.csv.
>
> **Inputs.** reports/cancel_model_scores.csv (temporary, written by notebooks/02_cancel_model.ipynb: subscriber_id, snapshot_date, risk_score, reason_1 to reason_3 as bare feature names) and data/processed/spotify_premium_retention_clean.csv (plan_type, country, cancel). Join on subscriber_id and snapshot_date, one to one. Stop if the score file is missing, a score has no match, or a subscriber appears twice.
>
> **Population.** Use every scored row from all four snapshots, 2026-08-01 to 2026-11-01. Request 5,000, keep every row available, and report the shortfall. Sort by risk_score descending, then subscriber_id ascending. Never use cancel to choose or order rows.
>
> **Columns, in this order:**
> subscriber_id,risk_rank,cancel_risk_score,reason_1,reason_2,reason_3,plan_type,country,offer_code,discount_spend_usd
>
> offer_code is HALF_PRICE_3M and discount_spend_usd is 18.00 on every row. The production budget is $90,000 (5,000 x $18).
>
> **Format.** File name offer_list.csv, UTF-8 without BOM, comma separated, LF line endings, no quotation marks, no blank or null cells. cancel_risk_score has four decimals. risk_rank runs 1 to N.
>
> **Reject the file if any of these fail:**
> - Exact column names and order, and ten fields on every line.
> - Row count equals the number of rows available.
> - subscriber_id is unique, matches SUB- plus six digits, is between 100001 and 300000, and exists in the clean table.
> - Ranks are consecutive and follow the sort order.
> - Scores are between 0 and 1 and match the score file to four decimals.
> - The three reasons are distinct and each is one of: days_since_last_listen, listening_minutes_30d, listening_minutes_31_60d, listening_minutes_61_90d, sessions_30d, active_days_30d, skip_rate_30d, playlists_created_90d, offline_downloads_30d, devices_used_30d, tenure_months, monthly_price, price_before_rise, payment_failures_90d, support_contacts_90d, price_rise_email_opened, plan_type, country, payment_method.
> - plan_type is Individual, Duo, Family or Student; country is US, UK, Germany, Brazil or Sweden; both match the clean table.
> - offer_code and discount_spend_usd are exactly as above, and total spend is 18 x rows.
>
> **Gain.** For each snapshot date and for all snapshots together, take the top 500 by score within that group and report pool size, all cancellers, cancellers caught (cancel = 1), random catch (all cancellers x contacted / pool) and lift (caught / random catch).
>
> **Report.** Write reports/offer_list_report.md with the sample limitations (the sample uses August to November; production needs November 1 predictions for the full 200,000-subscriber base), the gain table, the rules checked and the rules not checked: whether the campaign importer accepts a sample-sized file, and whether Marcus Holt has signed off on zero leaked columns. Keep reports/cancel_model_scores.csv.
