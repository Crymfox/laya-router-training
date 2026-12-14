# laya-router-training

Fine-tune Laya to replace Jev for one job — given a user prompt from the
Hermes agent swarm, pick the single OpenCode Go model that should answer it.
The 29-case zero-shot eval (`laya-route-eval.sh` in the Laya repo) failed at
this: mode collapse onto `hy4`, median confidence ~0.13, no capability axis,
1–28% agreement between base checkpoints. This repo holds the dataset, the
teacher, the drift/burn checkers, and the retrain workflow that fixes it.

> **Companion repos**
> - [Laya](https://github.com/NandhaKishorM/laya) — the decision engine:
>   `laya-train`, `laya-serve` (the compose stack), `laya-evals`, and the
>   `laya-route*.sh` scripts. References to `compose*`, `tests/`, and
>   `laya-route*.sh` in these docs mean a checkout of it.
> - [hermes-laya-router](https://github.com/Crymfox/hermes-laya-router) — the Hermes plugin
>   that consumes the trained router: sticky sessions, the allowance-normalized switch
>   gate, metering.
> - Trained checkpoints on HF: `laya-router-opencode-go` (capability-first,
>   27-option) and `laya-router-opencode-go-frugal` (allowance-first,
>   12-option).
>
> **Path note:** some paths in these docs (`compose*`, `tests/`, `routing/`) are quoted
> from the Laya checkout. From this repo's root, drop the `routing/` prefix.

## The teacher policy

Labels are deterministic — a category-to-model mapping distilled from
capability research (SWE-bench, Terminal-Bench, AA Index, BenchLM, KingBench,
vendor specs, plus firsthand reports) — then re-balanced for allowance burn
(Phase-2, 2026-12-06): the Go plan is flat-rate but monthly-capped, so labels
weigh price / monthly cap per 1M tokens alongside capability. Premium survives
only where a capability-critical category earns it (hard security → ds-pro);
everything else lands on the cheapest model proven to handle it. Models that
train on prompts are never routable; every other catalog exit carries its
justification in `check_model_drift.py`'s `DELIBERATELY_SKIPPED`.

| role                                        | label                 | why                                                                                       |
| ------------------------------------------- | --------------------- | ------------------------------------------------------------------------------------------ |
| trivial / everyday, reformat + extraction   | `hy4-flash`           | "follows precise instructions very well" (firsthand); owns chit-chat, trivial-qa, extract |
| simple code, devops, log triage            | `deepseek-v4.1-flash` | daily coding favourite, images, 1M ctx                                                     |
| quick simple code edits / one-liners (pairs) | `mimo-v2.6-flash`   | quick-edit identity; pair owner in code-easy                                               |
| email, summaries, creative, vague, triage  | `glm-5.3-flash`       | "stays on task" faithful drafting; KingBench coding 78.75%                                 |
| translation / non-English QA                | `qwen3.7-plus`        | strongest eligible multilingual category (BenchLM)                                          |
| systems / Rust / C++                        | `hy3`                 | systems and language internals                                                             |
| hard code, proofs, algorithms, long-doc     | `hy4`                 | SWE-bench Multilingual 82.9, 1M ctx — the mid tier for everything hard                      |
| plans / migrations, system design           | `glm-5.3`             | "multi-hour agent sessions", first-hand proven planning                                     |
| repo-scale design reviews + debug chains (pairs) | `minimax-m3`      | SWE-Pro 59; "incredible architect, debugger, gap analyst" (r/MiniMax_AI)                   |
| hard security audits                        | `deepseek-v4-pro`     | the one premium survivor — the category earns its 0.044/M burn                              |
| frontend / UI + data analytics (pairs)      | `minimax-m3.1-flash`  | "front-end code meant to come back in one pass"                                             |
| Qwen flash coder (pairs)                    | `qwen3.8-flash`       | BenchLM coding 59.2                                                                         |

(`hy3` left the live catalog on 2026-12-07, after the frugal training run —
it stays a dead-but-gated option: the plugin's cost table vetoes any pick. A
successor retrain will drop it.)

Never routable (absent from the option list): `muse-spark-1.2/1.3-contributor`,
`iceman-contributor-free` — they train on your prompts — plus `beam-free`
legacy and `subq-savant-1.4-free` (free limited-time offer, not ZDR: label rot
risk). The 2026-12-06 Phase-2 cost-aware prune cut the shortlist from 27 to 12;
the 15 dropped routable models and their one-line justifications live in
`check_model_drift.py`'s `DELIBERATELY_SKIPPED` (the checker reports them as
SKIPPED so exit 0 stays meaningful). Dropped ids never earn labels; the
question asks only about the 12 kept options.

The 12-option list with capability-first descriptions lives in `questions.json`
— the same question must be asked at inference, training and eval. Descriptions
state what each model is best at, so inference weighs capability; the labels
carry the best-fit judgment, now burn-balanced.

## Files

| file                                                 | what                                                                                                                                                                                                                                                                                         |
| ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `gen_dataset.py`                                     | the generator (stdlib only, `python3 gen_dataset.py`)                                                                                                                                                                                                                                        |
| `router-train.jsonl`                                 | 606 training cases (23 categories x 8 bases x 3 surface variants, + 18 appended train-only bases x 3)                                                                                                                                                                                          |
| `router-eval.jsonl`                                  | 167 held-out cases (2 bases/category + the original 29 route-eval prompts verbatim)                                                                                                                                                                                                          |
| `router-train-ctrl.jsonl` / `router-eval-ctrl.jsonl` | positive control: every state prefixed `label=<model>; `                                                                                                                                                                                                                                     |
| `questions.json`                                     | the one choice question (`target_model`), for train/eval/inference                                                                                                                                                                                                                           |
| `check_model_drift.py`                               | diff `questions.json` against the live catalog (`python3 check_model_drift.py`; exit 0 clean, 1 drift/policy change, 2 critical, 3 fetch error); `DELIBERATELY_SKIPPED` lists pruned models with their justification; `--update-baseline` records price/allowance/context into `catalog-baseline.json`, later runs flag when the teacher's metadata moves |
| `check_eval_burn.py`                                 | mean allowance burn of an eval report (`python3 check_eval_burn.py <router_eval_report.json>`; exit 0 pass, 1 breach) — the Phase-2 acceptance bar is mean pick-burn <= 0.010 |
| `eval_checkpoint.py`                                 | laya-evals harness against a local checkpoint directory                                                                                                                                                                                                                                      |
| `gen_model_costs.py`                                 | regenerate the plugin's `model-costs.json` from the live Go catalog (input/cache-read/output prices + monthly caps)                                                                                                                                                                          |
| `score_route_picks.py`                               | score raw route-eval output against the teacher labels                                                                                                                                                                                                                                       |
| `kaggle_finetune.ipynb`                               | the free 2xT4 training notebook (dry-run, train, held-out eval, zip)                                                                                                                                                                                                                        |
| `RETRAIN.md`                                         | the drift-check -> research -> retrain workflow (fresh-agent instructions)                                                                                                                                                                                                                    |
| `retrain-phase2-plan.md`                              | the locked cost-aware retrain decisions and acceptance bars (2026-12-06)                                                                                                                                                                                                                     |
| `research-notes.md`                                   | the session decision record: capability research, run history, incidents, plugin evolution                                                                                                                                                                                                    |
| `model-card.md` / `model-card-frugal.md`              | HF READMEs for the two checkpoints                                                                                                                                                                                                                                                          |
| `artifacts/`                                         | preserved baselines: `eval-base-multilingual.json` (held-out "before" report), `laya-eval-raw.jsonl` (raw 29-case runs)                                                                                                                                                                      |

Dry-run result (verified in the serve container, 0 rows skipped):

```
dry-run: eval 167 rows read, 167 valid items, skipped: {}
dry-run: 606 rows read, 606 valid items, skipped: {}
dry-run: optimizer budget: 546 train item(s), effective batch up to 32
         (micro_batch 8 x grad_accum 4), 432 optimizer updates over 24 epoch(s)
```

Baseline on the held-out 167 (multilingual base, CPU, 27-option question,
`head_max_len=512` so the full option list renders — the hub default 256
truncates it):

```
choice_accuracy 0.0659   (random = 1/27 = 0.0370)
ece 0.3875   mean_confidence 0.4533   latency_p50 ~2745 ms (CPU)
```

Reproduce with `laya-evals run /tmp/router-eval.jsonl --model multilingual
--device cpu --head-max-len 512`. Without the override (hub default 256) the
same run scores 0.0419 — at chance, because the question head collapses.

(History: the 161-row pre-refine split scored 0.1118 / ECE 0.3158; the first
167-row capability-first split scored 0.1138 / ECE 0.3987; the hy4 code-hard
re-map moved it to 0.0958 / 0.3757. The 27-option re-judgment re-labelled most
rows, moving the baseline to 0.0659 / 0.3875 — a zero-shot number tracks the
label distribution even with identical prompt text.)

Result of the 2026-12-04 retrain (Kaggle 2×T4, Path C, same settings — the
checkpoint that ships; trained on the 552-row teacher set, 27-option question):

```
held-out 167: choice_accuracy 0.6886   ece 0.1605   (delta vs base: +0.6227 / -0.2270)
live 29-prompt vs teacher: 25/29 (86.2%), 16 distinct models, no collapse
  (base multilingual on the same 29: 2/29; the previous 16-option checkpoint
   scored 0.7904 / 26-of-29 on its own old labels — not comparable across
   the 16→27 re-judgment)
```

Two follow-up dataset iterations (row duplication, then 18 appended distinct
bases) both scored below 0.6886 — the appended-base teacher (606 rows) stays
in the repo for the next retrain; the trade study is in `research-notes.md`.

Phase-2 (2026-12-06): the cost-aware retrain is in flight — shortlist pruned
27 → 12, labels re-mapped cheap-first (policy variant B: ds-pro survives only
for hard security audits; hy4 owns proofs, algorithms and long-doc).
Expected-label burn on the same 167 states drops **0.0295 → 0.0064** per 1M
tokens (4.6x). Acceptance for the new checkpoint: accuracy ≥ 0.65 on the new
labels AND mean pick-burn ≤ 0.010 (`check_eval_burn.py`) AND security-audit
recall on ds-pro; the 12-option head is 250 tokens so `--head-max-len 256`
replaces 512. Decisions and evidence: `retrain-phase2-plan.md`.

## Retrain when the catalog drifts

OpenCode ships models faster than this checkpoint learns them. Check for
drift, then hand a fresh coding agent the entry phrase:

> **"Check the OpenCode model catalog for router drift and run the retrain workflow in `RETRAIN.md`."**

The workflow ([`RETRAIN.md`](RETRAIN.md)) runs `check_model_drift.py`,
researches every model that changed online, updates `gen_dataset.py`,
regenerates the dataset, verifies the result, and ends with the Kaggle
retrain instructions.

## Train

Base is **multilingual** (1024-token budget fits the long-log/long-doc states;
322M mmBERT is also the smallest encoder). The 12-option head needs 250
tokens (205 for options + 42 for instructions) — `--head-max-len 256` renders
it whole and the hub default of 256 now fits. (History: the 27-option head
needed 496 tokens, so older runs used `--head-max-len 512`; never serve the
old 27-option question at 256.)

### Path A — full fine-tune on CPU (recommended first; serve keeps running)

No VRAM conflict, no service interruption. Time a 1-epoch probe first to size
the full run:

```bash
docker cp router-train.jsonl router-eval.jsonl \
  router-train-ctrl.jsonl router-eval-ctrl.jsonl \
  eval_checkpoint.py laya-laya-serve-1:/tmp/

docker exec laya-laya-serve-1 laya-train \
  --data /tmp/router-train.jsonl --eval-data /tmp/router-eval.jsonl \
  --base multilingual --head-max-len 256 \
  --shuffle-options --label-smoothing 0.1 \
  --epochs 24 --micro-batch 4 --grad-accum 8 \
  --device cpu --out /tmp/routing-checkpoint
```

(Replace `--epochs 24` with `--epochs 1` for the probe; extrapolate, then run
the full thing. ~497 items x 24 epochs is a long CPU run — overnight territory.
`checkpoint_latest/` is rewritten every epoch, so a crash costs at most one.)

Fetch the result:

```bash
docker cp laya-laya-serve-1:/tmp/routing-checkpoint ./routing-checkpoint
```

### Path B — head-only on the GTX 1050 (fast, weaker gains)

`--freeze-encoder` fits the 4 GB card; a full fine-tune does not (AdamW state
for a 322M encoder will not fit). Requires stopping the serve container to
free its ~4 GB first:

```bash
docker stop laya-laya-serve-1
docker run --rm --gpus all --privileged \
  -v laya_model-cache:/home/laya/.cache/huggingface \
  -v "$PWD:/work" -w /work --entrypoint laya-train laya-laya:latest \
  --data router-train.jsonl --eval-data router-eval.jsonl \
  --base multilingual --head-max-len 256 \
  --shuffle-options --label-smoothing 0.1 \
  --freeze-encoder --epochs 8 --micro-batch 8 --grad-accum 8 \
  --device cuda --out routing-checkpoint
docker start laya-laya-serve-1
```

### Path C — Kaggle free 2xT4 (the docs-endorsed full path)

Use the purpose-built notebook in this directory, `kaggle_finetune.ipynb`
— already wired to the router dataset (finds the two `.jsonl` files by name,
keeps the `state`/`questions`/`expected` schema, prints the held-out eval
against the historical 0.0659 baseline (27-option; the 12-option zero-shot
floor is ~1/12 = 0.083, re-measured per cell 5), packages the checkpoint for download). Upload
`router-train.jsonl` + `router-eval.jsonl` as a Kaggle dataset, attach it, set
**GPU T4 x2** + **Internet On**, run all cells. Minutes per epoch, full
fine-tune, no local hardware used. Download `routing-checkpoint.zip` back
afterwards.

### If the run stays at chance

The 27-option task's zero-shot baseline was 0.0659; for the 12-option
question the chance floor is ~1/12 = 0.083. If a run never leaves it, run
the positive
control with identical settings — the control spells the answer in the input,
so it isolates budget/setup from task difficulty:

```bash
# same command as Path A, but:
--data /tmp/router-train-ctrl.jsonl --eval-data /tmp/router-eval-ctrl.jsonl
```

- control reaches ~1.0, real task doesn't → task/representation difficulty:
  more epochs, more data (add variants in `gen_dataset.py`), or `--loss soft-ce`.
- control also fails → budget/setup: check the update budget, try Path C.

`docs/finetune.md` §"Diagnose a run that stays at chance" — takeoff is
seed-dependent; repeat with `--seed 1,2` before concluding anything.

## Evaluate

```bash
# before (base checkpoint, same held-out 167):
docker exec laya-laya-serve-1 laya-evals run /tmp/router-eval.jsonl \
  --model multilingual --device cpu

# after (fine-tune):
docker exec laya-laya-serve-1 python /tmp/eval_checkpoint.py \
  /tmp/router-eval.jsonl /tmp/routing-checkpoint --device cpu
```

Both print `choice_accuracy`, `ece`, `brier`, latency, selective accuracy.
Report before/after accuracy **and** ECE — the numbers that decide this are
held-out accuracy, ECE, and the pick distribution on the original 29.

For the pick distribution (and cross-checkpoint agreement), the HTTP script
now accepts the fine-tune's question:

```bash
CRITERIA_FILE=questions.json CHECKPOINTS="multilingual router" ../laya-route-eval.sh   # from the Laya repo checkout
```

## Deploy

The compose stack (Laya repo, `compose.http.yaml`) bind-mounts the checkpoint
directory into the container:

```yaml
    volumes:
      - ./kaggle-out/routing-checkpoint:/models/router:ro
```

Put the trained checkpoint at that path (any path works — the mount target
`/models/router` is what `.env` registers):

```
.env:
LAYA_EXTRA_MODELS={"router":"/models/router"}
```

(Alternative without a bind mount: `docker cp routing-checkpoint
laya-laya-serve-1:/home/laya/.cache/huggingface/routing-checkpoint` and point
`LAYA_EXTRA_MODELS` there instead.)

Recreate with the same three compose files the running service uses:

```bash
docker compose -f compose.yaml -f compose.http.yaml -f compose.cuda.yaml up -d
```

Warm the checkpoint right after the recreate: the first `/v1/systemone` call
lazy-loads the 1.3G router (plus CUDA init), which outlasts any client timeout —
health checks never load it, so "healthy" does not mean "ready to decide":

```bash
curl -s -X POST http://127.0.0.1:8000/v1/systemone \
  -H 'Content-Type: application/json' \
  -d '{"model":"router","state":"warmup","questions":{"target_model":{"type":"choice","instructions":"warmup","criteria":{"deepseek-v4.1-flash":"daily coding","glm-5.3-flash":"general work"}}}}' \
  > /dev/null && echo warmed
```

The answer to this dummy question is meaningless; only the load matters.

Then ask it the training question (inference **must** use `questions.json` —
the fine-tune only knows that question):

```bash
CRITERIA_FILE=questions.json CHECKPOINTS="router multilingual typed-decisions" ../laya-route-eval.sh   # from the Laya repo checkout
```

or from Hermes, POST `/v1/systemone` with
`{"model":"router","state":...,"questions": <questions.json contents>}`.

Notes:

- `LAYA_MAX_LOADED` is 2 — three resident checkpoints will evict/reload on
  switch. Raise it in `.env` if the reload latency annoys you.
- The Go API key stays out of Laya: routing is local; forwarding is the
  swarm's job.
- Re-generate data after editing `gen_dataset.py`; the split is seeded (42),
  so held-out rows stay stable unless categories change.

## Related work

Prompt-to-model selection is a studied problem (surveyed here 2026-12-01);
this router is one point in that space.

| system                                                                                          | what it does                                                                                                                                      | gap vs. this router                                                                                                                                 |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| [NadirClaw](https://github.com/NadirRouter/NadirClaw) (source-available)                        | small local classifier that sorts prompts into model _tiers_; OpenAI-compatible proxy for Claude Code / Codex / Cursor                            | tiers, not K-way over named models; no cost/allowance policy in the labels                                                                          |
| [Vela 3.0](https://huggingface.co/vllm-sr/vela3-mini) (`vllm-sr/vela3-*`, 0.3B–27B, Apache-2.0) | vLLM Semantic Router's open models: one call extracts _router signals_ (harmful, jailbreak, PII, domain, intent, feedback) plus general decisions | signals, not catalog picks; its [router-signal-suite](https://huggingface.co/datasets/vllm-sr/router-signal-suite) is still usable as eval material |
| [RouteLLM](https://github.com/lm-sys/routellm) (LMSYS, 2024)                                    | preference-data routers; the academic starting point for learned routing                                                                          | binary strong/weak, not K-way over a catalog                                                                                                        |
| [LLMRouter](https://github.com/ulab-uiuc/LLMRouter) (UIUC, 2026)                                | open-source library of routing methods                                                                                                            | a toolkit, not a checkpoint that does this job                                                                                                      |
| [strands-decider-2b](https://strandsagents.com/blog/introducing-strands-decider/) (AWS, 2026)   | small open decision model, weights and training data published                                                                                    | general decisions, not model selection                                                                                                              |

Hosted systems in the same space — Not Diamond, OpenRouter Auto, Azure Model
Router, Orca, Brick — ship no open weights.

### Evaluation infrastructure

- [RouterBench](https://arxiv.org/abs/2403.12031) (2024) — 405k stored model
  outcomes; score any routing policy offline by lookup.
- [RouterArena](https://routeworks.github.io/) — live leaderboard of academic
  and commercial routers on short multiple-choice items.
- [AutoBench Router Benchmark](https://huggingface.co/blog/PeterKruger/router-benchmark-2026-10)
  (2026-10) — 252 long open-ended prompts × 20 models, cost-aware, scoring
  rules locked before any router was called; the
  [score-and-cost matrix is released](https://huggingface.co/datasets/AutoBench/router-benchmark-2026-10),
  so any router (including this one) can be scored without re-calling models.

### What AutoBench found (before believing any router claim)

- No commercial router beat **one static mid-priced model** on quality _and_
  cost together, in 10,000 bootstrap resamples.
- 5 of 17 settings were constants: at least 90% of picks went to one model;
  the "quality knob" just selected a different constant.
- Independent routers almost never agree (median same-pick rate 0).

### What is different here

K-way selection over a **live provider catalog** (OpenCode Go's routable chat
models — 27 options in the capability-first checkpoint, 12 in the frugal
retrain),
with capability research distilled into the teacher labels _and_ the question
instructions, running locally on consumer hardware (322M encoder, GTX 1050,
~250–350 ms/decision). The live 29-prompt run picks 16 distinct models with
no collapse — the dominant failure mode AutoBench found elsewhere.
