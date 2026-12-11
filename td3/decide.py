#!/usr/bin/env python3
"""TD 3 - decision, tipping points and 95% intervals, read from the configuration tables.

Usage, from the repository root (after build_table.py, with and without --modified):
    python td3/decide.py

Use case: internal sales dashboard (see td3/decision.md for the justification).
    error cost       E = 50 USD per wrong figure
    abstention cost  A = 10 USD per figure not produced (analyst writes the query by hand)
Total cost per question = API-equivalent calls per question + (wrong/20) x E + (no answer/20) x A.
If the calls are N/A, the error and abstention part is printed and the total is N/A.
"""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E, A, N, Z = 50.0, 10.0, 20, 1.96


def read(name):
    with open(ROOT / "td3" / name, encoding="utf-8", newline="") as handle:
        return {r["configuration"]: r for r in csv.DictReader(handle)}


def parts(row):
    calls = None if row["api_equivalent_per_question_usd"] == "N/A" else float(row["api_equivalent_per_question_usd"])
    known_calls = float(row["api_equivalent_known_subtotal_usd"]) / N
    risk = int(row["incorrect"]) / N * E + int(row["no_answer"]) / N * A
    total = None if calls is None else calls + risk
    return calls, known_calls, risk, total


def wilson(x, n=N, z=Z):
    p = x / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z / denom * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, centre - half), min(1.0, centre + half)


def show(title, table):
    print(f"\n== {title} (E={E:g} USD, A={A:g} USD) ==")
    print(f"{'configuration':<22} {'right/wrong/none':>16} {'calls/q':>12} {'errors+abst/q':>14} {'total/q':>12}")
    for name, row in table.items():
        calls, known, risk, total = parts(row)
        c = "N/A" if calls is None else f"{calls:.8f}"
        t = "N/A" if total is None else f"{total:.6f}"
        rwn = f"{row['correct']}/{row['incorrect']}/{row['no_answer']} of 20"
        print(f"{name:<22} {rwn:>16} {c:>12} {risk:>14.4f} {t:>12}   (known calls subtotal/q {known:.8f})")


def main():
    t1, t2 = read("configuration-table.csv"), read("modified-case-table.csv")
    show("Table of 15:30", t1)
    show("Modified case: gpt-oss-120b withdrawn", t2)

    # Recommendation of 15:30: TD 2 routing rule. Main alternative fully costed: gpt-oss-20b alone.
    r_calls, _, _, r_total = parts(t1["TD 2 routing rule"])
    b_calls, _, _, b_total = parts(t1["gpt-oss-20b alone"])
    w_star = (b_total - r_calls) / E * N
    print("\n== Tipping point 1 (table of 15:30): wrong answers of the routing rule ==")
    print(f"routing rule total = {r_calls:.8f} + (w/20) x {E:g};  gpt-oss-20b alone total = {b_total:.6f}")
    print(f"equal when w = ({b_total:.6f} - {r_calls:.8f}) / {E:g} x 20 = {w_star:.4f} wrong answers of 20 "
          f"(frequency {w_star / N:.4f})")

    # Tipping point 2 on the error cost E between routing rule and gpt-oss-20b alone is impossible for E >= 0:
    # 20b alone already carries 1 abstention; shown for completeness.
    print("\n== 95% Wilson intervals (z = 1.96, n = 20) ==")
    for name, row in t1.items():
        lo, hi = wilson(int(row["incorrect"]))
        print(f"{name:<22} wrong {row['incorrect']:>2} of 20 -> [{lo:.4f}, {hi:.4f}]")
    lo, hi = wilson(0)
    at_upper = r_calls + hi * E
    print(f"routing rule at the upper bound: {r_calls:.8f} + {hi:.4f} x {E:g} = {at_upper:.4f} USD per question")
    lo20, hi20 = wilson(2)
    b_upper = b_calls + hi20 * E + 1 / N * A
    print(f"gpt-oss-20b alone at its own upper bound: {b_calls:.8f} + {hi20:.4f} x {E:g} + 1/20 x {A:g} = {b_upper:.4f}")

    # Modified case: routing rule (fully costed) versus day quorum (day-model calls unpriced).
    q_calls, q_known, q_risk, _ = parts(t2["day quorum 2-of-3"])
    m_calls, _, m_risk, m_total = parts(t2["TD 2 routing rule"])
    day_calls_per_q = 20 / N  # the day model is called once per question in the quorum
    break_even = (m_total - q_known - q_risk) / day_calls_per_q
    print("\n== Modified case: routing rule versus day quorum ==")
    print(f"routing rule (modified) total = {m_calls:.8f} + {m_risk:.4f} = {m_total:.6f}")
    print(f"day quorum known part = {q_known:.8f} + {q_risk:.4f} = {q_known + q_risk:.6f} + day-model calls (N/A)")
    print(f"tipping point: the day quorum is cheaper only if one day-model call costs < {break_even:.8f} USD API-equivalent")
    old = r_total
    print(f"\nwithdrawal cost per question (routing rule kept) = {m_total:.6f} - {old:.8f} = {m_total - old:.6f} USD")


if __name__ == "__main__":
    main()
