# Routing research notes — 27-option capability-first re-judgment (2026-12-04)

Context-safety artifact + written justification home for the RETRAIN invariant
("label re-maps need a written justification"). If a session compacts, read
this file first — it carries all model-capability findings.

## User decisions (binding)

1. **Include ALL 11 remaining drift models** → 27 options (user is on a
   flat-rate OpenCode Go plan: every model is requestable, so price/allowance
   no longer disqualifies a model — capability decides roles).
2. **Option 3: full capability-first re-judgment** — every one of the 23
   categories (+ extract-format pairs) re-argued from scratch for 27 models;
   cost-era habits (cheap tier owns easy work) get no free pass.
3. Be thorough; search the web (firecrawl) whenever in doubt about a
   model's fit — don't guess.

## Live catalog facts (authoritative: https://opencode.ai/inference/go/v1/models, fetched 2026-12-04)

| model | in $/M | out $/M | monthly go/go+/teams | ctx |
|---|---|---|---|---|
| hy4-flash | 0.070 | 0.281 | 100/200/105 | 1M |
| mimo-v2.6-flash | 0.140 | 0.280 | 60/120/65 | 1M |
| hy3 | 0.140 | 0.580 | 60/240/65 | 256k |
| deepseek-v4.1-flash | 0.150 | 0.600 | 100/200/105 | 1M |
| glm-5.3-flash | 0.150 | 0.500 | 60/180/65 | — |
| qwen3.8-flash | 0.150 | 0.470 | 30/90/35 | 1M |
| minimax-m3.1-flash | 0.150 | 0.600 | 20/80/25 | 1M |
| gpt-5.6-luna | 0.200 | 1.200 | 15/60/20 | — |
| longcat-2.5 | 0.300 | 1.200 | 60/240/65 | 1M |
| minimax-m3 | 0.300 | 1.200 | 60/180/65 | 1M |
| mimo-v2.6-pro | 0.435 | 0.870 | 15/60/20 | 1M |
| qwen3.7-plus | 0.400 | 1.600 | 60/180/65 | 1M |
| deepseek-v4-pro | 0.660 | 1.980 | 15/60/20 | — |
| minimax-m4 | 0.800 | 3.100 | 15/60/20 | 1M |
| hy4 | 0.834 | 2.501 | 60/240/65 | 1M |
| gpt-6-luna | 0.100 | 0.500 | 15/60/20 | — |
| claude-haiku-5-5 | 0.100 | 0.500 | 15/60/20 | — |
| step-5 | 1.000 | 2.700 | 15/60/20 | 1M |
| glm-5.3 | 1.400 | 4.400 | 200/400/205 | 1M |
| qwen4-max | 1.500 | 4.500 | 15/60/20 | 1M |
| qwen3.8-max | 2.000 | 6.000 | 15/60/20 | 1M |
| kimi-k3.1-pro | 2.000 | 10.000 | 60/120/65 | 1M |
| grok-4.7 | 2.000 | 6.000 | 15/60/20 | 500k |
| kimi-k3 | 3.000 | 15.000 | 15/60/20 | 1M |
| gemini-4-argon | 4.000 | 20.000 | 15/60/20 | — |
| glm-5.4 | 1.400 | 4.400 | 15/60/20 | 1M |
| hy4-preview | 0.834 | 2.501 | 30/120/35 | 1M |

(Allowance shown for reference only — flat-rate user decision supersedes it
as a *disqualifier*, but still describes plan friction for generic users.)

## Capability profiles — existing 15 (researched 2026-12-03 session)

- **deepseek-v4.1-flash** — "absolute beast" daily coding/debugging/log
  triage; images; 1M. Coding favourite in user reports.
- **glm-5.3-flash** — "budget king", "stays on task"; possible nerf thread
  (2026-11-19) — degraded-quality reports exist.
- **mimo-v2.6-flash** — mixed-negative; r/hermesagent "poor results with
  Hermes"; minimal output tokens (cost-era asset, now less relevant).
- **hy4-flash** — "amazing coding taste"; "follows precise instructions very
  well" (first-hand); 220B/12B-active; tool use.
- **hy3** — "real deal"; HN-reported Bun→Rust usage; systems/C++ internals;
  256k ctx.
- **qwen3.7-plus** — BenchLM strongest category = Multilingual (translation
  56.2); visual reasoning.
- **gpt-5.6-luna** — "cheaper high-volume model" positioning; creative
  drafts; possible 2026-12-23 retirement notice.
- **glm-5.3** — "best for multi-hour agent sessions"; architecture/planning;
  allowance 200 (largest).
- **deepseek-v4-pro** — "best flagship for most teams"; hardest reasoning,
  algorithms, security review.
- **kimi-k3.1-pro** — 1M-ctx reasoning coder; tool-use 92.7% (vendor);
  agentic coding.
- **qwen4-max** — BenchLM coding 72.7 (vs GLM-5.3 63.2, Sol 6.1 Medium
  above); frontend/UI strength; AA 43 (mid).
- **gpt-6-luna** — split reception; praised for planning/review/iterative
  fixes; well-rounded workhorse.
- **claude-haiku-5-5** — vendor classification + light-agent niche; fast.
- **gemini-4-argon** — AIME 2025 30/30; frontier math/science/proofs.
- **grok-4.7** — Cursor-trained, 46.3% CursorBench (strong agentic coding
  tool-use evidence); community "token sink", 2.5× price (price moot
  flat-rate; token-verbosity still a capability cost).

## Capability profiles — 12 drift models (researched 2026-12-04 session)

- **hy4** (rel 2026-11-04, ALREADY ADDED → code-hard) — 770B open-weight
  agentic+vision; **SWE-bench Multilingual 82.9 > GLM-5.3 81.3 > Kimi K3
  80.8 > DeepSeek V4 Pro 77.3 > hy3 75.8** (Tencent + 4 reprints:
  thelec.net, kie.ai, miraflow, medium); GPQA-D 92.3; official agentic gains
  over preview; SWE-targeted long-horizon positioning.
  Sources: hy.tencent.ai/research/hy4, eesel.ai/blog/tencent-hy4-review,
  kie.ai/blog/tencent-hy4-vs-glm-5-3, thelec.net/news/articleView.html?idxno=13501
- **glm-5.4** (rel 2026-12-03) — Loop Transformer, "generalized coding";
  r/LocalLLaMA "great at coding but absolutely garbage at writing";
  slow/token-hungry complaints; pentest lab: "chained deeper, exploit-grade
  proof" vs GLM-5.3 (prancer.io/blog/glm-5-4-vs-glm-5-3-ai-pentesting);
  multimodal. Sources: myclaw.ai/blog/glm-5-4-vs-5-3, reddit 1y3lqu3,
  apimaster.ai/blog/glm-5-4-vs-glm-5-3.
