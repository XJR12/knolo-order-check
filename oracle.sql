-- oracle.sql  (SQLite, window functions required -> SQLite >= 3.25)
-- Input : orders(row_id INTEGER PRIMARY KEY, order_id TEXT, amount_cents INTEGER)
-- Rules :
--   * key: trim leading/trailing ASCII spaces (0x20) only; keep leading zeros;
--          case-sensitive (BINARY collation); NULL or empty key -> 'missing'
--   * same key, all amounts equal -> first row (smallest row_id) 'accepted', others 'duplicate'
--   * same key, more than one distinct amount -> every row in the group 'conflict'
-- Output: row_id, status, ordered by row_id (one row per input row).
WITH norm AS (
    SELECT
        row_id,
        amount_cents,
        trim(COALESCE(order_id, ''), ' ') AS order_key
    FROM orders
),
stats AS (
    SELECT
        row_id,
        order_key,
        ROW_NUMBER() OVER (PARTITION BY order_key COLLATE BINARY ORDER BY row_id) AS rn,
        MIN(amount_cents) OVER (PARTITION BY order_key COLLATE BINARY) AS min_amt,
        MAX(amount_cents) OVER (PARTITION BY order_key COLLATE BINARY) AS max_amt
    FROM norm
)
SELECT
    row_id,
    CASE
        WHEN order_key = ''          THEN 'missing'
        WHEN min_amt <> max_amt      THEN 'conflict'
        WHEN rn = 1                  THEN 'accepted'
        ELSE 'duplicate'
    END AS status
FROM stats
ORDER BY row_id;