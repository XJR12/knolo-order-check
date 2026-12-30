# Reconcile a batch before counting revenue

This is a synthetic tutorial. It applies only where one order ID denotes a single order with one authoritative amount in integer cents. Stop if different amounts can be line items, installments or authorized corrections.

## Review policy

Keep row numbers in input order. Treat an order ID as case-sensitive text. Remove only surrounding ASCII spaces. Preserve leading zeros. A blank key belongs in missing. Collect every amount for each remaining key before choosing a row. If amounts disagree, move the whole key to conflict, even if the first two copies agreed. Otherwise accept the first row and mark all later occurrences duplicate. Sum accepted rows only. Keep a row-level reason for everything else.

## Batch R6

The columns are row number, quoted order ID and amount in cents.

1. "002", 1000
2. "002", 1000
3. "01", 2000
4. " 01 ", 3000
5. "1", 2000
6. " ", 4000

R6 settlement: accepted rows 1 and 5 total 3000 cents. Row 2 is duplicate. Rows 3 and 4 conflict after trimming. Row 6 is missing. Converting the IDs to numbers incorrectly pulls row 5 into the conflict and loses 2000 cents. Check the decision with the included Python and SQLite implementations. Query receipts identify the retrieved source, while these separate checks verify the arithmetic.
