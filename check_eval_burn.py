#!/usr/bin/env python3
"""Mean allowance burn of a router eval report (Phase-2 acceptance check).

Burn = input price / monthly cap, per 1M tokens — the allowance-normalized
cost of a pick. Run against `router_eval_report.json` from a finished eval:

    python3 check_eval_burn.py kaggle-out/router_eval_report.json

Baseline (run-1 checkpoint, 27-option teacher, same 167 states):
mean pick-burn 0.0304. Phase-2 acceptance: mean pick-burn <= 0.010.

Exit 0 pass, 1 breach, 2 unreadable input.
Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_COSTS = HERE / "hermes-laya-router" / "model-costs.json"
BASELINE_PICK_BURN = 0.03036   # run-1, 167 states, 27-option teacher
DEFAULT_MAX = 0.010


def load_costs(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    models = data.get("models") or {}
    costs = {}
    for mid, m in models.items():
        cap = m.get("cap")
        price = m.get("input")
        if cap and price is not None:
            costs[mid] = price / cap
    return costs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("report", help="router_eval_report.json from laya-evals")
    ap.add_argument("--costs", default=str(DEFAULT_COSTS),
                    help="model-costs.json (price/cap per model)")
    ap.add_argument("--max", type=float, default=DEFAULT_MAX,
                    help="mean pick-burn acceptance bar (default %.4f)" % DEFAULT_MAX)
    args = ap.parse_args()

    try:
        rep = json.loads(Path(args.report).read_text(encoding="utf-8"))
        costs = load_costs(Path(args.costs))
    except (OSError, ValueError) as exc:
        print("unreadable input: %s" % exc, file=sys.stderr)
        return 2

    cases = rep.get("cases") or []
    if not cases:
        print("report has no cases[]", file=sys.stderr)
        return 2

    picks = Counter()
    expected = Counter()
    unknown = set()
    pick_burns = []
    n_correct = 0
    for c in cases:
        pick = (c.get("answer") or {}).get("choice")
        exp = c.get("expected")
        if c.get("correct"):
            n_correct += 1
        picks[pick] += 1
        expected[exp] += 1
        b = costs.get(pick)
        if b is None:
            unknown.add(pick)
        else:
            pick_burns.append(b)

    def mean_burn(counter: Counter) -> float:
        vals = [burn for m, n in counter.items() if (burn := costs.get(m)) is not None
                for _ in range(n)]
        return sum(vals) / len(vals) if vals else 0.0

    mean_pick = sum(pick_burns) / len(pick_burns) if pick_burns else 0.0
    mean_exp = mean_burn(expected)

    print("picks over %d cases (accuracy %.4f):" % (len(cases), n_correct / len(cases)))
    for m, n in picks.most_common():
        b = costs.get(m)
        print("  %-24s x%-3d burn=%s" % (m, n, "%.4f" % b if b is not None else "?"))
    if unknown:
        print("WARNING: picks missing from the cost table: %s" % ", ".join(sorted(unknown)))

    print("\nmean pick-burn:     %.5f /M tokens" % mean_pick)
    print("mean expected-burn: %.5f /M (reference)" % mean_exp)
    print("run-1 baseline:     %.5f /M -> %.2fx reduction"
          % (BASELINE_PICK_BURN, BASELINE_PICK_BURN / mean_pick if mean_pick else 0))
    print("acceptance: mean pick-burn <= %.4f" % args.max)

    if unknown:
        print("\nFAIL: unknown-burn picks present; refresh model-costs.json", file=sys.stderr)
        return 1
    if mean_pick > args.max:
        print("\nFAIL: mean pick-burn %.5f > %.4f" % (mean_pick, args.max), file=sys.stderr)
        return 1
    print("\nPASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
