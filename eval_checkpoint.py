#!/usr/bin/env python3
"""Run Laya's eval harness against a local routing checkpoint.

`laya-evals --model` only resolves registered checkpoint names, so a fine-tune
in a plain directory needs the Router's `models=` registration first. This does
exactly that and nothing else.

Usage:
    python3 eval_checkpoint.py router-eval.jsonl ./routing-checkpoint
    python3 eval_checkpoint.py router-eval.jsonl ./routing-checkpoint \\
        --device cpu --json report.json

For the base checkpoints the CLI is enough:
    laya-evals run router-eval.jsonl --model multilingual --device cpu
"""
from __future__ import annotations

import argparse
import json
import sys


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dataset", help="JSONL with state/questions/expected rows")
    ap.add_argument("checkpoint", help="local checkpoint directory (laya-train --out)")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--batch-size", type=int, default=None)
    ap.add_argument("--json", dest="json_out", help="write the full report JSON here")
    args = ap.parse_args()

    try:
        import laya
        from laya import evals
        from laya.evals_cli import RouterRunner
    except ImportError as err:
        if "torch" in str(err).lower():
            print("PyTorch is required; run this inside the Laya container:\n"
                  "  docker cp %s laya-laya-serve-1:/tmp/ && "
                  "docker exec laya-laya-serve-1 python /tmp/eval_checkpoint.py ..." % args.dataset,
                  file=sys.stderr)
            return 2
        raise

    router = laya.Router(device=args.device, preload=False,
                         models={"router": args.checkpoint})
    dataset = evals.Dataset.from_jsonl(args.dataset)
    # Pin every example to the registered checkpoint, the way `laya-evals --model` does
    # (evals_cli sets example.model on each row). The dataset rows carry no `model`, and
    # Router.predict(model=None) runs the routing policy over its built-ins -- a run scored
    # english/multilingual base instead of this fine-tune (4.97% vs 80.75% accuracy).
    for example in dataset.examples:
        example.model = "router"
    report = evals.evaluate(
        RouterRunner(router), dataset,
        evaluators=evals.default_evaluators(),
        batch_size=args.batch_size, on_error="fail",
        config={"dataset": args.dataset, "model": "router", "device": args.device},
    )
    for name in sorted(report.overall):
        print("%-18s %.4f" % (name, report.overall[name]))
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(report.to_json(), f, indent=2)
        print("report ->", args.json_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
