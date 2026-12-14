#!/usr/bin/env python3
"""Diff the trained shortlist in questions.json against the live OpenCode Go catalog.

  Membership checks (live, every run):
  CRITICAL - a trained label is missing, no longer type=chat, or flagged
              training=true (404 risk / policy violation)
  DRIFT    - live routable chat models absent from the shortlist and not
              deliberately skipped (retrain due)

  Routable models listed in DELIBERATELY_SKIPPED below are treated as
  explained, not actionable: they were ratified out of the shortlist with the
  recorded one-line reason (Phase-2 cost-aware retrain, 2026-12-06). A model
  leaving that list still requires a retrain decision.

Policy checks (vs catalog-baseline.json, recorded with --update-baseline):
  CHANGED  - price / monthly allowance / context of a trained label moved since
             the baseline was recorded; the teacher policy was distilled from
             those numbers, so a change means the labels deserve a retrain

Exit codes: 0 clean, 1 drift or policy change, 2 critical, 3 fetch/usage error.
Stdlib only. Run:  python3 check_model_drift.py [--update-baseline]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_QUESTIONS = HERE / "questions.json"
DEFAULT_BASELINE = HERE / "catalog-baseline.json"
DEFAULT_URL = "https://opencode.ai/inference/go/v1/models"

# metadata the teacher policy was built on: price, allowance headroom, context
POLICY_KEYS = ("input_price", "output_price", "context", "monthly_usage")

# Routable catalog models deliberately excluded from the shortlist, with the
# ratified justification. Phase-2 cost-aware retrain (2026-12-06): burn =
# input price / monthly cap, per 1M tokens; premium survives only where a
# capability-critical category earns it.
DELIBERATELY_SKIPPED: dict[str, str] = {
    "subq-savant-1.4-free": "free limited-time offer, not ZDR; label rot risk",
    "gemini-4-argon": "proof -> hy4; 0.267/M burn was ~53% of total",
    "glm-5.4": "0.093/M burn, 0/6 recall run-1; security pairs -> ds-pro, chains -> m3",
    "grok-4.7": "code-hard pairs -> hy4; 0.133/M burn",
    "kimi-k3": "strictly worse than kimi-k3.1-pro, itself dropped",
    "kimi-k3.1-pro": "long-doc -> hy4; 0.033/M burn",
    "longcat-2.5": "devops pairs -> ds-flash; mixed-negative community reports",
    "minimax-m4": "analytics pairs -> m3.1-flash; 0.053/M burn, unproven at release",
    "mimo-v2.6-pro": "summarize pairs -> glm-5.3-flash; AA 30 (vendor claimed 46)",
    "qwen3.8-max": "dominated by qwen4-max, itself dropped",
    "qwen4-max": "frontend -> m3.1-flash; 0.100/M burn",
    "step-5": "agentic-plan -> glm-5.3; 0.067/M burn",
    "gpt-5.6-luna": "creative-writing -> glm-5.3-flash; no unique niche",
    "gpt-6-luna": "ambiguous -> glm-5.3-flash; no unique niche",
    "claude-haiku-5-5": "classify-meta -> glm-5.3-flash; 0/6 recall run-1",
    "hy4-preview": "superseded by official hy4",
}


def fetch(url: str, timeout: float) -> dict:
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "laya-check_model_drift/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def policy_meta(m: dict) -> dict:
    text = ((m.get("cost") or {}).get("text") or {})
    go = m.get("go") or {}
    return {
        "input_price": (text.get("input") or {}).get("price"),
        "output_price": (text.get("output") or {}).get("price"),
        "context": (m.get("limit") or {}).get("context"),
        "monthly_usage": go.get("monthly_usage"),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--questions", default=str(DEFAULT_QUESTIONS), help="trained questions file")
    ap.add_argument("--baseline", default=str(DEFAULT_BASELINE), help="policy baseline file")
    ap.add_argument("--url", default=DEFAULT_URL, help="models endpoint")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--update-baseline", action="store_true",
                    help="record current price/allowance/context of trained labels")
    args = ap.parse_args()

    with open(args.questions, encoding="utf-8") as f:
        trained = set(json.load(f)["target_model"]["criteria"])

    try:
        body = fetch(args.url, args.timeout)
    except (urllib.error.URLError, OSError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        print("fetch failed: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 3
    if not isinstance(body, dict) or not isinstance(body.get("data"), list) or not body.get("data"):
        print("unexpected response shape from %s (no usable data[])" % args.url, file=sys.stderr)
        return 3

    by_id = {m.get("id"): m for m in body["data"] if isinstance(m, dict) and m.get("id")}
    if not by_id:
        print("response contains no model ids from %s" % args.url, file=sys.stderr)
        return 3
    routable = {
        mid for mid, m in by_id.items()
        if m.get("type") == "chat" and not (m.get("go") or {}).get("training", False)
    }

    print("%s: %d trained labels" % (Path(args.questions).name, len(trained)))
    print("live endpoint: %d models, %d routable chat (type=chat, training=false)"
          % (len(by_id), len(routable)))

    critical: list[str] = []
    for label in sorted(trained):
        m = by_id.get(label)
        if m is None:
            critical.append("%s: not in the live catalog (requests would 404)" % label)
        elif m.get("type") != "chat":
            critical.append("%s: type=%s, not chat" % (label, m.get("type")))
        elif (m.get("go") or {}).get("training", False):
            critical.append("%s: flagged training=true (never routable)" % label)

    drift = sorted(routable - trained - set(DELIBERATELY_SKIPPED))
    skipped_live = sorted(set(DELIBERATELY_SKIPPED) & routable)

    # --- policy baseline: did price/allowance/context move since we recorded? ---
    changed: list[str] = []
    baseline_path = Path(args.baseline)
    if args.update_baseline:
        recorded = {mid: policy_meta(by_id[mid]) for mid in sorted(trained) if mid in by_id}
        payload = {
            "url": args.url,
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "models": recorded,
        }
        baseline_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n",
                                 encoding="utf-8")
        print("\npolicy baseline recorded for %d trained labels -> %s"
              % (len(recorded), baseline_path))
    elif baseline_path.exists():
        try:
            base = json.loads(baseline_path.read_text(encoding="utf-8"))
            base_models = base.get("models") or {}
        except (OSError, ValueError) as exc:
            print("baseline unreadable (%s); re-run with --update-baseline" % exc,
                  file=sys.stderr)
            base_models = {}
        for label in sorted(trained):
            old = base_models.get(label)
            if not old or label not in by_id:
                continue
            cur = policy_meta(by_id[label])
            diffs = ["%s %s -> %s" % (k, old.get(k), cur.get(k))
                     for k in POLICY_KEYS if old.get(k) != cur.get(k)]
            if diffs:
                changed.append("%s: %s" % (label, "; ".join(diffs)))
    else:
        print("\nno policy baseline yet: run with --update-baseline to start tracking "
              "price/allowance/context changes", file=sys.stderr)

    if critical:
        print("\nCRITICAL (%d):" % len(critical))
        for line in critical:
            print("  - " + line)
    if changed:
        print("\nPOLICY CHANGED (%d trained labels vs baseline):" % len(changed))
        for line in changed:
            print("  - " + line)
    if drift:
        print("\nDRIFT (%d routable chat models not in the shortlist):" % len(drift))
        for mid in drift:
            released = by_id[mid].get("release_date") or "?"
            print("  - %s (released %s)" % (mid, released))
    if skipped_live:
        print("\nSKIPPED (%d routable, deliberately excluded — see DELIBERATELY_SKIPPED):"
              % len(skipped_live))
        for mid in skipped_live:
            print("  - %s (%s)" % (mid, DELIBERATELY_SKIPPED[mid]))

    if critical:
        print("\nfix questions.json / retrain before routing on these labels")
        return 2
    if changed or drift:
        print("\nshortlist is stale: consider a retrain with the new models/metadata")
        return 1
    print("\nOK: all %d trained labels live, routable, policy metadata unchanged"
          % len(trained))
    if skipped_live:
        print("...plus %d deliberately skipped routable models (justified above)"
              % len(skipped_live))
    return 0


if __name__ == "__main__":
    sys.exit(main())
