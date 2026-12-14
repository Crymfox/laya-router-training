---
license: apache-2.0
base_model:
  - convaiinnovations/laya-multilingual
  - jhu-clsp/mmBERT-base
tags: [laya, routing, model-selection, multilingual, mmbert, frugal, cost-aware]
---

# laya-router-opencode-go-frugal

A fine-tune of Laya's multilingual checkpoint for one job: given a user prompt,
pick the single OpenCode Go model that should answer it — a K-way choice over a
fixed **12-model** catalog, **allowance-first**: labels are re-balanced on
burn (input price ÷ monthly cap, per 1M tokens), so everyday work lands on
cheap models and premium models appear only where a capability-critical
category earns them. This is the sibling of
[`laya-router-opencode-go`](https://huggingface.co/crymfox/laya-router-opencode-go),
the capability-first 27-option router: that one picks the best fit regardless
of price; this one exists for **capped subscription plans** (OpenCode Go),
where the allowance — not the price — is the budget. Part of
[Laya](https://github.com/NandhaKishorM/laya), a local decision engine;
routing runs on-device, no hosted service.

## Base model

Fine-tuned from
[`convaiinnovations/laya-multilingual`](https://huggingface.co/convaiinnovations/laya-multilingual) —
the same weights as the `multilingual` subfolder of
[`convaiinnovations/laya`](https://huggingface.co/convaiinnovations/laya) that
`--base multilingual` downloads, at revision
`d271d5625fc09acfb6e28398584275fdbec9134` (2026-12-02). Its encoder is
[`jhu-clsp/mmBERT-base`](https://huggingface.co/jhu-clsp/mmBERT-base)
(ModernBERT, 322M, MIT). Trained full fine-tune on Kaggle free 2×T4
(2026-12-06) with `laya-train`, RLCD loss, 24 epochs, on the 606-row /
23-category teacher with the 12-option question (`questions.json`,
`head_max_len=256` — the 12-option head renders in 250 tokens).

## Evaluation

- Held-out 167 rows (the same states as the capability-first eval, re-labeled
  under the allowance policy): choice accuracy **0.8024** (ECE 0.0951); the
  base checkpoint scores ~0.2156 zero-shot on the same labels
  (random = 1/12 = 0.083).
- **Mean allowance burn 0.00731 per 1M tokens** across those picks, vs
  0.03036 for the capability-first router on the same 167 states — a
  **4.16× reduction** (burn = input price ÷ monthly cap: the
  allowance-normalized cost of a pick).
- Live 29-prompt check against the teacher policy: **23/29 (79.3%)**,
  decisions 243–353 ms on a GTX 1050.

## The label policy (12 options)

| tier | models | when it is picked |
| --- | --- | --- |
| cheap (≤ 0.0075/M) | `hy4-flash`, `deepseek-v4.1-flash`, `glm-5.3-flash`, `mimo-v2.6-flash`, `qwen3.7-plus`, `minimax-m3.1-flash`, `qwen3.8-flash` | everyday work: chat, extraction, email, summaries, creative, translation, triage, simple code, devops, logs, frontend |
| workhorse (0.007/M) | `glm-5.3` | plans, migrations, system design |
| mid (0.005/M) | `minimax-m3` | repo-scale design reviews, cross-service debug chains |
| mid (0.0139/M) | `hy4` | proofs, algorithms, long documents, repo-level hard code |
| premium (0.044/M) | `deepseek-v4-pro` | hard security audits only |

## Caveats

- **`hy3` left the live catalog on 2026-12-07**, after this training run: it
  remains a dead option here — gate it at serving time (the Hermes
  laya-router plugin vetoes it automatically via its cost table) or retrain
  without it. A successor checkpoint without hy3 is planned.
- Serve **only** with the bundled `questions.json` (12 options): the
  checkpoint's option markers are trained for exactly this question; a
  different option list degrades decisions silently.
- Switch economics — sticky sessions, allowance-normalized switch gating —
  live in the Hermes plugin (`routing/hermes-laya-router` in the Laya repo),
  not in this checkpoint.

## Usage

Serve with Laya's HTTP server and always ask the training question
(`questions.json`, shipped in this repo).

**With the Laya repo's compose stack:** unpack the downloaded files anywhere
(e.g. `./routing-checkpoint`) and mount that directory into the `laya-serve`
container — the mount target `/models/router` is the path
`LAYA_EXTRA_MODELS` registers:

```yaml
# compose stack, laya-serve service
    volumes:
      - ./routing-checkpoint:/models/router:ro
    environment:
      LAYA_EXTRA_MODELS: '{"router": "/models/router"}'
      LAYA_PRELOAD: "1"   # build at startup; without it the first request lazy-loads the checkpoint
```

Then ask it the training question:

```bash
curl -s localhost:8000/v1/systemone -H 'content-type: application/json' -d '{
  "model": "router",
  "state": "Explain Rust lifetimes to someone who knows Python.",
  "questions": { ...the questions.json contents... }
}'
```

`POST /v1/systemone` with `"model": "router"` and the `questions.json` contents
as `questions`. Full deploy/eval loop, the drift checker, and the cost-aware
acceptance script live in `routing/README.md` in the Laya repo.
