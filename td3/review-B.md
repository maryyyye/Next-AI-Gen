# Technical review B — tipping point and uncertainty

- Reviewer: GitHub Copilot, AI-assisted technical recalculation, 2026-12-11. This is not a human cross-review by Pair B.
- Tipping point from `td3/analysis.md`: `(5.500202 - 0.00039738) / 50 x 20 = 2.1999216`, which rounds to **2.20 wrong answers out of 20**. This matches `td3/decide-output.txt`.
- Wilson upper bound for 0 errors in 20: `((1.96^2)/20) / (1 + (1.96^2)/20) = 0.1611`, or **16.11%**. This matches the analysis.
- Finding/fix: the supplied review draft contained a wrong routing cost, `0.00032679`; it was corrected to `0.00039738`, the value in the configuration table. Peer confirmation by Pair B remains pending.
