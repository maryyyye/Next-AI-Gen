#!/usr/bin/env python3
"""Supplied SYNTHETIC case DEMO-VOTE (TD 2 statement): not model output, not shop data.

One invented sale on 2026-01-01 for 100 cents. Period asked: 1 Jan inclusive to 2 Jan exclusive.
Two proposals use a strict lower bound (>), one uses the inclusive bound (>=).
Run: python td3/demo_vote.py
"""
import sqlite3
from types import SimpleNamespace
import importlib.util, sys
from pathlib import Path

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE sales (sale_date TEXT, amount_cents INTEGER)")
db.execute("INSERT INTO sales VALUES ('2026-01-01', 100)")
strict = "SELECT COALESCE(SUM(amount_cents), 0) FROM sales WHERE sale_date > '2026-01-01' AND sale_date < '2026-01-02'"
inclusive = "SELECT COALESCE(SUM(amount_cents), 0) FROM sales WHERE sale_date >= '2026-01-01' AND sale_date < '2026-01-02'"
v_strict, v_incl = db.execute(strict).fetchone()[0], db.execute(inclusive).fetchone()[0]
print(f"strict lower bound  (>)  -> {v_strict} cents")
print(f"inclusive bound     (>=) -> {v_incl} cents  (independent reference: 100)")

spec = importlib.util.spec_from_file_location("sk", Path(__file__).resolve().parent.parent / "kit-td1" / "skeleton-multi-llm-en.py")
sk = importlib.util.module_from_spec(spec); sys.modules["sk"] = sk; spec.loader.exec_module(sk)
panel = [("groq", "openai/gpt-oss-120b"), ("openrouter", "cohere/north-mini-code:free"), ("groq", "qwen/qwen3.8-27b")]
props = [SimpleNamespace(provider=p, model_requested=m, value=v, verdict="executed")
         for (p, m), v in zip(panel, [v_strict, v_strict, v_incl])]
print("2-of-3 vote:", sk.Orchestrateur.vote_k_sur_n(None, props, 2), "-> wrong consensus (0 vs reference 100)")
