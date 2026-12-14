# Phase-2 retrain plan — cost-aware router (locked 2026-12-06)

> Path convention: written inside the Laya repo's `routing/` directory —
> from this repo's root, drop the `routing/` prefix; `compose*` and
> `laya-route*.sh` references are files of a
> [Laya repo](https://github.com/NandhaKishorM/laya) checkout. The plugin
> lives in the separate `hermes-laya-router` repo (nested locally at
> `hermes-laya-router/`).

Instructions for a coding agent in a **fresh session**. This file carries the
decisions already ratified by the maintainer; execute them via the workflow in
`RETRAIN.md` (phases below note every deviation). The workflow still ends at the
Kaggle handoff. Entry trigger: *"Run the Phase-2 cost-aware retrain per
`routing/retrain-phase2-plan.md`."*

Context: the Hermes plugin (`routing/hermes-laya-router/`) now makes routing
sticky and gates expensive switches, so *switch* economics are handled. This
retrain handles the other term: **per-token allowance burn** — `burn = input
price / monthly cap`, per 1M tokens. Goal: a router whose picks are mostly
cheap models, a few mid, and premium only for the genuinely hard.

## Locked decisions — do not re-litigate without new evidence

- **Baseline (measured from `kaggle-out/router_eval_report.json`, run-1 ckpt,
  167 eval states):** mean pick-burn **0.0304**/M tokens; expected-label burn
  0.0295. `gemini-4-argon` proof states (x7 picks, 0.267/M) were ~53% of total
  burn; `deepseek-v4-pro` x14 the next block.
- **Policy variant B:** premium survives ONLY as ds-pro on security-audit-hard;
  hy4 is the mid tier for everything hard; everything else lands <= 0.0075.
  Expected-label burn after remap ~0.0078 (3.8x below baseline). A 7.5x cut was
  rejected as mathematically unreachable (no-premium floor is 0.0065).
- **Shortlist: 27 -> 12 options.**
- **Acceptance:** accuracy >= 0.65 vs the NEW labels AND mean pick-burn
  <= 0.010 AND security-audit-hard recall still on ds-pro AND ECE reported.
  Below ~0.55 = investigate (see failed iterations in `research-notes.md`).

## Phase 0 — Load context (read-only)

Read, in order: `RETRAIN.md`, `gen_dataset.py`, `check_model_drift.py`,
`research-notes.md` (runs 1-3 evidence + this decision), `README.md`, this file.

## Phase 1 — Drift check

`python3 routing/check_model_drift.py` — expect **exit 0** (catalog verified
clean 2026-12-06). Entry here is a deliberate policy change, not drift; record
that as the deviation from RETRAIN.md's trigger.

## Phase 2 — Justification briefs (no new web research)

Capability evidence for all kept models and all re-maps already exists in
`research-notes.md`; the re-maps are economics ratified by the maintainer.
Write per-drop justification lines (15) and per-remap notes citing the burn
table. One honest caveat to record verbatim-ish: **proof -> hy4 is a ratified
quality downgrade** (the 53%-of-burn lever), mitigated downstream by the
plugin's confidence gate and Hermes' fallback chain. The one fresh research
decision, already made and sourced (record in `research-notes.md`):

- **code-debug chain-walks -> minimax-m3.** The two appended glm-5.4
  chain prompts (payment idempotency across client/gateway/webhook; stale-pod
  rollout trace) go to `("minimax-m3", ...)`. Evidence: r/MiniMax_AI 1vklybu
  top reply — "an incredible architect, debugger, and gap analyst" on
  explicitly-sequenced analysis; AA-LCR 83 > glm-5.3's 79.7 (aymo.ai
  compare-ai-models/glm-5-3-vs-minimax-m3); SWE-Pro 59; label-coherent with
  m3's 7 existing code-hard cross-service pairs; burn 0.005 vs glm-5.3 0.007 /
  hy4 0.0139. glm-5.3 was the benchmark-stronger alternative (AA reasoning 79
  vs 73.5, SciCode 59 vs 47.1) and was rejected for terminal-execution-skewed
  numbers and label-mass dilution (it already inherits agentic-plan +
  system-design).

## Phase 3 — Pre-edit infrastructure (3 files, precede the prune)

1. **`check_model_drift.py`** — add `DELIBERATELY_SKIPPED: dict[str, str]`
   (the 15 dropped ids -> one-line reason); DRIFT becomes
   `routable - trained - skipped`, printed as justified skips. Without this,
   Phase 4's "expect exit 0" is permanently unreachable after the prune (the
   checker flags every non-shortlist routable model). Unknown NEW models must
   still trip exit 1.
2. **New `routing/check_eval_burn.py`** — reads
   `kaggle-out/router_eval_report.json` + the plugin's `model-costs.json`,
   prints per-model pick distribution + mean burn,
   **asserts mean pick-burn <= 0.010**. Stdlib only, plain-assert style.
   This is the runnable acceptance check.
3. **`RETRAIN.md`** — one paragraph: deliberate policy change is a valid entry
   path; document the skipped-models mechanism.

## Phase 4 — Edit `gen_dataset.py`, regenerate, verify

