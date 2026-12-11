# Pair A - Configuration table (Step 1)

## Deliverables

- Table of 15:30: [configuration-table.csv](../configuration-table.csv), with the 6 x 20 decisions behind it in [configuration-decisions.csv](../configuration-decisions.csv).
- Script that computes the table: [build_table.py](../build_table.py).
- Dated price lines: [day-prices.csv](../day-prices.csv) (Groq Developer, 2026-12-02, console.groq.com/docs/models).
- One call computed by hand (gpt-oss-120b C01 = 0.00028225 USD) and the conventions A1 to A7: [td3/README.md](../README.md).

## Command, from the repository root

```bash
python td3/build_table.py
```

## Cross-review

Pair C recomputes one cost line of pair A: [review-C.md](../review-C.md).
