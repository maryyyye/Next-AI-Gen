#!/usr/bin/env python3
"""TD 3 - configuration table built from the traces only (no network call).

Usage, from the repository root:
    python td3/build_table.py                 # table of 15:30  -> td3/configuration-table.csv
    python td3/build_table.py --modified      # gpt-oss-120b withdrawn -> td3/modified-case-table.csv

Inputs: traces-td1.csv, reference-td1.csv, td3/traces-day-model.csv,
td3/day-prices.csv, kit-td1/questions-td1.json, and the TD 2 vote
(Orchestrateur.vote_k_sur_n in kit-td1/skeleton-multi-llm-en.py).

Conventions (kit methode-cout-en, TD 3 statement):
- cost of one call = (input tokens x input price + output tokens x output price) / 1,000,000, USD excl. tax;
- output tokens = tokens_completion; tokens_reasoning is information only (see README, assumption A1);
- a refused call (HTTP 429/404) or a call failed before any HTTP response (TLS) costs 0
  and stays in attempts and access_failures, not in known_usage_attempts;
- a call with tokens but no dated exact-model price is not costed: the total is N/A and
  the known subtotal is given separately; missing is never written as 0;
- coverage = costed attempts / known-usage attempts;
- a member's answer to a question is its last attempt in time (date_utc);
- API-equivalent cost and real spend are separate columns and are never added.
"""
import argparse
import csv
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
M_120B = ("groq", "openai/gpt-oss-120b")
M_20B = ("groq", "openai/gpt-oss-20b")
RULE_TEXT = ("TD 2 rule: choose() in kit-td1/atelier-routage.py, use_case=dashboard; "
             "difficulty 1 for F1/F3, 3 for any family with an age")

M_DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")
M_COHERE = ("openrouter", "cohere/north-mini-code:free")
M_QWEN = ("groq", "qwen/qwen3.8-27b")
WITHDRAWN = M_120B
QUESTIONS = [f"C{i:02d}" for i in range(1, 21)]

COLUMNS = [
    "configuration", "panel", "threshold", "nature", "attempts", "access_failures",
    "known_usage_attempts", "costed_attempts", "coverage", "input_tokens", "output_tokens",
    "api_equivalent_usd", "api_equivalent_known_subtotal_usd", "api_equivalent_per_question_usd",
    "real_spend_usd", "correct", "incorrect", "no_answer", "price_date", "price_source",
    "trace_files", "limitations",
]


def load_vote():
    path = ROOT / "kit-td1" / "skeleton-multi-llm-en.py"
    spec = importlib.util.spec_from_file_location("student_skeleton", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_inputs():
    traces = []
    for row in read_csv(ROOT / "traces-td1.csv"):
        traces.append(row)
    for row in read_csv(ROOT / "td3" / "traces-day-model.csv"):
        row["source_file"] = "td3/traces-day-model.csv"
        traces.append(row)
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(ROOT / "reference-td1.csv")}
    families = {q["id"]: q["type"] for q in json.loads((ROOT / "kit-td1" / "questions-td1.json").read_text(encoding="utf-8"))["questions"]}
    prices = {}
    for row in read_csv(ROOT / "td3" / "day-prices.csv"):
        key = (row["provider"], row["model_id"])
        try:
            prices[key] = {"in": float(row["input_usd_per_million"]), "out": float(row["output_usd_per_million"]),
                           "date": row["price_date"], "source": row["price_source"]}
        except ValueError:
            prices[key] = {"in": None, "out": None, "date": row["price_date"], "source": row["price_source"]}
    return traces, reference, families, prices


def has_usage(row):
    return row["http_status"] == "200" and row["tokens_prompt"] != "" and row["tokens_completion"] != ""


def executed_value(row):
    if row is None or row["http_status"] != "200" or row["value"] in ("", None):
        return None
    return int(row["value"])


def model_rows(traces, model, case, modified):
    """All attempts of one model on one question, in time order."""
    if modified and model == WITHDRAWN:
        # Modified case: one refused call per question, HTTP 404, no value, no token counter.
        return [{"provider": model[0], "model_requested": model[1], "case_id": case, "http_status": "404",
                 "value": "", "tokens_prompt": "", "tokens_completion": "", "cost_native": "",
                 "source_file": "modified-case-en.md (withdrawal, HTTP 404)", "nature": "modified-case fact", "date_utc": ""}]
    rows = [r for r in traces if (r["provider"], r["model_requested"]) == model and r["case_id"] == case]
    return sorted(rows, key=lambda r: r["date_utc"].replace("T", " ").replace("Z", ""))


def outcome(value, reference):
    if value is None:
        return "no_answer"
    return "correct" if value == reference else "incorrect"


