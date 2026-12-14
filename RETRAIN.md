# RETRAIN — drift → research → retrain workflow

> This repo is standalone but was extracted from the Laya repo's `routing/`
> directory: from this repo's root, drop the `routing/` prefix on quoted
> paths, and treat `compose*` / `laya-route*.sh` as files of a
> [Laya repo](https://github.com/NandhaKishorM/laya) checkout. The Hermes
> plugin that serves the trained router is its own repo,
> `hermes-laya-router` — locally it sits nested at
> `hermes-laya-router/`; when Phase 4 syncs `questions.json` into it,
> commit that copy in the plugin repo too.

Instructions for a coding agent in a **fresh session**. Follow the phases in
order; each phase lists its own exit criterion. The workflow ends at the
**Kaggle handoff** — it never trains anything itself.

Entry trigger: *"Check the OpenCode model catalog for router drift and run the
retrain workflow in `routing/RETRAIN.md`."* A deliberate policy change ratified
by the maintainer is also a valid entry (e.g. the Phase-2 cost-aware retrain,
`routing/retrain-phase2-plan.md`) — Phase 1 then documents the starting state
rather than the reason.

Routable models recorded in `DELIBERATELY_SKIPPED` (`check_model_drift.py`)
are excluded from the DRIFT set on purpose, each with its one-line
justification. Phase 4's exit 0 is only reachable through that list: a
deliberately pruned shortlist always has routable models outside it, and an
unexplained `1` remains a failed check.

## Phase 0 — Load context (read-only, do not edit anything yet)

Read, in this order:

1. `routing/README.md` — teacher policy table, file inventory, train/eval commands.
2. `routing/gen_dataset.py` — the teacher: `SHORTLIST` (labels + capability-first
   descriptions), `CATEGORIES` (deterministic category → default label, with
   optional `(label, text)` pairs when research justifies splitting a category),
   `INSTRUCTIONS`, `ORIGINAL_EVAL`.
3. `routing/questions.json` — the single choice question (train = eval = inference).
4. `routing/check_model_drift.py` — exit codes documented in its docstring.

Carry these invariants through every later phase:

- **Never hand-edit `questions.json`.** It is a generated output of
  `gen_dataset.py`; the script regenerates all five files with seed 42, which
  keeps the holdout split stable unless `CATEGORIES` changes.
- **`training: true` models are never routable.** The live `/v1/models` entry is
  the authority on this flag; the drift checker enforces it as CRITICAL.
- **The teacher stays deterministic.** Category → label mapping, not per-prompt
  judgement. New capability axes go in as new categories or label re-maps, with
  a written justification. Per-prompt `(label, text)` pairs exist only for
  evidence-based splits within a category (e.g. code-easy), also with a
  written justification. When adding pair labels, check the seed-42 holdout
  (`rng.sample` per category) so every new label keeps at least 2 train bases.
- **Shortlist stays ~12–27 options.** If the option count changes, you MUST
  update `assert n_opts == N` in cell 2 of `routing/kaggle_finetune.ipynb`
  (currently 27) and re-measure `--head-max-len` (27 options need 496 tokens,
  so the notebook uses 512; the hub default 256 silently truncates).
- **Descriptions are terse** (≤ ~60 chars, style-matched to existing entries)
  and capability-first: what the model is best at, not a price tier.

## Phase 1 — Drift check

```bash
python3 routing/check_model_drift.py
```

| exit | meaning | action |
|---|---|---|
| 0 | catalog and policy metadata match | **stop** — report "no retrain needed" |
| 2 | CRITICAL: a trained label is missing / not chat / `training: true` | fix membership first (`SHORTLIST` + `CATEGORIES` + regenerate), then re-run this checker; research only what Phase 1 printed as CRITICAL |
| 1 | DRIFT (unknown routable models) and/or POLICY CHANGED (price/allowance/context moved) | continue to Phase 2 with those two lists as the work queue |
| 3 | fetch/response error | re-run; if persistent, check the endpoint manually before doing anything else |

If a baseline has never been recorded (checker prints a hint to stderr), run
`python3 routing/check_model_drift.py --update-baseline` once so future runs
track metadata changes.

## Phase 2 — Deep research per model (web-first, accuracy matters)

For **every** model in the DRIFT list, and for every POLICY CHANGED label whose
tier may have moved: run genuinely deep web research — several query angles per
model, not one lookup. Use whatever web search tool this session has. Angles:

1. **Official** — announcement post, model card, OpenCode catalog entry: what
   the vendor positions it as, release date, size, modalities, context.
2. **Benchmarks** — SWE-bench-class leaderboards, agentic/coding evals,
   LiveBench-style tables. Numbers with sources, not marketing claims.
3. **Community feedback** — Reddit, Hacker News, OpenCode Discord/gist, user
   reports: real-world coding quality, allowance burn rate, cost complaints,
   latency. First-hand reports were part of how the original teacher was built.
4. **Head-to-head vs the shortlist** — what it would join or displace
   (`glm-5.4` vs `glm-5.3`, `qwen3.8-max` vs `qwen4-max`, …). The live
   `/v1/models` entry is authoritative for availability, `training` and
   context; price and allowance are recorded but the plan is flat-rate, so
   capability decides the label.

Trust order when sources conflict: live endpoint (availability, training flag,
context) > published benchmarks > community consensus > vendor copy.

Emit a **per-model brief**: capability profile → evidence (with source URLs) →
verdict `add` / `skip` / `replace <label>`. A verdict must name which
`CATEGORIES` row earns the label (existing or new) and what it displaces.
Skipping is a valid, common outcome — the shortlist should not grow just
because the catalog did.

## Phase 3 — Edit `gen_dataset.py` (only the diffs Phase 2 justified)

- `SHORTLIST` — add/remove ids; rewrite a description only if the model's
  positioning actually changed.
- `CATEGORIES` — re-map a category's expected label where research justifies
  it. `ORIGINAL_EVAL` labels follow the base-prompt label (the pair's label if
  given, else the category default) automatically.
- `INSTRUCTIONS` — only if the routing policy wording itself changed.
- Do **not** add any `training: true` model, ever.

Regenerate everything:

```bash
python3 routing/gen_dataset.py
```

The script's built-in sanity checks must pass (no empty states, every expected
label ∈ shortlist, identical question schema across rows).

