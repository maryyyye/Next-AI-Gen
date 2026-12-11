#!/usr/bin/env python3
"""Offline TD2 analysis of the consolidated TD1 traces; never calls an API."""
import argparse
import csv
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PANEL_3 = [
    ("groq", "openai/gpt-oss-120b"),
    ("openrouter", "cohere/north-mini-code:free"),
    ("groq", "qwen/qwen3.8-27b"),
]
PANEL_5 = [
    ("groq", "openai/gpt-oss-120b"),
    ("groq", "openai/gpt-oss-20b"),
    ("openrouter", "cohere/north-mini-code:free"),
    ("groq", "qwen/qwen3.8-27b"),
    ("openrouter", "dots-studio/dots-3-note-preview:free"),
]


def load_vote():
    spec = importlib.util.spec_from_file_location("student_skeleton", HERE / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def load_latest(path):
    latest = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["nature"] == "real":
                key = (row["provider"], row["model_requested"], row["case_id"])
                if key not in latest or row["date_utc"] > latest[key]["date_utc"]:
                    latest[key] = row
    return latest


def make_proposals(latest, case_id, panel):
    proposals = []
    for provider, model in panel:
        row = latest.get((provider, model, case_id), {})
        executed = row.get("verdict") in {"correct", "incorrect"} and row.get("value") not in {None, ""}
        proposals.append(SimpleNamespace(
            provider=provider,
            model_requested=model,
            value=int(row["value"]) if executed else None,
            verdict="executed" if executed else "error",
        ))
    return proposals


def decision(vote, latest, case_id, panel, quorum):
    return vote(make_proposals(latest, case_id, panel), quorum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traces", type=Path, default=ROOT / "traces-td1.csv")
    parser.add_argument("--references", type=Path, default=ROOT / "reference-td1.csv")
    args = parser.parse_args()

    latest = load_latest(args.traces)
    with args.references.open(encoding="utf-8-sig", newline="") as handle:
        references = {row["case_id"]: int(row["revenue_cents"]) for row in csv.DictReader(handle)}
    with (HERE / "questions-td1.json").open(encoding="utf-8") as handle:
        questions = json.load(handle)["questions"]
    vote = load_vote()

    families = {
        "period": "F1",
        "age on a reference date": "F2",
        "age at the time of the order": "F2b",
        "product list": "F3",
        "period + age on a reference date": "F1+F2",
        "age on a reference date + product list": "F2+F3",
        "period + age on a reference date + product list": "F1+F2+F3",
        "period + age at the time of the order": "F1+F2b",
    }
    question_family = {q["id"]: families[q["type"]] for q in questions}
    print("# Rows: {}, unique real cells: {}".format(sum(1 for _ in csv.DictReader(args.traces.open(encoding="utf-8-sig"))), len(latest)))
    print("\n## Vote table (reference used only after decision)")
    print("case | reference | 2/3 decision (votes) | matches? | 3/5 decision (votes) | matches?")
    decisions = {}
    for question in questions:
        case_id = question["id"]
        result_23 = decision(vote, latest, case_id, PANEL_3, 2)
        result_35 = decision(vote, latest, case_id, PANEL_5, 3)
        decisions[case_id] = (result_23, result_35)
        format_result = lambda result: (
            f"{result['value']} ({result['votes']})" if result["consensus"]
            else f"abstain ({result['votes']} max)"
        )
        matches_23 = result_23["value"] == references[case_id] if result_23["consensus"] else None
        matches_35 = result_35["value"] == references[case_id] if result_35["consensus"] else None
        print(f"{case_id} | {references[case_id]} | {format_result(result_23)} | {matches_23} | "
              f"{format_result(result_35)} | {matches_35}")

    print("\n## Different decisions")
    differences = []
    for question in questions:
        case_id = question["id"]
        result_23, result_35 = decisions[case_id]
        if (result_23["consensus"], result_23["value"]) != (result_35["consensus"], result_35["value"]):
            differences.append(case_id)
            print(f"{case_id}: 2/3={result_23}; 3/5={result_35}")
            for provider, model in PANEL_5:
                row = latest.get((provider, model, case_id), {})
                print(f"  {provider}:{model}: value={row.get('value') or 'None'}; "
                      f"verdict={row.get('verdict') or 'missing'}")
    if not differences:
        print("None")

    print("\n## Final per-model TD1 correct/total by family")
    model_names = sorted({(provider, model) for provider, model, _ in latest})
    for provider, model in model_names:
        label = f"{provider}:{model}"
        print(label)
        for family in dict.fromkeys(question_family.values()):
            case_ids = [case_id for case_id, value in question_family.items() if value == family]
            results = [latest.get((provider, model, case_id), {}) for case_id in case_ids]
            correct = [row["case_id"] for row in results if row.get("verdict") == "correct"]
            print(f"  {family}: {len(correct)}/{len(case_ids)} ({len(correct)/len(case_ids):.0%}); "
                  f"correct={','.join(correct) or '-'}; cases={','.join(case_ids)}")

    print("\n## Repeated identical incorrect values in current traces")
    incorrect = defaultdict(list)
    for (_, _, case_id), row in latest.items():
        if row.get("verdict") == "incorrect" and row.get("value"):
            incorrect[(case_id, row["value"])].append(row)
    repeated = [(key, rows) for key, rows in incorrect.items() if len(rows) >= 2]
    if not repeated:
        print("None")
    for (case_id, value), rows in repeated:
        print(case_id, value, [(row["provider"], row["model_requested"], row["reference"]) for row in rows])

    print("\n## C11 live-trace details")
    for provider, model in PANEL_5:
        row = latest.get((provider, model, "C11"), {})
        print(f"{provider}:{model}: value={row.get('value') or 'None'}; verdict={row.get('verdict') or 'missing'}")
    print("The historical DEMO-SQL-C11 zero/zero replay is not merged into these real traces.")


if __name__ == "__main__":
    main()
