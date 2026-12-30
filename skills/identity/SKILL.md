# Identity trap in aggregate reports

A three-line example with integer cents:

1. Order A, 100
2. Order A, 100
3. Order B, 200

Keep the first occurrence of an identical order. The correct accepted row IDs are 1 and 3. Keeping the last occurrence produces 2 and 3. Both reports show two orders and 300 cents. A successful aggregate comparison conceals the wrong source row. Compare accepted row IDs and the disposition of each other row. If repeated IDs denote items in a basket, this example does not apply.
