# Step 3 - Analysis: tipping point, uncertainty, limits

Figures come from `td3/configuration-table.csv` and the output of `python td3/decide.py` (`td3/decide-output.txt`). Use case: internal dashboard, E = 50 USD per error, A = 10 USD per abstention.

## 1. Tipping point

**Moving number:** the routing rule's count of wrong answers out of 20, written w. All other figures are taken from the table.

- TD 2 routing rule: 0.00039738 + (w/20) x 50
- gpt-oss-20b alone, the cheapest fully costed alternative: 0.00020221 + (2/20) x 50 + (1/20) x 10 = 5.500202

The two are equal when w = (5.500202 - 0.00039738) / 50 x 20 = **2.20 wrong answers of 20** (frequency 0.110).

Reading: the rule stays the better choice as long as it gets at most 2 of 20 figures wrong. It has 0 of 20 today. A third wrong answer per 20 questions would make gpt-oss-20b alone cheaper, even with its own 2 errors and 1 abstention.

**Second tipping point, modified case** (`modified-case.md`). After the withdrawal, the TD 2 routing rule and the day quorum both answer 16 of 20 with 0 wrong. The rule costs 2.000400 USD per question, fully costed. The day quorum's known part is 2.000202, plus the day-model calls, which have no dated paid price. We do not invent a price; we compute the break-even instead. The day quorum would be cheaper only if one day-model call cost less than **0.00019811 USD API-equivalent**. No dated price establishes that, so the decision stays with the routing rule.

## 2. Uncertainty: 95% Wilson intervals (z = 1.96, n = 20)

The table in the statement covers 0 to 3 wrong answers. We used the Wilson score formula in `decide.py` for all counts:

| Configuration | Wrong | 95% interval of the error frequency |
|---|---|---|
| routing rule (recommended) | 0 of 20 | [0.000, 0.161] |
| gpt-oss-120b alone | 0 of 20 | [0.000, 0.161] |
| day quorum 2-of-3 | 0 of 20 | [0.000, 0.161] |
| TD 2 quorum 2-of-3 | 0 of 20 | [0.000, 0.161] |
| gpt-oss-20b alone | 2 of 20 | [0.028, 0.301] |
| day model alone | 2 of 20 | [0.028, 0.301] |

**Decision re-checked at the upper bound.** At its upper bound, the routing rule costs 0.00039738 + 0.161 x 50 = **8.06 USD per question**. That is more than gpt-oss-20b alone at its observed value (5.50 USD).

The tipping frequency (0.110) lies inside the rule's interval (0 to 0.161), so 20 questions cannot rule out that the rule is the worse option. If both options are compared at their upper bounds, the rule still wins: gpt-oss-20b alone reaches 15.55 USD per question at its own upper bound.

The decision therefore holds on the observed figures and on a like-for-like comparison of bounds. It is not proven. This is why we add a weekly sample check to the rule's own checks: it measures the rule's error rate in production, where no reference exists.

## 3. Limits of the work

- **The 20 questions are neither independent nor representative.** They come from 5 families on one small database (5 products, 59 customers, 397 order lines). Several questions are near-duplicates: C02, C08, C09 and C11 differ only by the reference date. A frequency "x of 20" is an observation of this exercise, not an error rate.
- **The reference values exist only on this bench.** `reference-td1.csv` was written and checked by the group (`verify_references.py`). In production no reference exists, so "right" and "wrong" cannot be measured per question. Only a check such as a quorum, a sample review or a deterministic test gives a signal.
- **The day model's lines are replayed**, from a run of 2026-09-25 (`nature = replay`). They are not consumption of the day, and they are one run only: a new run could answer differently.
- **No general error rate and no guarantee from a quorum.** Two models can be wrong together. The synthetic DEMO-VOTE case shows a 2-of-3 wrong consensus (`demo_vote.py`). In the day quorum, gpt-oss-120b and gpt-oss-20b come from the same family, so their errors can be correlated. A quorum with 0 wrong out of 20 still has an upper bound of 16.1%.
- **Costs are API-equivalent only.** They exclude context cache, tools, volume discounts and the human work around the system. Prices are those of 2026-12-02 and change: the gpt-oss-120b input price went from 0.15 to 0.33 USD per M since the kit. Real spend is N/A for Groq.
- **Single run per model.** Rate limits (HTTP 429) and the TLS failures depended on the account and the day. They are kept in the attempts, but their frequency is not a property of the model.
- **The error and abstention costs (50 and 10 USD) are assumptions** written in `decision.md`. The tipping point shows how far the decision can move before it changes.
