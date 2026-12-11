# Step 5 - Modified case: `openai/gpt-oss-120b` withdrawn

**Fact** (`td3/modified-case-en.md`): this morning the provider withdrew `openai/gpt-oss-120b`. Every call is refused with HTTP 404, no value and no token counter. Nothing else changes.

**How it is applied.** `python td3/build_table.py --modified` writes `td3/modified-case-table.csv` and `td3/modified-case-decisions.csv`. The table of 15:30 (`td3/configuration-table.csv`) is unchanged. Each question sent to gpt-oss-120b becomes one refused call: it is counted in `attempts` and `access_failures`, not in `known_usage_attempts`, and costs 0. The quorums keep n = 3 and k = 2, and the withdrawn member stays in n without voting. The TD 2 routing rule (`choose()` in `kit-td1/atelier-routage.py`) keeps its code. Both gpt-oss-120b routes are marked unavailable with no reset time. The rule's first choice for every family is gpt-oss-120b, so each question first costs one refused call, then goes wherever `choose()` sends it.

## 1. The new table

| Configuration | Attempts | Access failures | Coverage | API-eq. total (USD) | Right / wrong / none |
|---|---:|---:|---|---:|---|
| gpt-oss-20b alone | 22 | 3 | 19/19 | 0.00404413 | 17 / 2 / 1 |
| gpt-oss-120b alone | 20 | 20 | 0/0 | 0.00000000 | 0 / 0 / 20 |
| day model alone | 20 | 0 | 0/20 | N/A | 18 / 2 / 0 |
| TD 2 quorum 2-of-3 | 64 | 25 | 19/39 | N/A (known subtotal 0.01974960) | 11 / 0 / 9 |
| day quorum 2-of-3 | 62 | 23 | 19/39 | N/A (known subtotal 0.00404413) | 16 / 0 / 4 |
| TD 2 routing rule | 38 | 22 | 16/16 | 0.00800640 | 16 / 0 / 4 |

## 2. The new decision

The use case and costs are unchanged: internal dashboard, E = 50 USD, A = 10 USD.

| Configuration | Calls / question | Errors + abstentions / question | Total / question (USD) |
|---|---:|---:|---:|
| TD 2 routing rule | 0.00040032 | 4/20 x 10 = 2.0000 | **2.000400** |
| day quorum 2-of-3 | N/A (known 0.00020221) | 4/20 x 10 = 2.0000 | N/A |
| TD 2 quorum 2-of-3 | N/A (known 0.00098748) | 9/20 x 10 = 4.5000 | N/A |
| gpt-oss-20b alone | 0.00020221 | 2/20 x 50 + 1/20 x 10 = 5.5000 | 5.500202 |
| gpt-oss-120b alone | 0.00000000 | 20/20 x 10 = 10.0000 | 10.000000 |

**Recommendation: the TD 2 routing rule, unchanged.**
- It has the lowest fully costed total: 2.000400 USD per question, with 16 of 20 right, 0 wrong and 4 abstentions (C15, C17, C18, C19).
- The day quorum has the same 16 / 0 / 4, but its total is N/A because the day model has no dated paid price. It would be cheaper only if one day-model call cost less than 0.00019811 USD, which no dated price shows. Its lines are also a replay.
- **Check:** as the rule says for a dashboard: `none` where the new route was 100% correct on the family, otherwise read-only execution and a value check. We add the weekly sample of 2 figures recomputed independently.

## 3. The difference explained, line by line

| Line | What changes, and why |
|---|---|
| gpt-oss-20b alone | **No change.** It never calls gpt-oss-120b. |
| gpt-oss-120b alone | Attempts go from 24 to 20: one refused call per question replaces the 4 TLS failures and 20 answers. Access failures go from 4 to 20, coverage from 20/20 to 0/0, tokens and API-eq. cost from 0.00794760 to 0. Right answers go from 20 to 0 and no-answers from 0 to 20. Total per question goes from 0.000397 to 10.000000. |
| day model alone | **No change.** It never calls gpt-oss-120b. |
| TD 2 quorum 2-of-3 | 120b stays in n without voting, so cohere and qwen must agree. Attempts go from 68 to 64, failures from 9 to 25, coverage from 39/59 to 19/39, known subtotal from 0.02769720 to 0.01974960. Right answers go from 17 to 11, abstentions from 3 to 9: C02, C08, C09, C10 and C11 lose their 120b + qwen majority because cohere disagrees, and C18 had cohere alone. Wrong answers stay at 0. |
| day quorum 2-of-3 | 20b and the day model must agree. Attempts go from 66 to 62, failures from 7 to 23, coverage from 39/59 to 19/39, known subtotal from 0.01199173 to 0.00404413. Right answers go from 19 to 16 and abstentions from 1 to 4: C02 and C08, where 20b is wrong and the day model right; C19, where the day model is wrong and 20b right; and C18 as before. Wrong answers stay at 0: the two members never agree on a wrong value. |
| TD 2 routing rule | Each question first gets an HTTP 404 from gpt-oss-120b (20 refused calls). `choose()` then picks the next eligible route by number of correct TD 1 cells: gpt-oss-20b for F1 and F3 (10 questions; difficulty 1); qwen3.8-27b for F2, F2b and F2+F3 (C02, C08, C09, C10, C11, C16; difficulty 3, where 20b's level 2 is too low). It abstains on C15, C17, C18 and C19, where no remaining level-3 route was correct on the family in TD 1. Attempts go from 24 to 38 (20 refused + 11 to 20b + 7 to qwen) and failures from 4 to 22 (20 × 404, 1 × 429 on 20b C20, 1 × 429 on qwen C16). Coverage goes from 20/20 to 16/16, API-eq. cost from 0.00794760 to 0.00800640 (qwen is dearer), and right answers from 20 to 16, with 4 abstentions and 0 wrong. Total per question goes from 0.000397 to 2.000400. |

**Does the recommendation change?** No. The routing rule was chosen at 15:30 partly for its fallback, and the withdrawal shows why. gpt-oss-120b alone drops to 0 of 20, while the rule keeps 16 of 20 with no wrong answer.

**What the withdrawal costs per question:** new total − first total = 2.000400 − 0.000397 = **2.000003 USD per question**. Almost all of it is the 4 abstentions (4/20 x 10 USD). The calls barely change: 0.00040032 against 0.00039738.

Lesson for the rule: the combined age families (C15, C17, C19) and age at the order (C18) had only one level-3 route correct in TD 1, gpt-oss-120b. A second route for those families has to be tested before the next withdrawal.
