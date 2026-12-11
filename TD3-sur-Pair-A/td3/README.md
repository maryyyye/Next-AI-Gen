# TD 3 - Quantifying and deciding (sub-group DIA7 - Group 4)

Session of Friday 11 December 2026, pack 2026-12-10-students-6. No network call was made in this session: every figure comes from the traces already in the repository and from the day files in this folder.

## Work split by pair

As in TD 2, each pair has a folder that indexes its deliverables. The files stay at the root of `td3/` because the statement names them there (`td3/decision.md`, `td3/analysis.md`, `td3/review-A.md`, and so on).

- [A - Configuration table](A-table/README.md): Step 1
- [B - Outcomes and decision](B-decision/README.md): Step 2
- [C - Analysis](C-analysis/README.md): Step 3
- All pairs: Step 5 (modified case) and Step 6 (`slide3-sources.md`)

## Contents of `td3/`

| File | Role |
|---|---|
| `day-prices.csv` | Prices of the day (two updated Groq prices, dated 2026-12-02, source console.groq.com/docs/models) |
| `traces-day-model.csv`, `traces-day-model.jsonl` | 20 replayed trace lines of the day model `inclusionai/ling-3.0-flash-sante:free` (original run 2026-09-25) |
| `modified-case-en.md` | Fact of the day for Step 5 (gpt-oss-120b withdrawn) |
| `../kit-td1/atelier-routage.py` (`choose`) | The TD 2 routing rule (pair C, TD 2). `build_table.py` imports it, so the table applies the code itself |
| `build_table.py` | Builds the configuration table and the per-question decisions |
| `configuration-table.csv`, `configuration-decisions.csv` | Table of 15:30 and the 6 x 20 decisions behind it |
| `decide.py`, `decide-output.txt` | Total cost per question, tipping points, 95% Wilson intervals |
| `decision.md` | Step 2: use case, error and abstention costs, recommendation |
| `analysis.md` | Step 3: tipping point, uncertainty, limits |
| `slides.md` | The three slides |
| `modified-case.md`, `modified-case-table.csv`, `modified-case-decisions.csv` | Step 5 |
| `slide3-sources.md` | Step 6: every figure of slide 3 linked to its evidence |
| `demo_vote.py`, `demo-vote-output.txt` | Supplied synthetic wrong-consensus case DEMO-VOTE (slide 2) |
| `review-A.md`, `review-B.md`, `review-C.md` | Cross-reviews |

## Rebuild everything from a fresh clone

```bash
git clone https://github.com/maryyyye/Next-AI-Gen && cd Next-AI-Gen
python td3/build_table.py              # -> td3/configuration-table.csv
python td3/build_table.py --modified   # -> td3/modified-case-table.csv
python td3/decide.py                   # -> decision figures, tipping points, intervals
python td3/demo_vote.py                # -> synthetic DEMO-VOTE case
```

Python 3.10 or later, standard library only. The scripts stop with an assertion error if a line does not sum to 20 questions.

## One call computed by hand

Call: `groq:openai/gpt-oss-120b:C01`, file `traces-A-run2.csv`, date 2026-10-21 13:19:28 UTC, nature real, HTTP 200.

| Quantity | Value | Source |
|---|---|---|
| Input tokens (`tokens_prompt`) | 638 | trace line |
| Output tokens (`tokens_completion`) | 101 | trace line |
| `tokens_reasoning` | 19, information only, already inside the 101 (assumption A1) | trace line |
| `cost_native` | empty: no measurement supplied by Groq | trace line |
| Input price | 0.33 USD per million tokens | `day-prices.csv`, Groq Developer, 2026-12-02 |
| Output price | 0.71 USD per million tokens | same line |

API-equivalent cost = (638 x 0.33 + 101 x 0.71) / 1,000,000 = (210.54 + 71.71) / 1,000,000 = **0.00028225 USD excl. tax**.

With the kit prices of 2026-10-05 (0.15 / 0.60), the same call would have cost 0.00015630 USD: the day's price change nearly doubles it. Only the day's prices are used in the tables.

Real spend of this call: **N/A**. Groq returned no native cost, and the repository holds no dated evidence of the plan used (Free versus Developer). A free access route is not a measured spend.

## Conventions and assumptions

- **A1, reasoning tokens.** On every Groq gpt-oss line, `tokens_completion` is at least `tokens_reasoning` (for example 101 and 19 above), so we read the reasoning as already counted in the output. We do not add it. Qwen and the OpenRouter lines carry no separate reasoning count.
- **A2, failed calls.** A refused call (HTTP 429, or HTTP 404 in the modified case) or a call that failed during TLS before any HTTP response (4 lines in `traces-A.csv`) costs 0. It stays in `attempts` and `access_failures` and never enters `known_usage_attempts`. The proof is the HTTP status, or the error string for the TLS failures.
- **A3, answer of a member.** A model's answer to a question is its last attempt in time (`date_utc`). We sort by time rather than taking the last CSV row because `traces-td1.csv` lists `traces-A-run2.csv` before the earlier `traces-A.csv`.
- **A4, prices.** Only exact-model prices from `day-prices.csv`. `cohere/north-mini-code:free`, `dots-studio/dots-3-note-preview:free` and `inclusionai/ling-3.0-flash-sante:free` have no documented paid route for the exact model, so their API-equivalent cost is N/A. No price from a similar model name is used.
- **A5, replay.** The day model's lines are replays of a 2026-09-25 run. They keep their original counters and are not consumption of the day. We scored them against `reference-td1.csv` without reading their `reference` column.
- **A6, real spend.** Real spend uses `cost_native` when every answered call carries it: it is 0 on the OpenRouter lines and empty on the Groq lines. A configuration with any Groq answer has real spend N/A. API-equivalent cost and real spend are never added together.
- **A7, template.** The `configuration-comparison-en.csv` template was not in the repository. `configuration-table.csv` uses the columns listed in the statement, plus `api_equivalent_known_subtotal_usd` and `api_equivalent_per_question_usd`.

## Checklist before commit

- [x] Table rebuilt from a fresh clone with the commands above
- [x] Prices dated and sourced in each line (`price_date`, `price_source`)
- [x] Correct + incorrect + no answer = 20 on every line (asserted by the script)
- [x] Cost per question = API-equivalent cost / 20
- [x] The routing rule in the table is `choose()` from `kit-td1/atelier-routage.py`, imported by `build_table.py`, not a copy
- [x] No API key in the repository or in `td3/`
