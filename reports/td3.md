# TD 3 report - Quantifying and deciding

**Sub-group:** DIA7 - Group 4 · **Session:** Friday 11 December 2026 · **Pack:** 2026-12-10-students-6
**Repository:** https://github.com/maryyyye/Next-AI-Gen · The full commit hash and the permalink to this report at that commit are recorded in Moodle.

> **Labels.** No network call was made in TD 3. TD 1 lines are **real** (2026-10-21). The 20 lines of the day model `inclusionai/ling-3.0-flash-sante:free` are **replayed** (original run 2026-09-25). The gpt-oss-120b refusals in Step 5 are **constructed from the modified-case fact** (HTTP 404), not observed. The wrong-consensus cases are **DEMO-SQL-C11** (supplied historical case, TD 2) and **DEMO-VOTE** (synthetic, supplied by the course). The routing rule is the TD 2 rule (`choose()` in `kit-td1/atelier-routage.py`), replayed on the traces without modification.

## 1. Work done

| Step | Result | Files |
|---|---|---|
| 1 - configuration table | 6 lines with real spend and API-equivalent cost in separate columns, coverage, prices dated 2026-12-02. One call computed by hand: 0.00028225 USD | `td3/configuration-table.csv`, `td3/build_table.py`, `td3/README.md` |
| 2 - decision | Use case: internal dashboard, E = 50 USD, A = 10 USD. Recommended: TD 2 routing rule, 0.000397 USD per question, 20 of 20 right, with the rule's checks plus a weekly sample | `td3/decision.md`, `td3/slides.md` |
| 3 - analysis | Tipping point 2.20 wrong of 20; 95% interval [0, 0.161]; the decision is not proven at the upper bound (8.06 USD per question); limits written | `td3/analysis.md`, `td3/decide.py` |
| 4 - cross-review | AI-assisted technical recalculations are recorded; human reviewer names and peer confirmations remain pending | `td3/review-A.md`, `review-B.md`, `review-C.md` |
| 5 - modified case | gpt-oss-120b withdrawn: the routing rule falls back to gpt-oss-20b and qwen3.8-27b and keeps 16 / 0 / 4 of 20. The recommendation does not change. The withdrawal costs 2.000003 USD per question | `td3/modified-case.md`, `td3/modified-case-table.csv` |
| 6 - evidence | 19 figures of slide 3 linked to files, commands and price lines | `td3/slide3-sources.md` |

The TD 3 work sits on top of the TD 2 deliverables of branch `Pair-A` (commits `4d26d76`, `ac10105`). The quorums use `vote_k_sur_n` and the routing line uses `choose()`, both imported unchanged.

## 2. Successes

- Both tables are rebuilt from the traces with two commands. Each line sums to 20, which the script asserts.
- No price from a similar model name was used. The three `:free` models stay N/A, with coverage and a known subtotal.
- The modified case shows why the rule beats gpt-oss-120b alone at the same cost. The fallback keeps 16 of 20 answers when 120b is withdrawn. It also shows the gap: C15, C17, C18 and C19 had no second tested route.

## 3. Failures and their causes

- **TD 2 deliverables committed late.** They were pushed to `Pair-A` on 11 December at 15:23, not merged into `main`. The TD 3 table was first built on a provisional rule and then rebuilt on the real TD 2 rule. `rapport_final.md` (TD 1 report), which had been deleted on `Pair-A`, is restored so that earlier reports are kept.
- **Real spend is N/A for Groq.** Groq returns no native cost, and no dated screenshot of the plan used was kept in TD 1.
- **No real wrong consensus in our batch.** No two models returned the same wrong value, so slide 2 uses the supplied synthetic case.
- **`atelier-vote.py` takes the last CSV row per member.** In `traces-td1.csv` this would pick the earlier TLS failures of gpt-oss-120b on C01 and C03. Our scripts pick the last attempt in time instead (`td3/README.md`, A3).

## 4. Limitations

The 20 questions are neither independent nor representative. The reference values exist only on this bench. The day model's lines are a replay. The figures give no general error rate and no guarantee from a quorum. Costs exclude cache, tools, discounts and human work. The error and abstention costs are written assumptions. Details are in `td3/analysis.md` §3.

## 5. Contribution of each member

| Member | Pair | Contribution in TD 3 | What they checked |
|---|---|---|---|
| Mary Mohanasundaram | | | |
| Ahmet Bugday | | | |
| Matthieu Ropiteau | | | |
| Cameron Prunet | | | |
| Maram Lakhal | | | |
| Alexis Dinanga | | | |
| Ilyes Khelifi | | | |

AI assistance (Claude) was used to write the scripts and the first drafts of the Markdown files, as the module allows. The prompts are kept in `prompts/td3-assistant-prompts.md`. Every figure was produced by the scripts. Additional AI-assisted technical recalculations are recorded in the review files; do not describe them as peer-checked until each pair confirms its recomputation and findings.

## 6. Next steps

1. Test a second route for the combined age families (C15, C17, C19) and age at the order (C18), so the rule still answers them without gpt-oss-120b. Re-cost it with the day's prices.
2. Run ling-3.0-flash-sante for real on the 20 questions before relying on the modified-case recommendation.
3. Keep a dated screenshot of the Groq plan, so that real spend becomes measurable instead of N/A.
4. Add a deterministic SQL check (half-open period bounds, age computed with `DATE(birth_date, '+25 years')`) as the per-question check for a customer-facing use.