## Phase 4 — Verify before handoff

1. ```bash
   python3 routing/check_model_drift.py
   ```
   Expect **exit 0**. Deliberately skipped models are reported under SKIPPED
   with their recorded justification; any DRIFT line beyond that list, or a
   trained label going CRITICAL, is a failed check.
2. Sync the plugin's copy of the question (Hermes serves it from here):
   ```bash
   cp routing/questions.json routing/hermes-laya-router/questions.json
   ```
3. ```bash
   python3 -m py_compile routing/gen_dataset.py
   ```
4. Update the docs you just invalidated:
   - `routing/README.md` — teacher policy table + the "Never routable" /
     dropped-models paragraph + any baseline/option-count numbers.
   - `routing/model-card.md` — fixed-catalog wording if the count changed
     (edit at upload time together with the eval numbers).
   - `routing/kaggle_finetune.ipynb` cell 2 — `assert n_opts == N` if the
     count changed, and re-measure the baseline constants in cell 5.

## Phase 5 — Kaggle handoff (workflow ends here)

Compose the following instructions **for the user to run** — do not attempt to
run Kaggle yourself:

> **Retrain on Kaggle (free 2×T4, ~15–40 min)**
>
> 1. Package the regenerated `routing/router-train.jsonl` +
>    `routing/router-eval.jsonl` as a Kaggle dataset (any slug; the notebook
>    finds the files by name).
> 2. Open `routing/kaggle_finetune.ipynb` in Kaggle and upload that dataset.
> 3. Right sidebar → Notebook options: **Accelerator: GPU T4 x2**,
>    **Internet: On** (needs `pip install laya` + ~2 GB checkpoint download),
>    attach the dataset under **Add data**.
> 4. Run all cells. Cell 3 is a dry-run (verify nothing collapses, note the
>    update budget); cell 4 trains; cell 5 evaluates on the held-out 167.
> 5. **Acceptance:** from cell 5 / `router_eval_report.json` —
>    `choice_accuracy` must clearly beat zero-shot **0.0659** (the 27-option
>    baseline; measured with `--head-max-len 512`) and land in line with or
>    above the shipped fine-tune (**0.6886** / ECE 0.1605, live 25-of-29);
>    report both accuracy and ECE. Note the 16-option 0.7904 of the 2026-12-03
>    run is not comparable — different labels. Below ~0.65 means investigate
>    (see the two failed iterations in `research-notes.md`) — do not deploy.
>    If it stays near baseline, do not deploy — re-run or escalate (see
>    `routing/README.md` § "If the run stays at chance").
> 6. Download `routing-checkpoint.zip` + `router_eval_report.json` from the
>    Output panel and bring them back into this repo.
> 7. Capture the base revision this run used: `--base multilingual` resolves
>    `main` at run time and the Hub revision advances between retrains (the
>    2026-12-03 run picked up `d271d562`, newer than the previous card's
>    `44240c3b`). Read `sha` from
>    `https://huggingface.co/api/models/convaiinnovations/laya-multilingual`
>    and put it in `routing/model-card.md` together with the new eval numbers.

Finish your session report with:

- the drift summary (what the checker printed) and exit codes seen,
- one research brief per model, with the final shortlist decision table,
- files changed (per file, what and why),
- the Kaggle handoff block verbatim,
- a note: **after the checkpoint returns, local eval + deploy are separate
  steps — `routing/README.md` § Evaluate / § Deploy — not part of this
  workflow.**
