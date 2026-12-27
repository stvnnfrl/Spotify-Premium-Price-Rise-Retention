# Offer list report

## Sample limitations

- Available subscribers: 4,911

- Original production requirement: 5,000

- Sample uses unique subscribers across August-November snapshots.

- Production requires November 1 predictions from the full 200,000-subscriber base.

- Sample discount budget: $88,398.00

- Production discount budget: $90,000.00

## Top 500 gain analysis

| group | requested_n | pool | contacted | all_cancellers | cancellers_caught | random_catch | lift |
|---|---|---|---|---|---|---|---|
| 2026-08-01 | 500 | 1261 | 500 | 20 | 11 | 7.9 | 1.39 |
| 2026-09-01 | 500 | 1225 | 500 | 212 | 151 | 86.5 | 1.75 |
| 2026-10-01 | 500 | 1204 | 500 | 210 | 147 | 87.2 | 1.69 |
| 2026-11-01 | 500 | 1221 | 500 | 233 | 160 | 95.4 | 1.68 |
| All snapshots | 500 | 4911 | 500 | 675 | 158 | 68.7 | 2.3 |

## Spec rules checked

- Expected file name
- Ten columns in exact required order
- All available subscribers included
- Subscriber IDs are unique
- Subscriber IDs match required format
- Subscriber IDs are within required range
- All subscribers exist in clean data
- Risk ranks run consecutively
- Subscribers are ranked by score and ID
- Scores are between 0 and 1
- Scores have four decimal places
- Cancellation scores match source scores
- Reasons use approved feature names
- Three reasons are distinct
- Plan types are approved
- Countries are approved
- Plan types match source data
- Countries match source data
- Offer code is correct
- Discount is exactly 18.00
- Sample budget is correct
- No blank cells
- UTF-8 encoding
- No UTF-8 BOM
- Consistent line endings
- Correct number of fields per line
- No unnecessary quotation marks

## Not checked

- Whether the actual campaign importer accepts this sample-sized file
- Whether Marcus Holt has completed the required zero-leaked-columns sign-off
