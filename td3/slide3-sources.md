# Step 6 - Evidence for every figure on slide 3

Commands are run from the repository root. `decide.py` reads the two tables produced by `build_table.py`, so run `python td3/build_table.py` first.

| # | Figure on slide 3 | Value | Evidence (file + command) | Inputs (trace lines, dated price line) |
|---|---|---|---|---|
| 1 | Cost of an error E | 50 USD | `td3/decision.md`, section "Use case" (written assumption) | none: assumption, not a measurement |
| 2 | Cost of an abstention A | 10 USD | `td3/decision.md`, section "Use case" (written assumption) | none: assumption |
| 3 | TD 2 routing rule: right / wrong / none | 20 / 0 / 0 of 20 | `td3/configuration-decisions.csv`, rows `TD 2 routing rule` (detail column shows family, route, check); `python td3/build_table.py` | `traces-A-run2.csv` gpt-oss-120b C01-C20 (route chosen by `choose()` for every family); `reference-td1.csv` |
| 4 | TD 2 routing rule calls per question | 0.00039738 USD | `td3/configuration-table.csv`, line `TD 2 routing rule`, column `api_equivalent_per_question_usd` = 0.00794760 / 20 | 24 attempts: 20 answered in `traces-A-run2.csv` + 4 TLS failures in `traces-A.csv` (cost 0); `td3/day-prices.csv` line gpt-oss-120b 0.33/0.71, dated 2026-12-02 |
| 5 | TD 2 routing rule total per question | 0.000397 USD | `td3/decide-output.txt`; `python td3/decide.py` | figure 4 + 0/20 x 50 + 0/20 x 10 |
| 6 | gpt-oss-120b alone: right / wrong / none | 20 / 0 / 0 of 20 | `td3/configuration-decisions.csv`, rows `gpt-oss-120b alone` | `traces-A-run2.csv` C01-C20 (last attempt in time) |
| 7 | gpt-oss-120b alone calls per question | 0.00039738 USD | `td3/configuration-table.csv`, line `gpt-oss-120b alone` (0.00794760 / 20) | 20 answered lines `traces-A-run2.csv` + 4 TLS failures `traces-A.csv` (cost 0); price line gpt-oss-120b 0.33/0.71, 2026-12-02 |
| 8 | gpt-oss-120b alone total per question | 0.000397 USD | `td3/decide-output.txt` | figure 7 + 0 |
| 9 | Day quorum: right / wrong / none | 19 / 0 / 1 of 20 | `td3/configuration-decisions.csv`, rows `day quorum 2-of-3` (C18: consensus=False) | `traces-A-run2.csv`, `traces-B.csv`, `td3/traces-day-model.csv` (replay) |
| 10 | Day quorum calls per question | N/A (coverage 39/59) | `td3/configuration-table.csv`, line `day quorum 2-of-3`, columns `coverage`, `api_equivalent_usd` | 20 day-model lines with no dated paid price (`td3/day-prices.csv`, status not_documented) |
| 11 | Day quorum errors + abstentions per question | +0.50 USD | `td3/decide-output.txt` | 1/20 x 10 |
| 12 | gpt-oss-20b alone: right / wrong / none | 17 / 2 / 1 of 20 | `td3/configuration-decisions.csv`, rows `gpt-oss-20b alone` (C02, C08 incorrect; C18 no answer) | `traces-B.csv` 22 attempts |
| 13 | gpt-oss-20b alone calls per question | 0.00020221 USD | `td3/configuration-table.csv`, line `gpt-oss-20b alone` (0.00404413 / 20) | 19 answered + 3 HTTP 429 in `traces-B.csv`; price line gpt-oss-20b 0.17/0.36, 2026-12-02 |
| 14 | gpt-oss-20b alone total per question | 5.500202 USD | `td3/decide-output.txt` | 0.00020221 + 2/20 x 50 + 1/20 x 10 |
| 15 | Real spend | N/A | `td3/configuration-table.csv`, column `real_spend_usd` | Groq lines: `cost_native` empty (`traces-A-run2.csv`, `traces-B.csv`); no dated plan evidence |
| 16 | Tipping point | 2.20 wrong of 20 (11%) | `td3/decide-output.txt`, "Tipping point 1"; `td3/analysis.md` §1 | (5.500202 − 0.00039738) / 50 x 20, figures 4 and 14 |
| 17 | 95% interval for 0 wrong of 20 | [0, 16.1%] | `td3/decide-output.txt`, "Wilson"; `td3/analysis.md` §2 | Wilson score, z = 1.96, n = 20, x = 0 (figure 3) |
| 18 | Routing rule at the upper bound | 8.06 USD per question | `td3/decide-output.txt` | 0.00039738 + 0.1611 x 50 |
| 19 | Rule text and fallback | cheapest eligible correct route; 16 of 20 if 120b withdrawn | `kit-td1/atelier-routage.py`, function `choose`; `reports/td2.md` step 3; `td3/modified-case-table.csv` line `TD 2 routing rule` | TD 1 correct cells listed in `RESOURCES` of `atelier-routage.py` |

**Three links checked by another pair before commit** (to be filled in by the reviewer): figure numbers, reviewer's name and pair.
