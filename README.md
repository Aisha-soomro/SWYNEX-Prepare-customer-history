# SWYNEX Task 01: Prepare customer history

**All data is synthetic practice data.** No real customer records.

## Files
| File | Role |
|---|---|
| practice-data.csv | Original input (unchanged) |
| data-dictionary.csv | Field descriptions (supplied) |
| prepare.py | Validate, split, encode |
| clean-data.csv | Output: clean table (160 rows) |
| train.csv / test.csv | Output: 120 / 40 rows |
| run_tests.py | Validation cases |
| validation-results.csv | Expected vs observed |
| run-log.txt, test-log.txt, test-results.png | Evidence |

## Setup and run
Python 3 (tested on 3.13), no extra packages. From this folder:

    python prepare.py
    python run_tests.py

## Workflow
practice-data.csv -> check header, missing values and rules -> split by customer_id -> learn contract categories from train -> one-hot encode -> clean-data.csv, train.csv, test.csv

## Inspection results
- 160 rows, 6 fields, 0 missing values, 0 exact duplicates.
- No values were imputed, removed or changed. The changes are: `contract` became three 0/1 columns and a `split` column was added.

## Split plan
- Grouped by `customer_id` (only 8 unique IDs, each repeated), so no ID appears in both sets.
- 6 IDs train, 2 IDs test, shuffle seed 42 (75/25).
- Churn rate: train 19.2% (23/120), test 22.5% (9/40).
- For later modelling: use GroupKFold inside train for tuning; use test only once.

## Leakage controls
- Split happens before encoding; categories come from train only.
- Model inputs are tenure_months, monthly_charge, tickets and the contract columns. Do not use `customer_id` or `split` as features; `churn` is the target only.
- Any future scaling or imputation must be fitted on train only.

## Assumptions
- Allowed contracts: Monthly, Quarterly, Annual. churn is 0 or 1.
- tenure_months, monthly_charge and tickets are non-negative whole numbers.
- Rows with the same customer_id belong to the same customer.

## Limitations
- Rows of one ID have inconsistent tenure and contract values and no date column, so true history order cannot be reconstructed.
- A time-based split is not possible without dates.
- Only 8 groups (2 in test), so evaluation will be unstable and the split is not stratified.
- Units of monthly_charge are not specified.
