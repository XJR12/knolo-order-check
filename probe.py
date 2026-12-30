#!/usr/bin/env python3
"""Classify fictional order rows using only the Python standard library."""

import csv
import io
import json
import sys


FIXED_CSV = """row_id,order_id,amount_cents
1,"002",1000
2,"002",1000
3,"01",2000
4," 01 ",3000
5,"1",2000
6," ",4000
"""

FIXED_EXPECTED = {
    "accepted": [1, 5],
    "duplicate": [2],
    "missing": [6],
    "conflict": [3, 4],
}


def classify(stream):
    """Return the classification JSON object for a CSV text stream."""
    reader = csv.DictReader(stream)
    if reader.fieldnames is None:
        raise ValueError("CSV header is missing")

    required = ("row_id", "order_id", "amount_cents")
    absent = [name for name in required if name not in reader.fieldnames]
    if absent:
        raise ValueError("CSV is missing required column(s): " + ", ".join(absent))

    # The reported row number is the one-based data-row position, not the
    # value stored in the row_id column.
    groups = {}
    categories = {}

    for row_no, row in enumerate(reader, start=1):
        raw_order_id = row.get("order_id")
        # Only leading and trailing ASCII space (U+0020) is removed.
        order_id = (raw_order_id or "").strip(" ")
        if order_id == "":
            categories[row_no] = "missing"
            continue

        raw_amount = row.get("amount_cents")
        try:
            amount = int(raw_amount)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"row {row_no}: amount_cents must be a non-negative integer"
            ) from exc
        if amount < 0:
            raise ValueError(
                f"row {row_no}: amount_cents must be a non-negative integer"
            )

        groups.setdefault(order_id, []).append((row_no, amount))

    for entries in groups.values():
        amounts = {amount for _, amount in entries}
        if len(amounts) > 1:
            # The whole group conflicts, including its first row.
            for row_no, _ in entries:
                categories[row_no] = "conflict"
        else:
            categories[entries[0][0]] = "accepted"
            for row_no, _ in entries[1:]:
                categories[row_no] = "duplicate"

    result = {
        "accepted": [],
        "duplicate": [],
        "missing": [],
        "conflict": [],
    }
    for row_no in sorted(categories):
        result[categories[row_no]].append(row_no)
    return result


def main(argv):
    if len(argv) == 1:
        result = classify(io.StringIO(FIXED_CSV, newline=""))
        if result != FIXED_EXPECTED:
            raise RuntimeError(
                "fixed-input self-test failed: "
                + json.dumps(result, ensure_ascii=False)
            )
    else:
        with open(argv[1], "r", encoding="utf-8-sig", newline="") as stream:
            result = classify(stream)

    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))