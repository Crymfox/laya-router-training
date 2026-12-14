#!/usr/bin/env python3
"""Regenerate routing/hermes-laya-router/model-costs.json from the live OpenCode Go catalog.

The laya-router plugin prices model switches with this table: a switch
abandons a warm model-keyed prompt cache, so the next request re-reads the
whole context at the target's full input price. Prices, caps and training
flags move with the catalog, so refresh this file alongside
`check_model_drift.py` whenever that checker reports policy changes.

Stdlib only. Run:  python3 gen_model_costs.py [--output PATH] (default output:
the nested hermes-laya-router plugin checkout's model-costs.json)
Exit codes: 0 wrote the file, 3 fetch/usage error.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_URL = "https://opencode.ai/inference/go/v1/models"
DEFAULT_OUT = HERE / "hermes-laya-router" / "model-costs.json"


def fetch(url: str, timeout: float) -> dict:
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "laya-gen_model_costs/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect(data: dict) -> dict:
    """Chat models only: decision/embedding entries never appear in a routing choice."""
    models: dict[str, dict] = {}
    for entry in data.get("data", []):
        if entry.get("type") != "chat":
            continue
        text = ((entry.get("cost") or {}).get("text") or {})
        inp = (text.get("input") or {})
        cache_read = (inp.get("cache") or {}).get("read")
        output = (text.get("output") or {})
        go = entry.get("go") or {}
        usage = go.get("monthly_usage") or {}
        models[str(entry.get("id"))] = {
            "input": inp.get("price"),
            "output": output.get("price"),
            "cache_read": cache_read,
            "cap": usage.get("go"),
            "training": bool(go.get("training")),
        }
    return {mid: models[mid] for mid in sorted(models)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--output", default=str(DEFAULT_OUT))
    ap.add_argument("--timeout", type=float, default=30.0)
    args = ap.parse_args()

    try:
        models = collect(fetch(args.url, args.timeout))
    except (urllib.error.URLError, OSError, ValueError, json.JSONDecodeError) as exc:
        print("fetch failed: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 3
    if not models:
        print("catalog returned no chat models", file=sys.stderr)
        return 3

    out_path = Path(args.output)
    payload = {"source": args.url, "models": models}
    out_path.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print("wrote %s (%d chat models)" % (out_path, len(models)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
