# Which rows paid for this total?

A six-row order export contains a late correction, a duplicate, a blank order ID and two IDs that become identical if parsed as numbers. Ask the pack for **R6 settlement**. It should retrieve the note that keeps rows 1 and 5 for 3000 cents. Ask for **identity trap** to see how an apparently correct total of 300 cents can conceal the wrong order row.

## Check the decisions first

Run `python -B check.py` with Python 3.10+ and SQLite 3.25+. No pip packages are needed. The Python classifier reads CSV in row order. The SQL query uses row numbers and a window over each normalized key. The test inserts the database rows in reverse order. It compares all four statuses, including the rows excluded from revenue. The two examples, eight boundary cases and a bounded enumeration of 585 batches make 595 checks. Only use the fixture schema with sequential row IDs, text keys and nonnegative integer cents. Distinct line items under one order number require a different policy.

## Check the retrieval

The included `evidence/` directory holds a V5 image, reader policy, two portable bundles, and the output of receipt verification and citation. With Node 24 and the locked packages available, run these commands from the project directory. The first command needs npm registry access on a fresh machine. No upload or registry login is required.

```sh
npm ci --ignore-scripts --no-audit --no-fund
node node_modules/@knolo/cli/bin/knolo.mjs receipt verify evidence/settlement.json --pack evidence/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt cite evidence/settlement.json --pack evidence/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt verify evidence/identity.json --pack evidence/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt cite evidence/identity.json --pack evidence/skills.v5
python -B demo.py . fresh-run
```

Use a new destination for each run. The demo initializes a separate home, builds from the two notes only, mounts the pinned local image, calls knolo_search over stdio, checks for the expected amount in the top result, exports both receipts and validates their citations. The evidence records a query against a specific image. Only the independent row checks exercise the arithmetic. Neither covers a live accounting system.

## Image pin

- SHA-256 `4c8e94c6f6d842a4ba2482322d1abed9dbd477b25b0ada92b0fe2a72a63651e0`
- stateRoot `sha256-629ab016194ba2b93538dee9055d9361b84eea31f75d54d20f403ac0d78da7b9`

The inputs are synthetic. AI tools helped write the notes, code and tests. Prepared for Knolo Challenge #294, lane 3. Released under the [Apache License 2.0](LICENSE).