- **hy4-preview** (rel 2026-08-28) — same price as hy4, half allowance;
  superseded by official hy4 ("substantial improvements over Hy4 Preview",
  openrouter.ai/tencent/hy4). Preview numbers (SWE-M 82.9 etc.) are the same
  family scores that final hy4 inherits/improves.
- **kimi-k3** — BenchLM 65.4 (K3.1-Pro 69.8, intervals overlap);
  $3/$15 vs $2/$10; 4676ms vs 875ms p50 (orcarouter); strictly worse than
  incumbent kimi-k3.1-pro on every live axis.
- **longcat-2.5** (rel 2026-11-02 OSS) — 1.6T/48B-active MoE, MIT,
  text+image+video, 1M, sub-300ms TTFT claims. Community: r/opencode
  "LongCat 2.5 preview is horrible" (broke unrelated code), "sloppy on
  Opencode CLI" (Sep 30–Oct 1), planning/refactor thread mixed-positive
  Oct 19. Sources: reddit 1xwuqq0/1x9x8yt/1wtv92p, apivale.com.
- **mimo-v2.6-pro** — BenchLM 63 vs flash 62.6 (ranges overlap — no rank);
  AA 46 high but "benchmaxxed scam" thread (reddit 1woa5d3); 3× flash
  price, 1/7 flash allowance (15/60 vs 60/120).
- **minimax-m3** (rel 2026-06-01) — "frontier coding + agentic, first open
  model with 1M ctx"; SWE-Bench Pro 59% (launch buzz, 770 upvotes,
  reddit 1ttdiq0); multimodal. Six months old; superseded by m4 this week.
- **minimax-m3.1-flash** (rel 2026-10-19, "Space Bunny") — DeepSWE 74%,
  Automation-Bench 62%, ALE 30%, BabyVision 91%; "3× faster, 1/3 price of
  M3"; "full front-end code meant to come back in one pass" praise
  (r/AISEOInsider 1xcbc5q); negative: "reasones itself to death"
  (r/opencode 1xaq8wv). Sources: reddit 1x9uuxq, 1xaq8wv, 1xcbc5q.
- **minimax-m4** (rel 2026-12-03, TODAY) — 2.9× compute vs M3, 2.7× price;
  at low effort "passed as many as M3 and cost 25% less"; PlotlyDataAnalytics
  41/43 (ties m3.1-flash, best MiniMax); r/singularity launch thread
  (1ybwmju); unproven at 4 weeks of nothing — released hours ago.
  Sources: aihubmix.com/blog/minimax-m4-vs-m3, orcarouter, plotly.com/blog.
- **qwen3.8-flash** — $0.15/$0.47, 30/90/35; BenchLM "Qwen3.8-Flash-Next"
  compare exists (7 days old); llm-stats/aihubmix compare pages. Live
  allowance half of glm-5.3-flash at same price. (Omni-Flash LiveCodeBench
  92.6 is a DIFFERENT variant — do not attribute.)
- **qwen3.8-max** — Sept update (Qwen3.8-Max-0902): agent/professional
  +9-20, "coding..." (atomic.chat/blog/llm-updates/qwen4-max-vs-qwen3-8-max);
  $2/$6 vs qwen4-max $1.5/$4.5 same 15/60/20; qwen4-max "faster, cleaner
  visual" (gnana70 medium test). Dominated by incumbent qwen4-max on price+
  recency; scoring likely below qwen4-max.
- **step-5** (rel 2026-11-30; preview since 2026-10-15) — StepFun flagship,
  600B/27B MoE, agentic coding + research + multi-step work; +40-53% fewer
  output tokens vs preview; OrcaRouter: leads callable ds-v4-pro by 17
  index points "for $0.76 more per task"; Arena Text 1444 vs ds-pro 1445
  (tie). Sources: stepfun.com/step-5, neurohive.io, orcarouter
  (step-5-vs-deepseek-v4-1-pro), benchlm compare, reddit 1x6dx5x.

## Gap-fill findings (batch 1–4, 2026-12-04)

- **Agentic row**: Step 5 (final) = preview +11 AA Index points; preview was
  AA 44 vs GLM-5.3 45 (orcarouter 2026-09-20) → final ≈ well above glm-5.3;
  +17 index vs callable ds-v4-pro (orca, 2026-12-02); +5 vs callable grok;
  "40-53% fewer output tokens" vs preview. BenchLM glm-5.3 vs grok-4.7: no
  winner named (insufficient data). → step-5 owns agentic-plan by default.
- **grok-4.7**: CursorBench 46.3% remains its unique published agentic-IDE
  strength; AA index below step-5. → agentic-plan pair owner (IDE/agent
  prompts), not default.
- **glm-5.3-flash nerf**: modelsentiment 58/100 sentiment (131 opinions to
  2026-11-17); wikibit "17x cost cut, 94% task coverage" (Aug). Mixed, not
  clearly broken. KingBench coding+agentic: glm-5.3-flash 63/80 (78.75%) >
  qwen3.8-flash-next 56/80 (70%) (mindstudio) → glm-5.3-flash has real
  coding signal, keeps email/summarize via "stays on task" faithfulness.
- **qwen3.8-flash**: BenchLM coding 59.2 vs qwen3.7-plus 52.2 (directional);
  < glm-5.3-flash on KingBench. → code-easy pair owner (Qwen flash coder).
- **GLM-5.4**: BenchLM vs ds-flash "no shared benchmarks yet"; KingBench 4
  tool-calls 31/31 strict schema (goremy.ai); Prancer pentest lab: deeper
  chaining, exploit-grade proof vs GLM-5.3 → code-debug + security-audit
  pair owner. No writing (r/LocalLLaMA 1y3lqu3).
- **longcat-2.5 official benchmarks**: Terminal-Bench 88.4, BrowseComp 91.9,
  DeepSWE 64.6, PaperBench 82.1, MCP Atlas 83.1 (longcatai.org/benchmarks);
  llm-stats overall 49.0 vs glm-5.3 49.3. Reviews: tabbit "strong agent
  scores, limited proof"; eesel "real upgrade, vision built in"; r/opencode
  mixed-negative Sep–Oct. → devops pair (terminal) + long-doc pair.
