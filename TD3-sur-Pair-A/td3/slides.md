---
marp: true
title: TD 3 - Quantifying and deciding - DIA7 Group 4
paginate: true
---

# 1 · The models compared (20 questions, TD 1 traces + day model)

| Model (route) | Right | Wrong | No answer | Failure cause (from the SQL) |
|---|---|---|---|---|
| gpt-oss-120b (Groq) | **20 of 20** | 0 | 0 | none; 4 TLS failures before HTTP, rerun |
| gpt-oss-20b (Groq) | 17 of 20 | 2 (C02, C08) | 1 (C18, HTTP 429 x2) | wrong birth-date window (1 year off or wrong years) |
| qwen3.8-27b (Groq) | 16 of 20 | 3 (C15, C17, C19) | 1 (C18, HTTP 429 x2) | contradictory or off-by-one birthday bounds |
| cohere/north-mini-code:free (OpenRouter) | 12 of 20 | 8 (all age questions) | 0 | age bounds open or reversed |
| dots-3-note-preview:free (OpenRouter) | 16 of 20 | 4 (C02, C16, C17, C18) | 0 | missing pre-birthday branch |
| **day model** ling-3.0-flash-sante:free (replay) | 18 of 20 | 2 (C18, C19) | 0 | C18 birthday-day equality; C19 exact-date match |

**Portfolio sheet.** Dated exact-model prices exist only for the 3 Groq models: 120b 0.33/0.71, 20b 0.17/0.36, qwen 0.80/4.00 USD per M, from `day-prices.csv` (2026-12-02). The 3 `:free` models have no paid route for the exact model, so their cost is N/A.

Every period and product-list question (10 of 10) was answered correctly by every model that answered it. All the errors are on age families.

*Sources: `traces-td1.csv`, `td3/traces-day-model.csv`, `rapport_final.md` (failure causes).*

---

# 2 · The quorum and the wrong consensus

| Quorum (k = 2, n = 3, TD 2 `vote_k_sur_n`) | Right | Wrong | Abstentions |
|---|---|---|---|
| TD 2 panel: 120b, cohere, qwen | 17 of 20 | **0** | 3 (C15, C17, C19: three different values) |
| Day panel: 120b, 20b, day model | 19 of 20 | **0** | 1 (C18: 20b no answer, 120b ≠ day model) |

- No real wrong consensus in our batch: no two models returned the same wrong value on any question.
- **Supplied historical case DEMO-SQL-C11** (TD 2, `reports/td2.md`; not our batch). gpt-oss-20b and cohere both return **0** for C11, while the reference is 446690 cents. The cause is a reversed year subtraction (birth year − reference year = 25 is impossible) and `COALESCE` turning an empty result into 0. Our 2-of-3 panel still decides 446690 (120b + qwen), but a panel containing both correlated models would have produced a wrong consensus.
- **Synthetic DEMO-VOTE** (`td3/demo_vote.py`). With `>` instead of `>=` on the period's start, 2 of 3 proposals return 0 against a reference of 100, and the vote **keeps the wrong 0**.
- **What detects it:** a deterministic SQL check (half-open period `>= start AND < end`; age computed with `DATE(birth_date, '+25 years')`; alert when an empty result is turned into 0), or an independent recomputation on a sample. A different panel is a candidate check, not a guarantee.

*Sources: `td3/configuration-decisions.csv`, `reports/td2.md` (step 2), `td3/demo_vote.py` → `td3/demo-vote-output.txt`.*

---

# 3 · Recommended configuration: internal sales dashboard

**Cost of an error E = 50 USD** (wrong figure trusted, then found and corrected). **Cost of an abstention A = 10 USD** (analyst writes the query by hand).

| Configuration | Right / wrong / none | Calls per question, API-eq. (USD) | Real spend | Total per question (USD) |
|---|---|---:|---|---:|
| **TD 2 routing rule** ✅ | 20 / 0 / 0 of 20 | **0.00039738** | N/A | **0.000397** |
| gpt-oss-120b alone | 20 / 0 / 0 of 20 | 0.00039738 | N/A | 0.000397 |
| day quorum 2-of-3 | 19 / 0 / 1 of 20 | N/A (cov. 39/59) | N/A | N/A (+0.50) |
| gpt-oss-20b alone | 17 / 2 / 1 of 20 | 0.00020221 | N/A | 5.500202 |

**Rule (TD 2, `choose()`):** the cheapest eligible route that was correct on the family in TD 1, ties broken by correct cells. Today that is gpt-oss-120b for every family; fallback is the next route, then defer, then abstain. Same cost as 120b alone, but if 120b is withdrawn the rule keeps **16 of 20** answers (120b alone: 0).
**Check:** `none` per the rule (route 100% correct on the family), plus read-only SQL shown under each figure and 2 figures recomputed each week.

- **Tipping point:** the rule stays better while it gets ≤ 2.20 of 20 wrong (11%).
- **95% interval:** 0 of 20 wrong → [0, 16.1%]. At the upper bound the rule costs 8.06 USD per question, so 20 questions do not prove it. The weekly sample measures it.
- **Not covered:** a customer-facing figure or a payment (these need a check on every figure); any general error rate; real spend (Groq gives no native cost); cache, tools and human work.

*Every figure → `td3/slide3-sources.md`.*