def single(traces, model, modified):
    calls, decisions = [], {}
    for case in QUESTIONS:
        rows = model_rows(traces, model, case, modified)
        calls += rows
        decisions[case] = {"value": executed_value(rows[-1]) if rows else None, "detail": f"{model[1]} last attempt"}
    return calls, decisions


def quorum(traces, panel, k, vote, modified):
    calls, decisions = [], {}
    for case in QUESTIONS:
        proposals = []
        for model in panel:
            rows = model_rows(traces, model, case, modified)
            calls += rows
            value = executed_value(rows[-1]) if rows else None
            proposals.append(SimpleNamespace(provider=model[0], model_requested=model[1], value=value,
                                             verdict="executed" if value is not None else "error"))
        result = vote(proposals, k)
        votes = "; ".join(f"{p.model_requested.split('/')[-1]}={p.value}" for p in proposals)
        decisions[case] = {"value": result["value"] if result["consensus"] else None,
                           "detail": f"consensus={result['consensus']} votes={result['votes']} [{votes}]"}
    return calls, decisions


def load_router():
    path = ROOT / "kit-td1" / "atelier-routage.py"
    spec = importlib.util.spec_from_file_location("td2_routing", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def routing(traces, modified):
    """Replays the TD 2 rule (choose() in kit-td1/atelier-routage.py) question by question.

    Request = the base request of the TD 2 scenarios (dashboard, can_wait, deadline 120 min,
    budget 0.01 EUR) with the question's family; difficulty 1 for F1 and F3 (as in the
    scenario "simple"), 3 for every family with an age (as in "complex" and "high impact").
    Modified case: gpt-oss-120b (both routes) is unavailable with no reset time. The rule's
    first choice for every family is gpt-oss-120b, so each question first costs one refused
    call (HTTP 404), then goes to the route the rule picks among the remaining ones.
    """
    router = load_router()
    family_of = {case: fam for fam, cases in router.FAMILY_CASES.items() for case in cases}
    resources = [dict(r) for r in router.RESOURCES]
    if modified:
        for r in resources:
            if r["id"].endswith("openai/gpt-oss-120b"):
                r["available"], r["reset_minutes"] = False, None
    calls, decisions = [], {}
    for case in QUESTIONS:
        family = family_of[case]
        request = {"difficulty": 1 if family in ("F1", "F3") else 3, "family": family,
                   "use_case": "dashboard", "can_wait": True, "deadline_minutes": 120, "budget_eur": 0.01}
        if modified:
            calls += model_rows(traces, WITHDRAWN, case, modified)
        result = router.choose(request, resources)
        value, route = None, result["action"]
        if result["action"] == "run":
            provider, model = result["resource"].split(":", 1)
            rows = model_rows(traces, (provider, model), case, modified)
            calls += rows
            value = executed_value(rows[-1]) if rows else None
            route = model.split("/")[-1]
        prefix = "gpt-oss-120b refused (404) -> " if modified else ""
        decisions[case] = {"value": value,
                           "detail": f"{family}: {prefix}{route}; check={result['checks']}"}
    return calls, decisions


def cost_line(name, panel, threshold, calls, decisions, reference, prices, limitations):
    attempts = len(calls)
    usage = [r for r in calls if has_usage(r)]
    failures = attempts - len(usage)
    costed = [r for r in usage if prices.get((r["provider"], r["model_requested"]), {}).get("in") is not None]
    subtotal = sum((int(r["tokens_prompt"]) * prices[(r["provider"], r["model_requested"])]["in"]
                    + int(r["tokens_completion"]) * prices[(r["provider"], r["model_requested"])]["out"]) / 1e6
                   for r in costed)
    complete = len(costed) == len(usage)
    natures = sorted({r.get("nature", "") for r in calls if r.get("nature")})
    # Real spend: the native cost field when every answered call carries it; refused calls cost 0.
    natives = [r["cost_native"] for r in usage]
    if not usage and attempts:
        real = "0.000000"  # every call refused before any answer: nothing consumed, HTTP status as proof
    elif natives and all(x != "" for x in natives):
        real = f"{sum(float(x) for x in natives):.6f}"
    else:
        real = "N/A"  # Groq returns no native cost and no dated plan evidence is in the repository
    counts = defaultdict(int)
    for case in QUESTIONS:
        counts[outcome(decisions[case]["value"], reference[case])] += 1
    models = sorted({(r["provider"], r["model_requested"]) for r in calls})
    dated = sorted({f"{m[1]} {prices[m]['in']}/{prices[m]['out']} USD per M ({prices[m]['date']})"
                    for m in models if m in prices and prices[m]["in"] is not None})
    missing = sorted({m[1] for m in models if prices.get(m, {}).get("in") is None})
    return {
        "configuration": name, "panel": panel, "threshold": threshold,
        "nature": " + ".join(natures),
        "attempts": attempts, "access_failures": failures, "known_usage_attempts": len(usage),
        "costed_attempts": len(costed), "coverage": f"{len(costed)}/{len(usage)}",
        "input_tokens": sum(int(r["tokens_prompt"]) for r in usage),
        "output_tokens": sum(int(r["tokens_completion"]) for r in usage),
        "api_equivalent_usd": f"{subtotal:.8f}" if complete else "N/A",
        "api_equivalent_known_subtotal_usd": f"{subtotal:.8f}",
        "api_equivalent_per_question_usd": f"{subtotal / 20:.8f}" if complete else "N/A",
        "real_spend_usd": real,
        "correct": counts["correct"], "incorrect": counts["incorrect"], "no_answer": counts["no_answer"],
        "price_date": "; ".join(dated + [f"{m}: no dated paid route for the exact model (N/A)" for m in missing]) or "none",
        "price_source": "td3/day-prices.csv (console.groq.com/docs/models, 2026-12-02)" if dated else "td3/day-prices.csv",
        "trace_files": "; ".join(sorted({r["source_file"] for r in calls})),
        "limitations": limitations,
    }


def build(modified):
    traces, reference, families, prices = load_inputs()
    vote = load_vote()
    td2_panel = [M_120B, M_COHERE, M_QWEN]
    day_panel = [M_120B, M_20B, M_DAY]
    lines, all_decisions = [], {}
    configs = [
        ("gpt-oss-20b alone", "openai/gpt-oss-20b", "1 of 1", lambda: single(traces, M_20B, modified),
         "3 HTTP 429 refused calls kept (C18 x2, C20 x1)"),
        ("gpt-oss-120b alone", "openai/gpt-oss-120b", "1 of 1", lambda: single(traces, M_120B, modified),
         "4 TLS failures before any HTTP response kept (traces-A.csv, C01 and C03 x2)" if not modified
         else "model withdrawn: 20 refused calls, HTTP 404"),
        ("day model alone", "inclusionai/ling-3.0-flash-sante:free", "1 of 1", lambda: single(traces, M_DAY, modified),
         "replayed lines (original run 2026-09-25); no paid route for the exact model -> N/A"),
        ("TD 2 quorum 2-of-3", "gpt-oss-120b, cohere/north-mini-code:free, qwen/qwen3.8-27b", "2 of 3",
         lambda: quorum(traces, td2_panel, 2, vote, modified),
         "cohere has no dated paid route -> total N/A; 5 qwen HTTP 429 kept"),
        ("day quorum 2-of-3", "gpt-oss-120b, gpt-oss-20b, inclusionai/ling-3.0-flash-sante:free", "2 of 3",
         lambda: quorum(traces, day_panel, 2, vote, modified),
         "day model replayed and not priced -> total N/A; gpt-oss-120b and 20b share a family"),
        ("TD 2 routing rule", RULE_TEXT, "first model per family, fallback in rule", lambda: routing(traces, modified),
         "TD 2 rule replayed on traces; check per the rule (dashboard: none when the route is 100% on the family)"),
    ]
    for name, panel, threshold, run, limits in configs:
        calls, decisions = run()
        lines.append(cost_line(name, panel, threshold, calls, decisions, reference, prices, limits))
        all_decisions[name] = decisions
    return lines, all_decisions, reference


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--modified", action="store_true", help="apply the modified case: gpt-oss-120b withdrawn")
    args = parser.parse_args()
    lines, decisions, reference = build(args.modified)
    stem = "modified-case" if args.modified else "configuration"
    table = ROOT / "td3" / f"{stem}-table.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(lines)
    detail = ROOT / "td3" / f"{stem}-decisions.csv"
    with open(detail, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["configuration", "case_id", "value", "reference", "outcome", "detail"])
        for name, per_case in decisions.items():
            for case in QUESTIONS:
                d = per_case[case]
                writer.writerow([name, case, "" if d["value"] is None else d["value"], reference[case],
                                 outcome(d["value"], reference[case]), d["detail"]])
    for line in lines:
        assert line["correct"] + line["incorrect"] + line["no_answer"] == 20, line["configuration"]
        print(f"{line['configuration']:<22} att={line['attempts']:>3} fail={line['access_failures']:>2} "
              f"cov={line['coverage']:>6} in={line['input_tokens']:>6} out={line['output_tokens']:>6} "
              f"api={line['api_equivalent_usd']:>9} sub={line['api_equivalent_known_subtotal_usd']} "
              f"real={line['real_spend_usd']:>8} C/I/N={line['correct']}/{line['incorrect']}/{line['no_answer']}")
    print(f"written: {table.relative_to(ROOT)} and {detail.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
