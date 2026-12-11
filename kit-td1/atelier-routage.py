#!/usr/bin/env python3
"""TD 2 and TD 3: read the decisions of a routing rule, then adapt it to your own.

Synthetic resources, no API call, no key.

Costs are fictional USD excluding tax per request, with a fixed token envelope.
Capability levels 1/2/3 describe eligibility for this exercise, not model IQ.
Quota availability is supplied as a scenario, not measured from a provider.
"""
import argparse
import json

FAMILY_CASES = {
    "F1": ["C01", "C04", "C05", "C06", "C07", "C20"],
    "F2": ["C02", "C08", "C09", "C11"],
    "F2b": ["C10"],
    "F3": ["C03", "C12", "C13", "C14"],
    "F1+F2": ["C15"],
    "F2+F3": ["C16"],
    "F1+F2+F3": ["C17", "C19"],
    "F1+F2b": ["C18"],
}

RESOURCES = [
    {"id": "groq:openai/gpt-oss-120b", "level": 3, "access": "free",
     "available": True, "cash_eur": 0.0, "allocation": 0.0, "reset_minutes": None,
     "portfolio_eligible": True,
     "correct_cases": [f"C{i:02}" for i in range(1, 21)],
     "price_input_eur_m": 0.0, "price_output_eur_m": 0.0},
    {"id": "groq:openai/gpt-oss-20b", "level": 2, "access": "free",
     "available": True, "cash_eur": 0.0, "allocation": 0.0, "reset_minutes": None,
     "portfolio_eligible": True,
     "correct_cases": ["C01", "C03", "C04", "C05", "C06", "C07", "C09", "C10",
                       "C11", "C12", "C13", "C14", "C15", "C16", "C17", "C19", "C20"],
     "price_input_eur_m": 0.0, "price_output_eur_m": 0.0},
    {"id": "groq:qwen/qwen3.8-27b", "level": 3, "access": "free",
     "available": True, "cash_eur": 0.0, "allocation": 0.0, "reset_minutes": None,
     "portfolio_eligible": True,
     "correct_cases": ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08",
                       "C09", "C10", "C11", "C12", "C13", "C14", "C16", "C20"],
     "price_input_eur_m": 0.0, "price_output_eur_m": 0.0},
    {"id": "openrouter:openai/gpt-oss-120b", "level": 3, "access": "paid",
     "available": True, "cash_eur": 0.0023674, "allocation": 0.0, "reset_minutes": None,
     "portfolio_eligible": False, "correct_cases": [],
        "price_input_eur_m": 0.1315, "price_output_eur_m": 0.5262,
        "envelope_input_tokens": 10000, "envelope_output_tokens": 2000},
]


def choose(request, resources):
    """A deterministic routing policy, with a reason the user can inspect.

    Already paid capacity is preferred before new spending. A nonurgent request
    can wait for included capacity. At wake-up, availability must be measured
    again: reaching a reset time does not prove that capacity is available.
    """
    family = request.get("family")
    family_cases = FAMILY_CASES.get(family, []) if family else []
    eligible = [r for r in resources if r["portfolio_eligible"]
                and r["level"] >= request["difficulty"]
                and (not family or any(case in r["correct_cases"] for case in family_cases))]
    usage = request.get("use_case", "client")
    checks_by_usage = {
        "dashboard": "read-only execution and value check",
        "client": "independent recomputation and source check",
        "payment": "independent recomputation and human approval",
    }

    def evidence(resource):
        cases = family_cases or resource["correct_cases"]
        successful = [case for case in cases if case in resource["correct_cases"]]
        return "TD1 correct cells: " + (", ".join(successful) if successful else "none")

    def checks_for(resource):
        if usage == "dashboard" and resource["access"] == "free" and family_cases \
                and all(case in resource["correct_cases"] for case in family_cases):
            return "none"
        return checks_by_usage.get(usage, checks_by_usage["client"])

    included = [r for r in eligible if r["available"] and r["cash_eur"] == 0]
    if included:
        chosen = min(included, key=lambda r: (r["allocation"], -len(r["correct_cases"]), r["level"], r["id"]))
        return {"action": "run", "resource": chosen["id"], "cash_eur": 0,
                "checks": checks_for(chosen), "reason": "eligible included capacity; " + evidence(chosen)}
    waiting = [r for r in eligible if not r["available"] and r["cash_eur"] == 0
               and r["reset_minutes"] is not None
               and 0 < r["reset_minutes"] <= request["deadline_minutes"]]
    if waiting and request["can_wait"]:
        chosen = min(waiting, key=lambda r: r["reset_minutes"])
        return {"action": "defer", "resource": chosen["id"], "cash_eur": 0,
                "checks": checks_for(chosen), "reason": "recheck availability at wake-up; " + evidence(chosen),
                "wake_in_minutes": chosen["reset_minutes"]}
    paid = [r for r in eligible if r["available"] and r["cash_eur"] <= request["budget_eur"]]
    if paid:
        chosen = min(paid, key=lambda r: (r["cash_eur"], r["allocation"], r["id"]))
        return {"action": "run", "resource": chosen["id"], "cash_eur": chosen["cash_eur"],
                "checks": checks_for(chosen), "reason": "available route within the authorised budget; " + evidence(chosen)}
    reviewed_cases = family_cases or sorted({case for r in resources for case in r["correct_cases"]})
    return {"action": "abstain", "resource": None, "cash_eur": 0,
            "checks": checks_by_usage.get(usage, checks_by_usage["client"]),
            "reason": f"no tested eligible resource for {family or 'the requested family'} within deadline and budget; "
                      f"TD1 cells reviewed: {', '.join(reviewed_cases)}"}


def scenarios():
    base = {"difficulty": 1, "family": "F1", "use_case": "dashboard", "can_wait": True,
            "deadline_minutes": 120, "budget_eur": 0.01}
    exhausted = [dict(r, available=False, reset_minutes=60) if r["access"] == "free" else dict(r)
                 for r in RESOURCES]
    return [
        ("simple", base, RESOURCES),
        ("complex", {**base, "difficulty": 3, "family": "F2+F3", "use_case": "client"}, RESOURCES),
        ("deferrable", {**base, "difficulty": 3, "family": "F1+F2b", "use_case": "client"}, exhausted),
        ("urgent", {**base, "difficulty": 3, "family": "F1+F2b", "use_case": "client",
                 "can_wait": False, "deadline_minutes": 5}, exhausted),
        ("budget exhausted", {**base, "difficulty": 3, "family": "F1+F2b", "use_case": "client",
                      "can_wait": False, "budget_eur": 0}, exhausted),
        ("high impact", {**base, "difficulty": 3, "family": "F2", "use_case": "payment"}, RESOURCES),
        ("unknown capability", {**base, "difficulty": 4, "family": "F1+F2+F3"}, RESOURCES),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", help="show only the named scenario")
    args = parser.parse_args()
    found = False
    for name, request, resources in scenarios():
        if args.scenario and name != args.scenario:
            continue
        found = True
        print(json.dumps({"scenario": name, "nature": "simulation", "request": request,
                          "result": choose(request, resources)}))
    if not found:
        parser.error("unknown scenario")


if __name__ == "__main__":
    main()