- **mimo-v2.6-pro**: vendor claims AA 46 ("surpassing Kimi K3 and
  Qwen3.8-Max", mimo.mi.com) but **AA's own page = 30** → trust AA: actual
  ~30 (mid). tabbit: "long agentic runs, automation and surprisingly
  prose... most patient model", 129.7 tok/s. HN skepticism about 46.
  → summarize/email pair (patient prose) — modest home, not flagship.
- **mimo-pro/m4/m3 (MiniMax)**: m4 = 2.9× compute, "probably better on
  agentic work" (orca, no AA score yet), PlotlyDataAnalytics 41/43 ties
  m3.1-flash (best MiniMax), ~100 TPS claim; venturebeat: frontier
  open-weight, undercuts k3.1-pro on price. m3 = SWE-Pro 59, frontier
  agentic + 1M (Jun). m3.1-flash = "folded" per SillyTavern sentiment;
  one-pass front-end praise; DeepSWE 74. → m3: code-hard pair (SWE-Pro);
  m4: agentic or data pair; m3.1: frontend + classify pairs.
- **kimi-k3 / hy4-preview / qwen3.8-max**: no capability win over their
  incumbent siblings (k3.1-pro faster+cheaper+higher point estimate with
  overlapping intervals; official hy4 strictly supersedes preview;
  qwen4-max beats qwen3.8-max on tokens, AA, speed, price). Judgment: these
  3 remain options with honest descriptions but earn NO rows — trained as
  rarely-picked distractors. Documented, not skipped (user asked all 27 in).
- **email/summarize/chit-chat**: no benchmark ecosystem; assigned by
  adjacent-capability reasoning (stays-on-task faithfulness, prose praise,
  speed) — weaker epistemic class than benchmark rows; noted as such.

## Final label decision table (Phase C, 2026-12-04)

Full capability-first re-judgment of all 23 categories × 10 prompts for a
27-option question. Default = category default; pair = pinned (label, prompt).
Prompt indices are 0-based within the category list in gen_dataset.py.

| Category | Default (n) | Pairs (n) | Justification |
|---|---|---|---|
| chit-chat | hy4-flash (10) | — | everyday chat; precise cheap flash |
| trivial-qa | hy4-flash (10) | — | same |
| extract-format | hy4-flash (10) | — | RE-LABELED: all 10 → hy4-flash ("follows precise instructions very well", firsthand). Old mimo×5 split was cost-era. |
| email-draft | glm-5.3-flash (10) | — | "stays on task" faithful drafting |
| summarize | glm-5.3-flash (8) | mimo-v2.6-pro: #1, #4 (2) | mimo-pro "most patient, surprisingly prose" → thorough bulleted condensing |
| creative-writing | gpt-5.6-luna (10) | — | unchanged |
| translate | qwen3.7-plus (10) | — | BenchLM-multilingual strongest |
| non-english-qa | qwen3.7-plus (10) | — | same |
| code-easy | deepseek-v4.1-flash (2) | mimo-v2.6-flash: #0,#6,#8,#9; qwen3.8-flash: #1,#7; minimax-m4: #2,#4 (8) | mimo "quick simple code edits/one-liners"; qwen3.8 BenchLM coding 59.2; m4 PlotlyDataAnalytics 41/43 → SQL + pandas. Seed-42 holdout for code-easy = [0,9], so mimo kept 4 bases → ≥2 train bases |
| code-debug | deepseek-v4.1-flash (7) | glm-5.4: #4,#6,#9 (3) | glm-5.4 KingBench tool-calls 31/31, chained debugging → JOIN fanout, dict-comprehension, merge-10x |
| code-hard | hy4 (5) | grok-4.7: #0,#5; minimax-m3: #4,#6,#7 (5) | hy4 SWE-ML 82.9 default; grok CursorBench 46.3 editor-agentic → refactor prompts; m3 SWE-Pro 59 → concurrency/schema/caching design (holdout [6,8] → m3 keeps 2 train bases) |
| security-audit-hard | deepseek-v4-pro (7) | glm-5.4: #3,#5,#10 (3) | glm-5.4 Prancer exploit-grade chaining → eval, pickle, SVG-XSS |
| algorithm-math | deepseek-v4-pro (10) | — | unchanged |
| proof | gemini-4-argon (10) | — | unchanged |
| system-design | glm-5.3 (10) | — | unchanged |
| agentic-plan | **step-5 (6)** | glm-5.3: #2,#3,#4,#10 (4) | RE-DEFAULTED: step-5 AA ≈ preview+11 > glm-5.3 45 (Sep), +17 vs ds-pro, 40-53% fewer tokens; glm-5.3 pairs = proven multi-hour migration planning |
| devops | deepseek-v4.1-flash (7) | longcat-2.5: #3,#5,#10 (3) | longcat Terminal-Bench 88.4 → terminal-forensic prompts |
| long-log | deepseek-v4.1-flash (10) | — | unchanged |
| long-doc | kimi-k3.1-pro (10) | — | 1M-ctx careful contract reading |
| classify-meta | claude-haiku-5-5 (7) | minimax-m3.1-flash: #1,#5,#9 (3) | m3.1 Automation-Bench 62 → routing/priority/category tickets |
| ambiguous | gpt-6-luna (10) | — | unchanged |
| systems-rust | hy3 (10) | — | unchanged |
| frontend | qwen4-max (7) | minimax-m3.1-flash: #3,#5,#8 (3) | m3.1 one-pass front-end praise → CSS/Tailwind/semantic-HTML |

Model → train bases: ds-flash 22, hy4-flash 24, qwen3.7-plus 16,
glm-5.3-flash 14, ds-pro 13, glm-5.3 11, hy3/gpt-5.6/kimi/gpt-6/gemini 8 each,
m3.1-flash 6, haiku/qwen4-max/step-5 5 each, hy4/glm-5.4 4, longcat 3,
mimo-flash/qwen3.8-flash/mimo-pro/grok/m3/m4 2 each.
**No rows (honest distractor options): hy4-preview, kimi-k3, qwen3.8-max.**
All labels have ≥2 train bases; longcat/m3.1/qwen3.8 have no eval expected
rows (seed-42 holdout drew non-pair bases) — false positives still penalize.

Descriptions: 16 existing kept (cost phrasing untouched where still true);
11 appended (capability-first, <=60 chars).

**head-max-len verdict (measured in container):** 27-option head needs 496
tokens (451 options + 42 instructions); `--head-max-len 512` is the smallest
budget with no per-option re-slice (320 would cut options to 11 tokens).
Hub default 256 collapses the question (options_distinct 26/27, instructions
cut to ~8 tokens) → zero-shot baseline MUST be measured with the new
`laya-evals run --head-max-len 512` flag (added this session; documented in
docs/evals.md; test_evals_api.py green 69/69).

Baseline (27-option, head 512, CPU): **acc 0.0659 / ECE 0.3875**, conf
0.4533, p50 ~2745 ms (random 1/27 = 0.0370; hub-default-head run scores
0.0419 ≈ chance). Dry-run: 497 train items, 384 updates / 24 epochs, 0 skipped.

## Workflow state

- [x] Phase 1 drift check (exit 1: 12 models)
- [x] Phase 2 research (12 briefs + gap-fill batches 1-4)
- [x] Phase C decision table (above)
- [x] Phase 3 edit gen_dataset (27 options, full re-judgment; 552/167, 0 thin)
- [x] Phase 4 verify (drift exit 0; gates green; notebook assert 27 +
      head 512 + baseline constants; README/RETRAIN/docs updated; plugin synced)
- [x] Phase 5 handoff composed (session report)

## Kaggle retrain result (27 options) — verified 2026-12-05

- Run clean: log `notebook5317d26903.log` — assert 27 passed, rows 552/167, dry-run 497/384
  updates/0 skipped, `--head-max-len 512` used, no errors. Report `questions_sha256`
  9f5124f5... == local `questions_fingerprint(router-eval.jsonl)` (same questions evaluated).
- Checkpoint `kaggle-out/routing-checkpoint/`: 1.3G, questions.json content-identical to
  routing/questions.json (trailing newline only), rl_agent_config head_max_len 512,
  max_len 1024, fine_tuned true.
- **Held-out: acc 0.6886 / ECE 0.1605** (baseline 0.0659/0.3875, delta +0.6227/-0.2270).
  Beats acceptance floor decisively; below old headline 0.7904 — but that number was on
  OLD labels/16 options. Decomposition: 28/167 rows (16.8%) relabeled by the re-judgment →
  42.9% acc there; unchanged-label rows 74.1%; **original-29 live prompts 40/44 = 90.9%**
  (old ckpt headline was 79.0); synthetic holdout rows 61%.
- Thin-label debt (this ckpt): glm-5.4 0/6 (picked 1x), haiku 0/6 (picked 0x), m3 0/3 (0x),
  hy4 0/3, mimo-pro 0/1, qwen4-max 3/6. Train support: m3 6, glm-5.4 12, hy4 12, haiku 15
  rows vs hy4-flash 72 / ds 66. Holdout drew the eval siblings of the only pair bases
  (glm-5.4: train #5, eval #3,#8). Never picked anywhere: haiku, hy4-preview, kimi-k3,
  mimo-pro, m3, qwen3.8-flash, qwen3.8-max (last 3 = intended distractors).

## Deploy + live check (2026-12-05, post-recreate)

- Deploy = recreate only: `kaggle-out/routing-checkpoint` is bind-mounted ro at
  `/models/router` (compose.http.yaml:99), `.env` LAYA_EXTRA_MODELS already points there.
- Live 29-prompt (`CRITERIA_FILE=routing/questions.json`): **25/29 = 86.2%**
  (prev ckpt 26/29 = 89.7%). 16 distinct models picked (was 12) — no collapse;
  step-5, grok-4.7, m4, glm-5.4, kimi, gpt-6, gpt-5.6, gemini, hy3 all routed.
- Misses: summarize→glm-5.3-flash (expected mimo-pro = the thin re-label, not adopted);
  code-switch→hy4-flash (expected qwen3.7-plus); code-review→ds-pro (expected ds-flash,
  both deepseek); security-audit→glm-5.4 (expected ds-flash — router followed the
  security-home policy; jsonl original row carries the stale code-debug categorization,
  so this "miss" is arguably the expected label being wrong).
- Local CPU cross-check ABANDONED (script bug: didn't stamp model=router → auto-routed
  to multilingual + 2.5G load, hogged CPU, killed). Kaggle CUDA numbers stand as
  authoritative: 0.6886 / 0.1605.
- `laya-evals` installed in container cannot resolve LAYA_EXTRA_MODELS names
  (hub registry only); repo evals_cli RouterRunner(router, head_max_len=...),
  evaluate(runner, ds, evaluators=default_evaluators(), config=...) is the local path
  (stamp model onto config/rows or Router auto-routes).

## Iteration: thin-label oversampling (2026-12-05)

- User chose one iterate cycle after the live 25/29 check.
- `gen_dataset.py`: after the sanity loop, labels below `OVERSAMPLE_BELOW`
  (= 8 bases x VARIANTS = 24 train rows) are tripled in the TRAIN split only,
  then the whole train list is shuffled with `Random(SEED)` so copies interleave.
  Eval dump order/inputs untouched by construction.
- Regenerated: train 552 -> **816** (13 labels x3); eval **byte-identical**
  (sha b44721983073f1793...), questions sha unchanged (af2675ac...), plugin in sync.
  Post-oversample min label rows = 18 (the six 6-base labels: qwen3.8-flash,
  mimo-pro, mimo-flash, m3, m4, grok-4.7); gates green; drift exit 0.
- Iteration acceptance: overall held-out clearly > 0.6886 (aim >= 0.72),
  glm-5.4/haiku/m3/hy4 expected-row recall no longer 0, summarize (mimo-pro)
  flips, then live 29 >= 27/29. Baseline for comparison unchanged: 0.0659 / 0.3875.

## Iteration 2: distinct bases, not copies (2026-12-05)

- Oversample attempt (x3 on 13 labels <24 rows) REGRESSED: run-2 = **0.5928 / 0.2692**
  vs run-1 0.6886 / 0.1605 (same eval byte-sha b4472198, same questions fp — comparable).
  Collapses: ds-pro 10/14->5/14, gemini 7/7->3/7, gpt-5.6 4/7->1/7, step-5 4/4->1/4,
  mimo-flash 4/7->0/7; 0-recall labels stayed 0 (haiku picked 9x, still 0/6).
  Root cause: duplicated rows shift gradient share but cannot teach unseen sibling
  texts — the 0-recall failure is text generalization, not frequency. Only gain:
  mimo-pro 0/1 -> 1/1 (summarize).
- Lever-2: **18 appended distinct bases** (train-only), `HOLDOUT_POOL = 10` pins the
  seed-42 draw to the first 10 bases so rng stream and eval stay byte-identical.
  Added: glm-5.4 +2 debug (retry chain, stale-rollout) +2 security (path traversal, SSRF);
  haiku +4 classify (bucket/billing/spam/severity); m3 +3 code-hard (torn state,
  RabbitMQ->Kafka cutover, monorepo split); hy4 +3 code-hard (auth merge, flag cleanup,
  settings refactor); mimo-pro +2 summarize (breaking-changes bullet, incident timeline);
  qwen4-max +2 frontend (responsive settings page, CSS tabs).
  Regenerated: train 552 -> **606**; eval sha unchanged b4472198; questions unchanged;
  target rows: glm-5.4 12->24, haiku 15->27, m3 6->15, hy4 12->21, mimo-pro 6->12,
  qwen4 15->21; no duplicated rows anywhere; gates + drift 0 green.
- Checkpoint history: `kaggle-out/routing-checkpoint.old1` = Dec-3 (0.7904, 16-opt),
  `.old2` = run-1 (0.6886, KEEP — best 27-opt), `routing-checkpoint` = run-2 (0.5928).
  Run-3 acceptance: same targets as iteration 1 (>= 0.72 overall, 0-recall labels
  gain, summarize mimo-pro holds, then live >= 27/29).
- Environment note: serve container `laya-laya-serve-1` is currently NOT in
  `docker ps -a` (stack down) — needed for dry-run verification and the live check;
  bring back with `docker compose -f compose.yaml -f compose.http.yaml -f compose.cuda.yaml up -d`.
- README dry-run block (552/497) still quotes run-1 output — refresh after run-3's log.

## Run-3 result: distinct bases — partial success, headline fail (2026-12-05)

- Run-3 (train 606): **0.6347 / 0.2130** — beats run-2 (0.5928), loses to run-1
  (0.6886). Same eval sha/fp, comparable. Dry-run verified: 606 rows, 546 items,
  432 updates (README block refreshed).
- Per-label vs run-1: FIXED m3 0->1/3, mimo-pro holds 1/1; UP hy4-flash 17->19/22,
  ds-flash 14->17/19; DOWN qwen3.7 12->9, ds-pro 10->7, mimo-flash 4->0 (0 picks),
  gpt-6 6->2, kimi 7->6, qwen4 3->2. **glm-5.4 0/6 and haiku 0/6 AGAIN 0** despite
  8 and 9 distinct train bases — their held-out siblings (SQL-JOIN debug, pandas
  merge, sentiment, partner-triage) are intrinsically read as ds/hy3/m3.1 territory;
  frequency and diversity levers both failed => not a data-shape problem, those two
  capability assignments are text-feature-ambiguous for this head.
- Two iteration levers tried, both lose to run-1 overall. Conclusion: run-1 (0.6886,
  .old2) stays the best 27-option artifact; the 0-recall rows are capability-table
  judgment calls the model disagrees with (defensible picks: hy3 on JOIN debug,
  ds on sentiment). Optional alternative if ever needed: re-judge those 12 rows in
  the teacher (changes expected, not the model) — flagged, not done.

## Ship state: run-1 deployed and live-verified (2026-12-05)

- User reverted folders: routing-checkpoint = run-1 (0.6886, ECE 0.1609 in
  ckpt train_report / 0.1605 in eval report, head 512, questions content-equal),
  run-2 preserved as .old3, run-1 backup .old2 consumed by the swap. Stack
  recreated healthy.
- Live 29 re-check on deployed run-1: **25/29 = 86.2%, 16 distinct models** —
  identical to run-1's first live check (misses: code-review ds-flash->ds-pro,
  summarize mimo-pro->glm-5.3-flash, code-switch qwen3.7->hy4-flash,
  security-audit ds-flash->glm-5.4, the last two being stale-categorization
  artifacts). Base multilingual live = 2/29; typed-decisions control 0/29.
- Docs refreshed: README result block (2026-12-04, 0.6886/0.1605, live 25/29),
  README "12 distinct" -> 16, README dry-run block -> 606/546/432 (run-3 log,
  provenance fixed), RETRAIN acceptance (beat 0.0659, >= shipped 0.6886, 0.79
  flagged non-comparable), model-card rewritten (27-model, capability-first,
  0.6886/0.1605, base 2/29, revision d271d562 confirmed current on hub).
- HF push left to user: model card must land as README.md on the hub.

## Hermes fallback chain incident: cold-start timeout + region 400 (2026-12-05)

- User wired the fallback list into hermes (13 models, intelligence-ordered,
  default deepseek-v4-pro) and live-tested. Two failures chained, one benign:
  1. **Router decision TimeoutError** — first `/v1/systemone` after the stack
     recreate lazy-loads the 1.3G checkpoint (+ CUDA init) and outlasted the
     plugin's 2.0s timeout. Evidence: container started 19:59Z, no POST access
     line before 21:55Z (health checks never load models), the truncated-request
     warning logged but response never completed (client gone); warm re-test
     106ms. Plugin failed open correctly, request stayed on the default.
  2. **HTTP 400 region** — the OpenCode workspace privacy region was set to
     "Europe and US"; deepseek-v4-pro is hosted outside those regions, so the
     console rejected it. This is a workspace setting, NOT a quota and NOT the
     catalog's `limited_regions` flag (which is false for deepseek; only
     muse-1.2/1.3, beam, jev-1.14 carry it). glm-5.4 (fallback #2) worked.
  3. `state truncated ... state_tokens_dropped=596` — benign by design
     (docs/http-api.md:319): state ~1.1k tokens > head budget 512.
- Fixes: user selected **Global** region in the OpenCode console (router's top
  picks are deepseek — EU/US-only would 400 every ds routing and burn the
  fallback chain each turn; retraining without deepseek would gut the eval);
  plugin default `timeout_s` 2.0 -> 5.0 (plugin.yaml + __init__.py + README);
  warmup curl documented in routing/README.md Deploy section — one dummy
  systemone POST right after `up -d` triggers the lazy load before hermes
  needs it (verified: 200 in 56ms warm).
- Fallback chain itself worked exactly as designed: ds-v4-pro 400 ->
  glm-5.4 took the turn, plugin "hands off" during hermes fallback.

## Plugin cache-aware routing: sticky sessions + cost-gated switches (2026-12-06)

- Motivation: Go allowance burn is dominated by per-turn model switching —
  provider prompt caches are keyed per model (verified in Hermes source:
  hermes_cli/model_selection_guards.py, DEFAULT_CONTEXT_CACHE_SWITCH_THRESHOLD
  = 100k, fires only on selection surfaces our middleware bypasses), so a
  switch re-reads the whole context at full input price (GLM-5.4 5.4x, Kimi K3
  10x, DS-flash 50x vs cache read). 13M tokens / ~$5 died in <2h this way.
- Implemented in routing/hermes-laya-router:
  - **Decide once per turn**: turn-start detected via the unseeded turn
    primary; tool-loop follow-ups re-apply the turn route with no laya call
    (also kills the per-iteration 0.8-2.2s GTX 1050 decision latency).
  - **Sticky session**: a switch must clear the gate, in order: ctx <
    switch_free_tokens (8000) -> always; compaction reset (ctx < 60% of last
    seen) -> always; re-read <= switch_max_cost_usd ($0.05) -> allowed (makes
    every cheap-input model always switchable; ds-flash stays under $0.05 to
    ~333k tokens); costlier -> needs the SAME expensive pick on consecutive
    turns AND conf >= expensive_conf_gate.
  - **Confidence gate grounded in measured distribution**: eval conf max is
    0.895 (p50 0.886) — a 0.90 gate would never fire; conf >= 0.88 -> 83%
    accuracy, below -> 35%. Settled on 0.85 (user asked to lower from the
    0.88 proposal; >= 0.85 cohort is 78.5% accurate, still 2.2x the below
    cohort).
  - **Cost table**: routing/gen_model_costs.py regenerates model-costs.json
    from the live Go catalog (32 chat models). Degradation is two-tier: a
    loaded table missing a model -> keep sticky; a missing/unreadable table
    -> permissive routing (never disable the router over unknown prices).
  - dry_run never mutates routing state; legacy per-call behavior remains
    available via sticky: false.
- Verification: tests/test_hermes_laya_router.py (23 plain-assert checks:
  turn-start-only, follow-up reuse, every gate branch, compaction, unknown
    entry, missing table, hands-off, dry-run purity, legacy mode, fail-open,
  bounded stores under 64 threads). Rollout: user re-copies the plugin to the
  VM, reloads the gateway, optionally dry-runs one session, then measures
  GET /v1/usage before/after. state_max_chars: 1200 recommended on the VM
  (serve reads ~670 state tokens; ~2s decisions drop to ~1s).
- Next phase (separate): cost-aware retrain via RETRAIN.md once burn numbers
  from this change alone are known.

## Phase-2 cost-aware retrain: decision record (2026-12-06)

- **Baseline (measured, `check_eval_burn.py` on run-1's report):** mean
  pick-burn **0.03036**/M over 167 eval picks; expected-label burn 0.02951.
  gemini-4-argon proof picks (x10, 0.267/M) were ~53% of the total; ds-pro
  x14 the next block. `check_eval_burn.py` reproduces both numbers exactly
  and fails the 0.010 bar on the old report (validated).
- **Target negotiation:** 7.5x (0.004) rejected as mathematically
  unreachable — label-level floor is 0.0065 with NO premium at all
  (everything hard -> hy4), 0.0078 with ds-pro on security only. Locked
  **variant B**: ds-pro survives ONLY for security-audit-hard (6 eval
  states); hy4 owns algorithm/proof/long-doc; everything else <= 0.0075.
  Exact expected-burn after regeneration: **0.00640** (4.6x) — better than
  the label-level estimate because security holds 6 not 7 eval states.
- **Shortlist pruned 27 -> 12** (kept: hy4-flash, ds-flash, glm-5.3-flash,
  mimo-flash, hy3, hy4, qwen3.7-plus, glm-5.3, ds-pro, m3, m3.1-flash,
  qwen3.8-flash). 15 drops + subq-savant-1.4-free (released 2026-12-06:
  free, not ZDR, "limited time" — never shortlist) recorded with one-line
  reasons in check_model_drift.py DELIBERATELY_SKIPPED; drift check exits 0
  via the SKIPPED mechanism (new models outside the list still trip exit 1).
- **Honest quality downgrades, ratified:** proof -> hy4 (the 53% lever;
  gemini was the catalog's worst burn); classify/ambiguous -> glm-5.3-flash
  (also fixes run-1's 0/6 haiku recall debt). Mitigation: plugin conf-gate
  (0.85) + Hermes fallback chain.
- **code-debug chain-walks -> minimax-m3** (the one decision researched
  live): the 2 appended glm-5.4 chains (payment idempotency, stale-pod
  rollout) pin to m3 over ds-flash-fold / glm-5.3 / hy4. Evidence:
  r/MiniMax_AI 1vklybu top reply — "an incredible architect, debugger, and
  gap analyst" on explicitly-sequenced analysis; AA-LCR 83 > glm-5.3's
  79.7; SWE-Pro 59; label-coherent with m3's 7 code-hard cross-service
  pairs; burn 0.005 vs glm-5.3 0.007 / hy4 0.0139. glm-5.3 rejected:
  benchmark margins are terminal-execution-skewed (TB-4.0 41.9 vs 2) which
  a routed completion turn never does, and it already inherits
  agentic-plan + system-design (label-mass dilution). The 3 holdout-pool
  glm-5.4 pairs fold to the ds-flash default.
- **Regeneration invariants verified:** eval stays 167 rows / same states /
  new labels (no category added/removed/reordered -> seed-42 holdout
  byte-identical by construction); all 12 labels have >= 6 train rows;
  instructions text unchanged; only hy4 ("+ proofs") and ds-pro
  ("- algorithms") descriptions changed among kept ids.
  New shas: router-eval dfac27ae04dc8c37, questions 49e7c92624175e6d,
  router-train 1f08afe116ef76b5. Old eval sha b4472198 / questions
  af2675ac retire (run-1/2/3 comparisons stay valid within their own era).
- **head-max-len re-measured (tokenizer from kaggle-out/routing-checkpoint,
  build_head replication):** 12-option head = 250 tokens natural
  (42 instructions + 205 options, avg 17.1/opt, max 25). --head-max-len 256
  renders it whole (42/42 instructions, 12/12 options distinct, no
  per-option re-slice); 192 would cap options at 14 tokens. Hub default 256
  now fits — the 27-option "never serve at 256" warning is history.
  gen_dataset.py hint + notebook cells 3/4 updated; notebook cell 2 asserts
  12; cell 5 notes the 0.0659/0.3875 constants are 27-option historical
  (12-option zero-shot floor ~1/12 = 0.083, re-measure if near).
- **Acceptance for the new checkpoint:** accuracy >= 0.65 vs new labels AND
  mean pick-burn <= 0.010 (check_eval_burn.py) AND security-audit recall on
  ds-pro AND ECE reported. 0.6886 (run-1) is not comparable — different
  labels.
- **Deploy ordering trap (documented in retrain-phase2-plan.md Phase 6):**
  the live serve still runs the 27-option run-1 ckpt; do NOT re-copy the
  plugin (with its now-12-option questions.json) to the VM until the new
  checkpoint is deployed locally. At swap time: regen model-costs.json,
  raise switch_max_cost_usd -> 0.50 (big-context entry to glm-5.3 is worth
  0.07% of its $200 cap), then measure GET /v1/usage.

## Phase-2 retrain run: results (2026-12-06, Kaggle 2xT4, ~13 min)

- Notebook log: dry-run 606/167 rows, 0 skipped, 432 updates; assert 12 passed;
  head 256; checkpoint layout OK; zip 1199 MB.
- **Acceptance — all bars clear:**
  - `choice_accuracy` **0.8024** (bar 0.65; best of any run: run-1 0.6886
    on 27-opt, 16-opt 0.7904 — different labels, but this leads its era)
  - **ECE 0.0951** (run-1 0.1605; conf 0.8544 — the plugin's 0.85
    expensive_conf_gate now sits right at the calibrated mean)
  - mean pick-burn **0.00731**/M via `check_eval_burn.py` (bar 0.010;
    **4.16x** below run-1's 0.03036; expected-label burn 0.00640)
  - security-audit recall **5/6 on ds-pro** (the one miss fell DOWN to
    ds-flash — fail-cheap direction)
- Pick distribution (167): glm-5.3-flash 36, hy4 25, ds-flash 24,
  hy4-flash 21, glm-5.3 14, qwen3.7-plus 11, hy3 11, ds-pro 10,
  m3.1-flash 8, qwen3.8-flash 5, m3 2 — exactly the cheap-first shape.
- Zero-shot on the new labels (base ckpt, from train_report delta):
  ~0.2156 (12 options give the base real signal; 1/12 = 0.083 is the floor,
  the fine-tune is 3.7x zero-shot).
- Checkpoint integrity verified: questions.json content-identical to
  routing/questions.json (12-option), rl_agent_config head_max_len 256 /
  max_len 1024, ECE 0.1594 -> 0.095. Base revision still
  `d271d5625fc09acfb6e28398584275fdbec9134` (unchanged since 2026-12-03).
  HF upload DEFERRED by user — this version stays local for now;
  model-card.md numbers update when that decision changes.
- Checkpoint history after the unzip: `routing-checkpoint` = phase-2
  (0.8024, 12-opt, head 256); **`.old3` = run-1 0.6886 (27-opt, head 512,
  the rollback target)**; `.old2` = 27-opt 0.6347 (appended-bases
  iteration); `.old`/`.old1` = 15/16-opt era.
- Honest nits (not blockers): mimo-v2.6-flash recall 0/7 — its quick-edit
  pair states (6 train rows, thinnest signal) go to qwen3.8-flash (4),
  hy4 (2); both cheap, burn-neutral. ds-pro draws 5 misroutes (3 from
  hy4-expected, 2 from ds-flash-expected) — the premium overhang is why
  pick-burn 0.00731 > expected 0.00640; still 27% under the bar.
- Next (separate steps, user-gated): deploy to serve (container currently
  down — start stack), warmup curl, live 29-prompt check, THEN the VM
  plugin swap (12-option questions.json must not reach the VM before the
  new checkpoint serves), regen model-costs.json, switch_max_cost_usd ->
  0.50, GET /v1/usage before/after.

## Phase-2 deploy + live check (2026-12-06)

- Deploy = `kaggle-out/routing-checkpoint` was already the bind-mounted source
  (compose.http.yaml: `./kaggle-out/routing-checkpoint:/models/router:ro`),
  so the user's unzip placed the phase-2 checkpoint in the serving path;
  `docker compose -f compose.yaml -f compose.http.yaml -f compose.cuda.yaml
  up -d laya-serve` recreated the container. .env pins
  LAYA_PRELOAD=1/LAYA_MODELS=router — no cold-start trap; healthy in ~15s.
- Warm POST 636ms. Live 29-prompt check (CRITERIA_FILE=routing/questions.json,
  CHECKPOINTS=router): **23/29 = 79.3%** vs teacher, live pick-burn
  **0.00792**/M (run-1: 25/29 on its own labels at ~0.030/M burn), decisions
  243-353ms (was ~800ms floor with the 27-option head).
- Misses: #4 slugify -> qwen3.8-flash (the known mimo thin-signal nit);
  #7 sql-injection and #23 eval-endpoint -> ds-pro (security-flavored prompts
  escalating to the premium tier — defensible judgment, and the plugin's
  persistent-pick + conf-0.85 gate rate-limits the burn); #10 sqrt2-proof ->
  hy3 (the real quality miss); #18 Arabic code-explain -> hy4; #20 regex ->
  ds-flash. All misses cheap-to-mid except the two ds-pro escalations.
- Swap-time plugin changes: model-costs.json regenerated (32 chat models,
  includes today's subq-savant-1.4-free); `switch_max_cost_usd` default
  0.05 -> **0.50** (plugin.yaml + __init__.py + README) — a $0.14 re-read
  into glm-5.3 is 0.07% of its $200 cap, so the cheap-first router can enter
  its workhorse at big contexts. Tests: the two gate-logic scenarios now pin
  the threshold explicitly; one new check asserts the 0.50 default;
  **24/24 passing**.
- Remaining (user-side, VM): re-copy routing/hermes-laya-router to
  ~/.hermes/plugins/laya-router (its questions.json is now 12-option —
  safe, the new checkpoint is live), reload the gateway, optionally dry-run
  one session, set state_max_chars: 1200, then measure GET /v1/usage
  before/after a representative session.

## Burn-normalized switch gate (2026-12-06, live incident fix)

- **Incident (user's VM logs):** maintenance/debug session, ctx ~130k: the
  router picked ds-pro at conf 0.123 and the gate let it through as "cheap
  re-read ($0.086 <= $0.50)". Root cause: the 0.05 -> 0.50 raise I made at
  swap time was dollar-denominated, and dollars under-price low-cap premium
  models — $0.086 is 0.57% of ds-pro's $15 monthly cap (vs glm-5.3 at the
  same ctx: $0.182 but 0.09% of its $200 cap). At 0.50, ds-pro was freely
  enterable at ANY realistic context, effectively disabling its only
  protection (persistent pick + conf 0.85), which the weak conf-0.123 pick
  would have failed under the old 0.05 gate.
- **Fix (the flagged allowance-normalization):** `_gate_switch` rule 3 is now
  burn-primary — cheap re-read iff `ctx/1M x input/cap <= switch_max_burn`
  (new key, default **0.002** = 0.2% of the target's monthly cap) AND
  `<= switch_max_cost_usd` (kept as the secondary dollar ceiling); cap-less
  cost entries fall back to dollars alone. Gating thresholds at default:
  ds-pro >45k tok, hy4 >144k, glm-5.3 >286k, m3 >400k, ds-flash >1.3M,
  hy4-flash never.
- Incident replay with the real cost table: ds-pro@130k conf 0.123 ->
  vetoed ("switch burn 0.0057 > 0.0020"); repeated with conf 0.9 -> allowed
  (the rare-hard-task channel survives); glm-5.3@130k / hy4@130k /
  ds-flash@500k -> freely allowed. Log lines now carry burn alongside
  dollars.
- Tests: fixture gains a cap-less model; new checks for the low-cap veto,
  persistent-confident pass at defaults, high-cap workhorse at 250k, and
  the cap-less fallback; the dollar-pinned scenario stays. **27/27 passing.**
- plugin.yaml + README: `switch_max_burn` documented; module docstring
  updated. User re-copies the plugin to the VM to pick this up.

## Plugin v3: metering + substitution + session-id experiment (2026-12-06)

- **Metering (Phase M):** `post_api_request` + `post_auxiliary_call` observers
  record per (session, model): OpenCode `allowance` (fallback: `cost`/
  `list_cost`, then flat token fields), requests, in/out/cache_read/
  cache_write tokens -> `~/.hermes/laya-allowance.json` (atomic write, one
  warning if unwritable, fail-open). `meter_debug: true` one-shot dumps the
  first payload's keys — settles which usage fields the VM's Hermes build
  exposes. Every routed decision (state 600-char, pick, target, conf, ctx,
  gate reason) appends to `~/.hermes/laya-decisions.jsonl` — the Phase-3
  retrain evidence base, accumulating from day one. Dry-run stays pure (no
  file writes). `allowance_report.py` prints per-session/per-model allowance
  tables + the live conf histogram + substitution counts.
- **Substitution (Phase X):** `substitute_expensive: true` — a cost-vetoed
  pick (not cost-unknown) routes to the highest-probability runner-up whose
  gate reason is an always-cheap one (small ctx / compaction / cheap
  re-read); the persistent-confident rule stays exclusive to the model the
  router actually repeats. Same decision response, zero extra Laya calls;
  the substitute adopts the session route; runner-up == session route or
  nothing qualifying keeps sticky (pre-v3 behavior).
- **Session-id per model (Phase S):** `session_id_per_model: false` by
  default. ON appends `::<target>` to the request's existing
  `x-opencode-session` (case-insensitive key scan of
  `request["extra_headers"]`; never fabricated when absent; applied at both
  rewrite sites — turn-start and follow-up re-apply). Verified against
  Hermes source (user probe): the header rides on kwargs["extra_headers"]
  merged in `build_api_kwargs` BEFORE middleware, and per-request values
  win — so the plugin can overwrite it, no Hermes patch needed. The
  A->B->A experiment's verdict is read from the meter: a warm return shows
  a cache_read spike on the return call. Off = the documented
  one-stable-id-per-conversation contract.
- **Retrain decision deferred** to ~1-2 weeks of meter + decision-log
  evidence: live p50 conf (the synthetic-eval conf p50 is ~0.85; the real
  maintenance session showed 0.12-0.17), systematic misroute clusters, and
  no burn regression. The decision log builds that dataset automatically.
- Tests: `tests/test_hermes_laya_router.py` extended to 50 checks — meter
  envelope + fallback fields + aux + persistence + off-switch + debug
  one-shot; decision-log record + dry-run purity; substitution (runner-up
  wins, adopted, no-probs sticky, runner-up==route sticky, persistent
  beats substitute, off-switch); session-id (off default, per-model,
  mixed-case key, follow-up re-apply, absent never fabricated).
  **50/50 passing.** plugin.yaml 0.1.0 -> 0.3.0.

## Metering v2: Hermes-normalized usage + hy3 CRITICAL drift (2026-12-07)

- **Live payload verdict (user's VM dump):** Hermes normalizes usage into
  its own fields — `input_tokens` (excludes cache reads; 344137),
  `output_tokens` (186), `cache_read_tokens` (7808!), `cache_write_tokens`,
  `reasoning_tokens`, `prompt_tokens` (whole prompt = input + cache_read),
  `total_tokens`. No top-level `cost`/`opencode.allowance`. The meter now
  reads these names first (envelope + OpenAI fields stay as fallbacks), so
  real in/out + cache counters flow — the Phase-S experiment's cache_read
  verdict is readable.
- **Allowance source order:** relay envelope in top-level usage -> relay
  envelope inside the sanitized `response` payload (meter_debug v2 dumps
  response keys + its usage to settle this on the next debug turn) ->
  **estimated** from real tokens x model-costs.json (gen_model_costs.py now
  records output prices; entries flagged estimated/(est) in report + log).
- **plugin.yaml 0.3.1:** `provides_hooks: [post_api_request,
  post_auxiliary_call]` clears the doctor warnings. The pacman/uv "install
  out of sync" warning is Hermes-side housekeeping, unrelated.
- ** incidental catch — CRITICAL drift:** regenerating model-costs.json
  found the catalog shrank 38 -> 36 models: **hy3 is gone from the live
  catalog** (a trained label — requests would 404). Mitigation already in
  place: the regenerated cost table no longer prices hy3, so any hy3 pick
  dies in the gate as "cost unknown" -> keep sticky; the plugin can never
  route to it. The deployed 12-option checkpoint still knows hy3 as an
  option (occasionally wasting a pick that gets vetoed, costing nothing).
  Proper fix = teacher edit (SHORTLIST 27->... currently 12 -> 11,
  systems-rust re-map) + retrain — folded into the deferred Phase-3
  retrain unless it becomes urgent. Drift checker now exits 2 as the
  honest standing alarm for this.
- Tests: 50 -> **53 checks** (Hermes-normalized extraction, estimation
  with the exact live dump numbers, response-payload allowance preference)
  — all passing.

## HF split: -frugal repo for the cheap-first checkpoint (2026-12-07)

- The 27-option capability-first checkpoint (0.6886, the pushed
  crymfox/laya-router-opencode-go) is preserved at
  `kaggle-out/routing-checkpoint.old3`; the deployed 12-option cheap-first
  checkpoint (0.8024) lives at `kaggle-out/routing-checkpoint`. They are two
  products, not two versions: each is welded to its own questions.json
  (option markers), and the labels encode opposite policies — pushing the
  frugal one as a new revision of the old repo would have silently changed
  what the model does.
- New card `routing/model-card-frugal.md` (lands as README.md on the hub,
  same as the first push): allowance-first positioning, 0.8024 / ECE 0.0951,
  **pick-burn 0.00731 vs 0.03036 (4.16x)** as the distinguishing metric,
  12-option tier table, hy3 dead-option caveat (catalog removal 2026-12-07,
  gated at serving by the plugin), serve-only-with-bundled-questions warning.
- `routing/model-card.md` (the old repo's card) gains the disambiguation
  header: capability-first/27-option, pointer to -frugal, hy3-left note.
- Push is manual (user), same procedure as the first one; Phase-3 lands as
  a new revision of the frugal repo when it happens.

## Repo split (2026-12-07)

- The routing project now ships as two standalone repos, both initialized
  in place (nothing moved): **hermes-laya-router** (the plugin — its
  pre-existing initial commit plus a v0.3.1 commit; test suite copied into
  tests/ with the import path adjusted, 53/53 passing from the new
  location) and **laya-router-training** (this repo: generator, checks,
  notebook, docs, datasets, cards). The training repo's .gitignore lists
  hermes-laya-router/ so the nested plugin repo is never swallowed; the
  Laya repo's own .gitignore already ignores routing/ wholesale, so the
  upstream checkout is untouched.
- README.md got the front-door rewrite (repo-root paths, companion-repo
  block, bind-mount deploy section — the old docker-cp flow kept as the
  alternative); RETRAIN.md and retrain-phase2-plan.md carry path-convention
  headers; research-notes.md stays verbatim as the historical journal.
- Checkpoint repos on HF stay the distribution channel for weights
  (`laya-router-opencode-go` capability-first, `laya-router-opencode-go-frugal`
  allowance-first); both model cards now document the serving mount.
