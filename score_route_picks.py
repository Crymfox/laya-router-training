#!/usr/bin/env python3
"""Score laya-route-eval.sh raw output against the teacher policy.

`laya-route-eval.sh` prints picks but does not score them. The expected label for
each of its 29 prompts lives in `router-eval.jsonl` (the same prompts, verbatim,
under `expected`); this joins the raw JSONL to those labels and reports per-task
right/wrong, overall accuracy and the pick distribution.

    CRITERIA_FILE=questions.json CHECKPOINTS="router" ../laya-route-eval.sh
    python3 score_route_picks.py

Options:
    path                raw JSONL from the script (default /tmp/laya-eval-raw.jsonl)
    --min-accuracy N    exit 1 when any checkpoint scores below N (for CI-style use)

The held-out quality number is separate: `eval_checkpoint.py` on the full 161-row
split. This script is the live-server spot check on the 29 original prompts.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE / "router-eval.jsonl"
DEFAULT_RAW = Path("/tmp/laya-eval-raw.jsonl")


def expected_by_state(path: Path) -> dict[str, str]:
    """state text -> expected label, from the labelled eval split."""
    labels: dict[str, set[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        row = json.loads(line)
        labels.setdefault(row["state"], set()).update(row["expected"].values())
    out: dict[str, str] = {}
    for state, labs in labels.items():
        if len(labs) != 1:
            raise SystemExit("router-eval.jsonl: state %r has conflicting labels %s"
                             % (state[:60], sorted(labs)))
        out[state] = next(iter(labs))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("raw", nargs="?", default=str(DEFAULT_RAW),
                    help="raw JSONL written by laya-route-eval.sh")
    ap.add_argument("--min-accuracy", type=float, default=None,
                    help="exit 1 if any checkpoint scores below this")
    args = ap.parse_args()

    raw_path = Path(args.raw)
    if not raw_path.is_file():
        print("no raw output at %s -- run laya-route-eval.sh first" % raw_path, file=sys.stderr)
        return 2
    if not EVAL.is_file():
        print("missing %s" % EVAL, file=sys.stderr)
        return 2

    expected = expected_by_state(EVAL)
    rows = [json.loads(line) for line in raw_path.read_text(encoding="utf-8").splitlines()
            if line.strip()]

    by_ckpt: dict[str, list[dict]] = {}
    unlabeled = 0
    for r in rows:
        state = r.get("state")
        if state not in expected:
            unlabeled += 1
            continue
        r["_expected"] = expected[state]
        by_ckpt.setdefault(r.get("asked") or "?", []).append(r)
    if not by_ckpt:
        print("no labeled rows in %s (missing `state`? re-run laya-route-eval.sh)" % raw_path,
              file=sys.stderr)
        return 2

    failed = False
    for ckpt, items in sorted(by_ckpt.items()):
        correct = sum(1 for r in items if r["answers"]["target_model"]["choice"] == r["_expected"])
        acc = correct / len(items)
        print("[%s] accuracy %.4f  (%d/%d)" % (ckpt, acc, correct, len(items)))
        print("  %-3s %-16s %-22s %-22s %s" % ("#", "case", "expected", "pick", "conf"))
        for i, r in enumerate(items, 1):
            a = r["answers"]["target_model"]
            ok = a["choice"] == r["_expected"]
            print("  %-3d %-16s %-22s %-22s %-6s %s"
                  % (i, r["case"], r["_expected"], a["choice"],
                     a.get("confidence", "n/a"), "ok" if ok else "MISS"))
        dist = Counter(r["answers"]["target_model"]["choice"] for r in items)
        print("  picks: " + "  ".join("%s x%d" % (k, v) for k, v in dist.most_common()))
        if args.min_accuracy is not None and acc < args.min_accuracy:
            failed = True
            print("  FAIL: below --min-accuracy %g" % args.min_accuracy)
        print()
    if unlabeled:
        print("note: %d row(s) had no expected label in %s" % (unlabeled, EVAL))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
