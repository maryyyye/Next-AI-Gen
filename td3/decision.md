# Step 2 - Outcomes and decision

All figures come from `td3/configuration-table.csv` and `td3/decide-output.txt` (command: `python td3/decide.py`).

## Outcomes on the 20 questions (table of 15:30)

Each configuration is scored against `reference-td1.csv`. A quorum (TD 2 `vote_k_sur_n`, k = 2, n = 3) abstains when no value reaches 2 votes. The day model's 20 lines were added to the traces and scored without reading their `reference` column.

| Configuration | Right | Wrong | No answer | Calls per question, API-equivalent (USD) | Real spend |
|---|---|---|---|---:|---|
| gpt-oss-20b alone | 17 of 20 | 2 of 20 (C02, C08) | 1 of 20 (C18, two HTTP 429) | 0.00020221 | N/A |
| gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | 0.00039738 | N/A |
| day model alone (replay) | 18 of 20 | 2 of 20 (C18, C19) | 0 of 20 | N/A (coverage 0/20) | 0 (cost_native, replay) |
| TD 2 quorum 2-of-3 (120b, cohere, qwen) | 17 of 20 | 0 of 20 | 3 of 20 (C15, C17, C19) | N/A (coverage 39/59; known subtotal 0.00138486) | N/A |
| day quorum 2-of-3 (120b, 20b, day model) | 19 of 20 | 0 of 20 | 1 of 20 (C18) | N/A (coverage 39/59; known subtotal 0.00059959) | N/A |
| TD 2 routing rule (every family → gpt-oss-120b today) | 20 of 20 | 0 of 20 | 0 of 20 | 0.00039738 | N/A |

Neither quorum produced a wrong consensus on this batch: no two models returned the same wrong value on any question (checked over every model's last answer). Slide 2 therefore uses the supplied historical case DEMO-SQL-C11 (TD 2) and the synthetic case DEMO-VOTE, each labelled as such.

## Use case: internal sales dashboard

The assistant turns an analyst's question ("revenue excl. VAT of products a, b, c, Q2") into SQL, and the figure goes on an internal dashboard read by the sales team for weekly steering. No figure goes to a customer or triggers a payment.

- **Cost of an error, E = 50 USD.** A wrong figure is usually caught a few days later, when it conflicts with another report. Someone then spends about 45 minutes finding it, correcting it and re-sending the dashboard (roughly 60 USD/h loaded analyst cost), and a weekly decision may have been taken on it. That makes 50 USD per wrong figure. A wrong figure costs more than a missing one because it is trusted until someone catches it.
- **Cost of an abstention, A = 10 USD.** When no figure is produced, the analyst writes the query by hand: about 10 minutes, so 10 USD.

These two amounts are our written assumptions, not measurements.

## Total cost per question

Total = calls per question + (wrong/20) x E + (no answer/20) x A.

| Configuration | Calls / question | (wrong/20) x 50 + (no answer/20) x 10 | Total / question (USD) |
|---|---:|---:|---:|
| gpt-oss-20b alone | 0.00020221 | 2/20 x 50 + 1/20 x 10 = 5.5000 | **5.500202** |
| gpt-oss-120b alone | 0.00039738 | 0 | **0.000397** |
| TD 2 routing rule | 0.00039738 | 0 | **0.000397** |
| day quorum 2-of-3 | N/A | 1/20 x 10 = 0.5000 | N/A (known calls subtotal 0.00059959) |
| TD 2 quorum 2-of-3 | N/A | 3/20 x 10 = 1.5000 | N/A (known calls subtotal 0.00138486) |
| day model alone | N/A | 2/20 x 50 = 5.0000 | N/A |

## Recommendation: the TD 2 routing rule, with its own checks plus a weekly sample

The rule is `choose()` in `kit-td1/atelier-routage.py`, written by pair C in TD 2. It sends each question to the cheapest eligible route that was correct on the family in TD 1, breaking ties by the number of correct TD 1 cells. Today that is gpt-oss-120b for every family (20 of 20 cells in TD 1). Its fallback is the next eligible route, then deferral, then abstention.

- **Lowest fully costed total, together with gpt-oss-120b alone:** 0.000397 USD per question, 0 of 20 wrong, 0 of 20 unanswered. Both make the same calls today.
- **Why the rule rather than gpt-oss-120b alone:** the rule names a fallback per family. If gpt-oss-120b becomes unavailable, it keeps 16 of 20 answers with 0 wrong; the single model keeps none (`modified-case.md`). The rule pays nothing extra for that today.
- **Why not a quorum:** both quorums cost more on this batch. They caught no wrong answer that the rule would have let through, and they add abstentions: 1 of 20 for the day quorum, 3 of 20 for the TD 2 quorum. Each abstention is worth 10 USD against fractions of a cent in calls.
- **Check.** For a dashboard, the rule's check is `none` when the route was 100% correct on the family, which is true of gpt-oss-120b for every family. Because 0 of 20 still leaves a 95% upper bound of 16% (`analysis.md`), we add two things. The SQL runs read-only, with the query shown under each figure. Every week, an analyst recomputes 2 figures with an independently written query, and any disagreement suspends the route for that family.
- **What would change the decision.** A figure shown to a customer, or a payment, needs a quorum or a deterministic check on every figure, including for the fallback route. The rule already sets that check for those uses (independent recomputation; human approval for a payment).

**Improvement noted, not applied.** Sending the 10 period and product-list questions to gpt-oss-20b, which was correct on all 10, would cost 0.000327 USD per question instead of 0.000397. We did not change the TD 2 rule during TD 3.

Real spend is N/A for every configuration that uses Groq. Groq supplies no native cost, and no dated plan evidence was kept. API-equivalent cost and real spend are never added.
