---
license: apache-2.0
base_model:
  - convaiinnovations/laya-multilingual
  - jhu-clsp/mmBERT-base
tags: [laya, routing, model-selection, multilingual, mmbert]
---

# laya-router-opencode-go

> **This is the capability-first, 27-option router**: labels pick the best-fit
> model regardless of price. For capped subscription plans (OpenCode Go),
> where the monthly allowance is the budget, use
> [`laya-router-opencode-go-frugal`](https://huggingface.co/crymfox/laya-router-opencode-go-frugal)
> — the same job re-labeled allowance-first over 12 models, at 4.16× lower
> allowance burn. Trained 2026-12-04; some catalog entries have since left the
> live endpoint (e.g. `hy3`, removed 2026-12-07) — gate picks against the live
> catalog at serving time.

A fine-tune of Laya's multilingual checkpoint for one job: given a user prompt,
pick the single OpenCode Go model that should answer it — a K-way choice over a
fixed 27-model catalog, with capability-first model descriptions (what each
model is good at, no cost/allowance policy in the labels). Part of
[Laya](https://github.com/NandhaKishorM/laya), a local decision engine; routing
runs on-device, no hosted service.

## Base model

Fine-tuned from
[`convaiinnovations/laya-multilingual`](https://huggingface.co/convaiinnovations/laya-multilingual) —
the same weights as the `multilingual` subfolder of
[`convaiinnovations/laya`](https://huggingface.co/convaiinnovations/laya) that
`--base multilingual` downloads, at revision
`d271d5625fc09acfb6e28398584275fdbec9134f` (2026-12-02). Its encoder is
[`jhu-clsp/mmBERT-base`](https://huggingface.co/jhu-clsp/mmBERT-base)
(ModernBERT, 322M, MIT). Trained full fine-tune on Kaggle free 2×T4
(2026-12-04) with `laya-train`, RLCD loss, 24 epochs, on a 552-row / 23-category
teacher set with capability-first model descriptions and the 27-option
question (`questions.json`, `head_max_len=512`).

## Evaluation

- Held-out 167 rows: choice accuracy **0.6886** (ECE 0.1605); the base
  checkpoint scores 0.0659 on the same rows (random = 1/27 = 0.0370).
- Live 29-prompt check against the teacher policy: **86.2%** (25/29), 16
  distinct models picked, no collapse (base: 2/29).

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
  "state": "Design a URL shortener that handles 100M redirects per day.",
  "questions": { ...the questions.json contents... }
}'
```

`POST /v1/systemone` with `"model": "router"` and the `questions.json` contents
as `questions`. Full deploy/eval loop: `routing/README.md` in the Laya repo.