**SHORTLIST -> 12 (keep):** `hy4-flash, deepseek-v4.1-flash, glm-5.3-flash,
mimo-v2.6-flash, hy3, hy4, qwen3.7-plus, glm-5.3, minimax-m3,
minimax-m3.1-flash, qwen3.8-flash, deepseek-v4-pro`.

**CATEGORIES re-maps** (every dropped-id reference must be fixed or the
script's sanity check exits):

| category | change |
|---|---|
| proof | gemini-4-argon -> **hy4** |
| algorithm-math | ds-pro -> **hy4** |
| long-doc | kimi-k3.1-pro -> **hy4** |
| security-audit-hard | default stays **ds-pro**; 5 glm-5.4 pairs -> plain |
| code-debug | 3 holdout-pool glm-5.4 pairs (SQL fanout #3, dict #6, pandas merge #9) -> plain (ds-flash default); 2 appended chain-walks (#10 payment, #11 stale-pod) -> **minimax-m3 pairs** |
| code-hard | 2 grok-4.7 pairs -> plain (default hy4); minimax-m3 pairs stay |
| agentic-plan | step-5 -> **glm-5.3**; its 4 glm-5.3 pairs -> plain (no-ops now) |
| system-design | unchanged (glm-5.3) |
| frontend | qwen4-max -> **minimax-m3.1-flash**; 3 m3.1-flash pairs stay; 2 appended qwen4-max bases -> plain |
| creative-writing | gpt-5.6-luna -> **glm-5.3-flash** |
| classify-meta | haiku -> **glm-5.3-flash**; m3.1-flash pairs stay |
| ambiguous | gpt-6-luna -> **glm-5.3-flash** |
| code-easy | 2 minimax-m4 pairs -> **m3.1-flash**; mimo/qwen3.8-flash pairs stay |
| devops | 3 longcat-2.5 pairs -> plain (ds-flash) |
| summarize | 4 mimo-v2.6-pro pairs -> plain (glm-5.3-flash) |

Also update the module docstring: the "every routable model / independent of
price" claim is now false — state the cost-aware policy (flat-rate but
monthly-capped, so labels weigh allowance burn; premium reserved for
capability-critical categories).

Regenerate: `python3 routing/gen_dataset.py`. Invariants to verify:

- Eval stays **167 rows, same states, new labels** (no category added /
  removed / reordered -> seed-42 holdout byte-identical). Record the new
  eval + questions shas in `research-notes.md`; old `b4472198` / `af2675ac`
  retire.
- `python3 -m py_compile routing/gen_dataset.py`
- `python3 routing/check_model_drift.py` -> **exit 0** (via the skip mechanism)
- `cp routing/questions.json routing/hermes-laya-router/questions.json`
  (plugin tests use stubs; still run `python3 tests/test_hermes_laya_router.py`
  -> 23/23)
- `routing/kaggle_finetune.ipynb` cell 2: `assert n_opts == 12`; re-measure
  `--head-max-len` (12 options ~230 tokens; 256 should fit — verify, else keep
  512) and update the `gen_dataset.py` printed hint accordingly.
- Repo gates: `ruff check laya/ --select=E9,F63,F7,F82,F401,F811
  --line-length=120` + `python -m compileall -q laya/ tests/`.
- Docs: `routing/README.md` (teacher table, option count, "never routable" /
  dropped-models paragraph + burn acceptance), `research-notes.md` (decision
  record with the burn math), `model-card.md` deferred to upload time.

**Ordering trap:** the live serve still runs the 27-option run-1 checkpoint.
Syncing the local plugin copy is safe; **do NOT re-copy the plugin to the VM
until the new checkpoint is deployed** (Phase 7).

## Phase 5 — Kaggle handoff (user-run)

Same mechanics as `RETRAIN.md` Phase 5 (repackage train+eval as a dataset,
T4 x2, Internet on). Acceptance from cell 5 / `router_eval_report.json`:

- `choice_accuracy` >= **0.65** and clearly above the **re-measured 12-option
  zero-shot** (1/12 ~ 0.083 floor; the old 0.0659 zero-shot is not comparable;
  re-measure and update the cell-5 constants)
- **mean pick-burn <= 0.010** via `routing/check_eval_burn.py`
- security-audit-hard recall on ds-pro; ECE reported
- download `routing-checkpoint.zip` + `router_eval_report.json`, capture the
  base revision sha for `model-card.md`

## Phase 6 — Post-handoff swap (strictly in order)

A 12-option question against the 27-option-trained live checkpoint is a
mismatch; flip both sides together:

1. Checkpoint returns -> `check_eval_burn.py` + local eval
   (`routing/README.md` § Evaluate)
2. Deploy the new checkpoint to serve (§ Deploy + warmup curl)
3. Only then: regen `model-costs.json` (`routing/gen_model_costs.py`),
   raise the plugin's `switch_max_cost_usd` -> 0.50 (so big contexts can
   enter glm-5.3; a $0.14 re-read is 0.07% of its $200 cap), re-copy the
   plugin to the VM, reload the gateway, measure `GET /v1/usage` before /
   after a representative session.

The 16-option 0.7904 (2026-12-03) and 27-option 0.6886 (run-1) numbers are
not comparable to this run's accuracy — different labels. The burn baseline
(0.0304) and the pick-burn bar (<= 0.010) are the comparable pair.
