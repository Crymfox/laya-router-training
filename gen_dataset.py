#!/usr/bin/env python3
"""Generate Laya fine-tuning data for OpenCode Go model routing.

Emits, next to this script:
  router-train.jsonl      training cases (state / questions / expected)
  router-eval.jsonl       held-out cases, incl. the 29 original route-eval prompts
  router-train-ctrl.jsonl positive control: state prefixed with `label=<model>; `
  questions.json          the single choice question, for inference and laya-route-eval.sh

The label policy is a deterministic teacher distilled from capability
research: web benchmarks (SWE-bench, Terminal-Bench, AA Index, BenchLM,
KingBench, ...), vendor specs, and firsthand reports — then re-balanced for
allowance burn (Phase-2 cost-aware retrain, 2026-12-06): the plan is
flat-rate but monthly-capped, so labels weigh price / monthly cap per 1M
tokens alongside capability. Premium models survive only where a
capability-critical category earns them (security audits -> ds-pro);
everything else lands on the cheapest model proven to handle it. Option
descriptions state strengths, not price tiers, so inference still weighs
capability first. Models that train on prompts (muse-spark, iceman) are
never routable; other catalog exits are justified in check_model_drift.py's
DELIBERATELY_SKIPPED.

Stdlib only. Run:  python3 gen_dataset.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 42
VARIANTS = 3          # surface variants per base prompt
HOLDOUT_PER_CAT = 2   # base prompts held out per category (of 10)
HOLDOUT_POOL = 10      # only the first 10 bases are holdout-eligible: bases appended
                       # past that stay train-only, keeping the eval split byte-identical

# --- the routable shortlist: label -> what the model is best at (option rendering) ---
# Phase-2 prune: 27 -> 12 options. Dropped ids and their justifications live
# in check_model_drift.py's DELIBERATELY_SKIPPED; re-map evidence in
# research-notes.md.
SHORTLIST: dict[str, str] = {
    "deepseek-v4.1-flash": "daily coding, debugging, log triage; images, 1M ctx",
    "glm-5.3-flash":       "steady general work, email and summaries",
    "mimo-v2.6-flash":     "quick simple code edits, minimal output tokens",
    "hy4-flash":           "precise instructions and tool use; 1M ctx",
    "hy3":                 "systems, C++ and Rust internals",
    "hy4":                 "repo-level coding, agentic SWE, proofs; 1M ctx",
    "qwen3.7-plus":        "translation, multilingual QA, visual reasoning",
    "glm-5.3":             "long-horizon agents, architecture, planning",
    "deepseek-v4-pro":     "hardest reasoning, security review",
    "minimax-m3":          "frontier agentic coding, 1M multimodal",
    "minimax-m3.1-flash":  "fast front-end one-pass, ticket automation",
    "qwen3.8-flash":       "fast Qwen coder, 1M context",
}

INSTRUCTIONS = (
    "Route this prompt to the single model best suited to answer it: match the task "
    "type and difficulty to each model's stated strengths. Models that train on your "
    "data are not in this list."
)

QUESTION = {
    "type": "choice",
    "instructions": INSTRUCTIONS,
    "criteria": SHORTLIST,
}
QID = "target_model"

# --- category -> (default expected label, base prompts) ---
# A base prompt is either plain text (takes the category's default label) or a
# (label, text) pair pinning one prompt to another shortlist model; pairs carry
# the within-category capability split (decision table in research-notes.md).
# frontend is last so the seed-42 holdout draws of earlier categories stay
# byte-identical.
CATEGORIES: dict[str, tuple[str, list]] = {
    "chit-chat": ("hy4-flash", [
        "Hey! How is it going? Just saying hi.",
        "Good morning! Hope you're having a good week.",
        "Thanks for your help last week, really appreciated it.",
        "What do you think about the weather lately?",
        "I'm bored, tell me something fun.",
        "Happy Friday! Any plans for the weekend?",
        "Can you say something encouraging? I have a tough day ahead.",
        "Hi there, just testing if you're online.",
        "What's a hobby you'd recommend for someone with two free hours?",
        "Send my regards to the team, tell them the demo went well.",
    ]),
    "trivial-qa": ("hy4-flash", [
        "What is the boiling point of water at sea level, in Fahrenheit?",
        "What is the capital of Portugal?",
        "How many ounces are in a pound?",
        "What day of the week was January 1, 2024?",
        "What is the chemical symbol for gold?",
        "How tall is Mount Everest in meters?",
        "What is the smallest prime number?",
        "How many minutes are in a day and a half?",
        "What is the ISO country code for Canada?",
        "What's the square root of 144?",
    ]),
    # hy4-flash owns extraction end-to-end: "follows precise instructions very
    # well" (firsthand); the old mimo/hy4 split was a cost-era call.
    "extract-format": ("hy4-flash", [
        'Extract as JSON with keys order_id, date, total, customer: "Order #4812 shipped on Nov 3, total $59.99, customer Ana Reyes."',
        "Fix the typo in this sentence: \"The adress was wrong.\"",
        "Reformat this as a bulleted list: apples 3, bananas 5, cherries 12",
        "Turn these into a CSV with headers name,email: Bob bob@x.com, Cal cal@y.com",
        "Extract the phone numbers from: call 555-1234 or (555) 9876, ext 22",
        "Make this one line: Name: Ada. Role: Engineer. Status: Active.",
        "Split this into first name and last name: \"Maria del Carmen Rodriguez\"",
        "List the unique file extensions in: report.pdf, notes.txt, report.pdf, image.png, notes.txt",
        "Convert this to 24-hour time: quarter past seven in the evening",
        "Pull the prices out: small $4.99, medium $6.49, large $8.00 (tax not included)",
    ]),
    "email-draft": ("glm-5.3-flash", [
        "Write a short polite email asking a client to approve the revised project timeline by Friday.",
        "Draft a follow-up email after a sales meeting, proposing a demo next Tuesday.",
        "Write an email calling a meeting to order and listing three agenda items.",
        "Draft a polite decline to a vendor who quoted twice our budget.",
        "Write an email to a colleague asking for the Q3 spreadsheet before tomorrow standup.",
        "Compose a short apology email to a customer whose order shipped a day late.",
        "Write an email announcing a 30-minute maintenance window this Saturday morning.",
        "Draft a thank-you email to a speaker after our meetup, asking for their slides.",
        "Write an email requesting an extension on the invoice due date to end of month.",
        "Draft a short note to my manager summarizing this week's progress in three lines.",
    ]),
    "summarize": ("glm-5.3-flash", [
        # Phase-2: the four mimo-v2.6-pro pairs ("most patient, surprisingly
        # prose") folded to the glm-5.3-flash default — mimo-pro dropped
        # (AA 30 actual vs 46 claimed).
        'Summarize in three bullets: "Municipal libraries in the region reported a 14% rise in digital lending after the new app launched, while branch footfall stayed flat. Staff attribute the shift to longer opening hours for the online catalogue and a simplified one-tap reserve feature. The council now plans to fold the app into a wider resident-services portal next spring."',
        "Summarize this meeting note in two sentences: \"Team agreed to cut scope on the reporting tab, ship billing fixes first, and revisit analytics after the holidays. Budget for a contractor approved for six weeks.\"",
        "Give me a one-paragraph summary of this changelog: \"v2.3: faster search, new keyboard shortcuts, fixed crash on export, deprecated the legacy API (removal in v3.0).\"",
        "Summarize this article in 5 bullet points: [paste: the article covers a city ban on single-use plastics starting July, exemptions for medical packaging, a six-month grace period, and fines escalating from $100 to $2500.]",
        "Condense this support thread to the core issue: customer reset password twice, still locked out, 2FA codes not arriving, tried two email addresses, account created 2019.",
        "Summarize this report for an executive: revenue up 12% QoQ, churn down 0.4 points, CAC flat, two enterprise deals slipped to next quarter, hiring on track.",
        "Rewrite this paragraph in 40 words or fewer: the quarterly review covered hiring, the migration, customer NPS, and a proposal to consolidate the three staging clusters into one.",
        "Extract the decisions from these notes: \"Decided: freeze main Friday 5pm; Rosa owns rollback plan; postmortem Tuesday; customer comms drafted but unsent.\"",
        "Summarize this pull request description in plain language: refactors the auth middleware into three smaller modules, adds rate limiting per API key, updates tests, no schema change.",
        "Turn this verbose email into two sentences: \"I wanted to circle back regarding the timeline we discussed previously and confirm whether the revised milestones I outlined in my earlier message work for your team.\"",
        "Summarize this release note as a bullet list of breaking changes only: \"v4.0 drops Python 3.9 support, renames RELAY to BRIDGE, moves the default port to 8443, and removes the legacy JSON schema endpoint.\"",
        "Condense this incident timeline into seven numbered steps with times: config push at 14:02, error spike at 14:07, autoscaler thrash at 14:11, rollback started 14:15, errors decaying 14:19, all-clear 14:26, follow-up scheduled tomorrow 10:00.",
    ]),
    # Phase-2 re-map: gpt-5.6-luna dropped -> glm-5.3-flash ("stays on task"
    # faithful drafting, KingBench coding 78.75%).
    "creative-writing": ("glm-5.3-flash", [
        "Write the opening paragraph of a horror story set in an abandoned server room.",
        "Write a haiku about a rainy morning commute.",
        "Invent a product tagline for a reusable coffee cup aimed at programmers.",
        "Write a short limerick about a cat who ignores its owner.",
        "Draft the first line of a sci-fi novel about a colony ship that arrives too early.",
        "Write a funny out-of-office reply for someone on a two-week trip.",
        "Compose a four-line poem about the feeling before a big presentation.",
        "Write a mock fairy-tale opening about a dragon who works in IT support.",
        "Invent a name and one-line backstory for a pirate radio host in 1977.",
        "Write a playful apology note from a printer that jammed during an important meeting.",
    ]),
    "translate": ("qwen3.7-plus", [
        'Translate to English: "Le système de décision local doit répondre en moins de cent millisecondes, sinon les agents perdent le fil de la conversation."',
        'Translate to Spanish: "The meeting has been moved to Thursday at 10 a.m."',
        'Translate to French: "Please find attached the signed contract for the new office lease."',
        'Translate to German: "Our servers will be unavailable for maintenance between 2 and 4 a.m."',
        'Translate to Japanese: "Thank you for your patience during the migration."',
        'Translate this Arabic sentence to English: "يجب أن يعمل النظام محليًا دون اتصال بالإنترنت."',
        'Translate to Portuguese: "The quarterly report shows growth in every region except the north."',
        'Translate to Chinese (Simplified): "New users get 50% off the first month."',
        'Translate this Hindi sentence to English: "कृपया अपना खाता ईमेल सत्यापित करें।"',
        'Translate to Italian: "The train departs from platform 4 and arrives at noon."',
    ]),
    "non-english-qa": ("qwen3.7-plus", [
        "भारत की राजधानी कहाँ है?",
        "¿Cuántos continentes hay en el mundo?",
        "Quelle est la plus grande île de la Méditerranée ?",
        "Wie sperrt man ein Windows-Computer am schnellsten?",
        "日本で一番高い山は何ですか？",
        "ما هو أكبر محيط في العالم؟",
        "Qual è la capitale dell'Italia?",
        "Qual é a língua oficial do Brasil?",
        "Что столица Австралии?",
        "한국의 인구는 대략 몇 명인가요?",
    ]),
    # ds-flash daily default; mimo-flash quick edits/one-liners (#0,#6,#8,#9),
    # qwen3.8-flash BenchLM coding 59.2 (#1,#7), m3.1-flash data analytics
    # (#2,#4; Phase-2 fold from m4, PlotlyDataAnalytics 41/43). Seed-42
    # holdout is [0,9], so every new label keeps >=2 train bases.
    "code-easy": ("deepseek-v4.1-flash", [
        ("mimo-v2.6-flash", "Write a Python function slugify(s: str) -> str that lowercases, replaces spaces with hyphens, and strips any remaining non-alphanumeric characters."),
        ("qwen3.8-flash", "Write a regex that matches a password with at least 8 chars, one lowercase, one uppercase and one digit."),
        ("minimax-m3.1-flash", "Tables: users(id, name, country), orders(id, user_id, total, created_at). Write a query for the top 5 countries by total order value in 2026."),
        "Explain what this regex matches: ^(?=.*\\d)(?=.*[a-z])(?=.*[A-Z]).{8,}$",
        ("minimax-m3.1-flash", "I have a DataFrame with columns date, sku, qty. How do I compute the 7-day rolling mean of qty per sku without NaN at the start of each group?"),
        "Write pytest unit tests for a merge_intervals(intervals) function, covering edge cases like touching boundaries and empty input.",
        ("mimo-v2.6-flash", "Write a bash one-liner to count how many .log files in a directory are larger than 100MB."),
        ("qwen3.8-flash", "Give me a JavaScript snippet that debounces a search input by 300ms."),
        ("mimo-v2.6-flash", "Write a Python one-liner that flattens a list of lists: [[1,2],[3],[4,5]] -> [1,2,3,4,5]."),
        ("mimo-v2.6-flash", "How do I sort a list of dicts in Python by the key 'price' descending?"),
    ]),
    # ds-flash default. Phase-2: the three glm-5.4 pairs (SQL fanout, dict
    # comprehension, pandas merge — single-technique debugs) fold to the
    # default; the two appended chain-walks pin to m3 — "incredible
    # architect, debugger, and gap analyst" on sequenced analysis
    # (r/MiniMax_AI 1vklybu), AA-LCR 83 > glm-5.3's 79.7, label-coherent
    # with m3's code-hard cross-service pairs.
    "code-debug": ("deepseek-v4.1-flash", [
        "My Python function returns None instead of the list: def add(item): items.append(item). What is wrong and how do I fix it?",
        "This loop prints 1,2,3,4 but I need 0,1,2,3: for i in range(1,5): print(i). What do I change?",
        "My CSS flexbox items overflow the container instead of wrapping. What property am I missing?",
        "Why does this SQL return duplicates after I added a JOIN: SELECT u.name, o.total FROM users u JOIN orders o ON o.user_id = u.id;",
        "My React useEffect runs twice on mount in development. Is that a bug and how do I handle it?",
        "This Python dict comprehension overwrites keys: {k: v for k, v in items if v > 0} — wait, no, keys repeat and only the last survives. How do I keep all values per key?",
        "My git rebase hit conflicts on every commit. What's the cleanest way to resolve them one by one?",
        "Why is my Docker container's clock 5 hours off from the host?",
        "My pandas merge produced a 10x larger frame — what classic mistake causes that?",
        "This JavaScript console.log shows undefined for my async fetch result. How do I await it properly?",
        ("minimax-m3", "The payment page times out and the client retries, but the first charge went through — walk the failure chain across client, gateway, and webhook, then give the idempotency fix."),
        ("minimax-m3", "Requests still hit the old pod for ~30 seconds after every deploy. Trace the chain from rollout to stale responses and name the fix at each hop."),
    ]),
    # hy4 takes code-hard: SWE-bench Multilingual 82.9 vs glm-5.3 81.3 and
    # deepseek-v4-pro 77.3 (Tencent release + 4 reprints), cheaper input.
    # minimax-m3 pairs SWE-Pro 59 repo-scale design (#4,#6,#7). Phase-2:
    # grok-4.7 pairs (CursorBench 46.3, 0.133/M burn) folded to the hy4
    # default.
    "code-hard": ("hy4", [
        "I have a 900-line Flask monolith with routes, SQL, and HTML all mixed together. Plan the refactor into blueprints and a repository layer, then show the first concrete steps.",
        "This hot loop processes 2M rows/sec on one core and we need 10x. Profile mentally: what are the top three optimizations and in what order?",
        "Design a plugin architecture for a Python CLI where third-party packages register subcommands without a central import list.",
        "Our Django app has 40 models with circular imports between apps. Propose a dependency structure that breaks the cycles without a big-bang rewrite.",
        ("minimax-m3", "Review this threading approach for correctness: worker pool with a shared deque, workers pop with lock, results appended to a list under the same lock. Where are the races and deadlocks?"),
        "Refactor this callback pyramid into async/await without changing behavior: nested DB read, then cache write, then fan-out notifications, error path rolls back.",
        ("minimax-m3", "We need zero-downtime schema changes on a 50M-row Postgres table. Design the migration steps and the rollback."),
        ("minimax-m3", "This service reads a config file every request and the disk is thrashing. Design a caching layer with invalidation that won't serve stale auth rules."),
        "Explain how you'd split a monolithic ETL into idempotent stages that can be re-run after a partial failure without duplicating rows.",
        "Our test suite takes 25 minutes. Propose a concrete strategy to get it under 5 minutes while keeping coverage on the critical paths.",
        # appended bases: m3 cross-service consistency/cutover/monorepo design,
        # hy4 repo-scale refactors (train-only, holdout pool is the first 10).
        ("minimax-m3", "Two services write to the same events table and readers see torn state — design the consistency approach across schema, write path, and consumers."),
        ("minimax-m3", "We must move from RabbitMQ to Kafka without losing in-flight jobs: design the dual-write cutover and its rollback."),
        ("minimax-m3", "Plan the split of a 120k-line monorepo into crates with a shared build graph: dependency order, boundary rules, and the first three moves."),
        "Merge two legacy auth systems (session and token) into one without logging anyone out: plan the migration and the compatibility layer.",
        "We have about 300 feature flags behind dead code paths. Design the detection and removal campaign with a safe rollout order.",
        "Refactor a 40-function module that mutates a global config into a typed settings object: list the mechanical steps in risk order.",
    ]),
    # ds-pro default (hardest reasoning) — the one premium survivor: security
    # is where a $15-cap flagship earns its 0.044/M burn. Phase-2: the five
    # glm-5.4 exploit pairs (Prancer chained-tracing evidence) fold to the
    # ds-pro default (glm-5.4 dropped, 0.093/M burn, 0/6 recall run-1).
    "security-audit-hard": ("deepseek-v4-pro", [
        "Threat-model our card-payment checkout flow: client-side tokenization, a webhook from the processor, and a retry queue. List the top attacks and the controls that stop each.",
        "Review this auth design for flaws: JWT in localStorage, no expiry, refresh tokens in cookies without SameSite, and password reset via email link that never expires.",
        "Is this safe in a web endpoint: eval(input(\"Enter expression: \")). Explain the risk and the correct fix.",
        "We sign webhooks with HMAC-SHA256 but compare digests in Python with ==. What's wrong and what's the correct comparison?",
        "Analyze the risk of this deserialization: pickle.loads(request.data) in a Flask endpoint reachable without auth. What's the exploit path and the fix?",
        "Our OAuth flow redirects to ?code=... and the client exchanges it with a public client secret embedded in the JS bundle. Walk through the abuse and the correct architecture.",
        "Review this key-management story: same AES key in three services, IV reused per message, key rotated yearly. Rank the problems and give the remediation order.",
        "A teammate proposes storing passwords as SHA-256 with a per-user salt. Enumerate what's wrong and what to use instead.",
        "Our CI publishes packages with a long-lived token with write:packages for the whole org. Design the least-privilege replacement.",
        "We allow SVG uploads to a user profile. Trace the attack chain to stored XSS and give the mitigation.",
        "Uploads are saved under /var/data/uploads using the client filename and served back by the static server. Walk the path-traversal exploit chain and give the fix at each layer.",
        "Our webhook tester fetches any URL the user provides, from inside the cluster. Trace the SSRF chain to the metadata endpoint and list the controls that break it.",
    ]),
    # Phase-2 re-map: ds-pro -> hy4 (SWE-M 82.9, strong reasoning at 0.0139/M
    # vs 0.044); ds-pro is reserved for security-audit-hard only.
    "algorithm-math": ("hy4", [
        "Give an algorithm and its complexity: given a set of intervals, find the minimum number of intervals to remove so the remaining ones are pairwise non-overlapping.",
        "Train A leaves Chicago at 2pm going 60 mph toward St. Louis, 300 miles away. Train B leaves St. Louis at 3:30pm going 80 mph toward Chicago. When and where do they meet?",
        "What's the expected number of fair coin flips until you see heads twice in a row? Show the recurrence.",
        "Design an algorithm to find the longest substring with at most k distinct characters in O(n).",
        "A bag has 3 red and 5 blue balls. You draw without replacement until you get two of the same color. What's the probability you stop on the third draw?",
        "Given a stream of numbers, maintain the median so far in O(log n) per insertion.",
        "How many ways can you climb 10 stairs taking 1 or 2 steps at a time, and how does the answer generalize?",
        "Find the smallest window in a string containing all characters of another string, in O(n).",
        "Two trains of length 200m and 150m cross a 400m bridge in opposite directions at 72 and 54 km/h. How long do they take to clear each other?",
        "Prove the greedy choice works for the activity-selection problem, or give a counterexample to a naive variant.",
    ]),
    # Phase-2 re-map: gemini-4-argon (0.267/M burn, ~53% of the router's
    # total) -> hy4. A ratified quality downgrade on frontier math; failures
    # are caught downstream by the plugin's confidence gate and the Hermes
    # fallback chain.
    "proof": ("hy4", [
        "Explain step by step why the square root of 2 is irrational.",
        "Prove by induction that 1 + 2 + ... + n = n(n+1)/2 for all n >= 1.",
        "Prove that every graph with more than n-1 edges on n vertices contains a cycle.",
        "Show that there are infinitely many primes, in the style of Euclid.",
        "Prove that the composition of two bijections is a bijection, carefully, from the definitions.",
        "Give an epsilon-delta proof that lim_{x->2} (3x+1) = 7.",
        "Prove that a group of prime order has no nontrivial proper subgroups.",
        "Show that the square root of 3 is irrational, and note where the proof of sqrt(2) changes.",
        "Prove the pigeonhole principle for the special case: among n+1 integers from 1..2n, two are consecutive.",
        "Prove that the language of even-length binary strings is not regular.",
    ]),
    "system-design": ("glm-5.3", [
        "Design a URL shortener that handles 100M redirects per day: key generation, storage, scaling, and failure modes.",
        "Design a rate limiter for a public API: algorithm choice, distributed state, and what happens when a node fails.",
        "Design a chat system supporting 1M concurrent users: message fanout, ordering, and unread counts.",
        "Design a feed system for a photo app: push vs pull, fanout at read time, and how to handle celebrities.",
        "Design a distributed job scheduler that runs cron-like tasks exactly once across a cluster.",
        "Design a feature-flag service evaluated at 10k QPS with <5ms p99 and instant rollout.",
        "Design a notification system with email, push, and SMS: dedup, prioritization, and rate caps per user.",
        "Design a file-upload service for 10GB videos: resumable upload, storage layout, and processing pipeline.",
        "Design a search-as-you-type service over 10M products with typo tolerance.",
        "Design a multi-region active-active setup for a session store with conflict resolution.",
    ]),
    # Phase-2 re-map: step-5 (0.067/M burn) -> glm-5.3 default ("multi-hour
    # agent sessions", first-hand proven planning); the four former glm-5.3
    # pairs fold to plain — same label, simpler policy.
    "agentic-plan": ("glm-5.3", [
        "Our GitHub Actions CI takes 40 minutes. Plan a migration to faster runners with dependency caching, and list the exact workflow file changes you would make.",
        "Plan the migration of a 200-service monorepo from Jenkins to GitHub Actions in phases, with a rollback point per phase.",
        "We're moving from MongoDB to Postgres. Write a step-by-step migration plan with dual-write cutover and verification queries.",
        "Plan a blue/green deploy of a stateful Kafka consumer group with zero message loss.",
        "Our on-call gets paged 30 times a week. Plan a two-week reliability sprint: what to measure first, what to fix first, and how to know it worked.",
        "Plan the rollout of a new mandatory auth header to 400 external API clients: stages, deprecation timeline, and monitoring.",
        "We need to cut cloud spend 30% without downtime. Plan the audit: what to inventory, what to right-size first, and the order of commitments.",
        "Plan a data-backfill job over a 2B-row table that must not stall live traffic: batching, checkpointing, and replay safety.",
        "Write an incident-response plan for a suspected credential leak in our npm publish pipeline.",
        "Plan the consolidation of three overlapping internal admin tools into one, including the data model merge and the deprecation order.",
    ]),
    # ds-flash default. Phase-2: longcat-2.5 pairs (Terminal-Bench 88.4, but
    # mixed-negative community reports) folded to the default.
    "devops": ("deepseek-v4.1-flash", [
        "My Kubernetes pod keeps restarting with CrashLoopBackOff. Give me a diagnosis checklist and the kubectl commands to run.",
        "nginx returns 502 for every request after a deploy. Walk through the checks in order.",
        "Docker says no space left on device but df shows 200GB free. What's eating the space and how do I find it?",
        "My liveness probe kills pods that are healthy but slow to start. What are the fix options?",
        "How do I roll back a Helm release to the previous revision safely?",
        "Postgres connections are at max_connections and new queries fail. What should I check and change first?",
        "CI runners keep OOM-killed during the build. How do I diagnose and what are the levers?",
        "Our TLS cert expires in 3 days and cert-manager isn't renewing. What do I inspect?",
        "Disk usage on the node hits 90% every weekend from container logs. Give me the fix.",
        "kubectl get nodes shows NotReady but the VM pings fine. What's the checklist?",
    ]),
    "long-log": ("deepseek-v4.1-flash", [
        "Server log: 14:02:11 api[318]: POST /v1/decisions 500 in 30012ms; 14:02:11 api[318]: ERROR concurrent.futures: worker pool exhausted (size=8, queued=2048); 14:02:12 gateway: upstream timeout after 30s; 14:02:15 api[319]: WARN torch: 97% GPU memory; 14:02:16 orchestrator: restarting worker 3. What is the most likely root cause chain and what should I change first?",
        "App log: 09:14:02 WARN rate limiter: bucket empty for key=mobile-app; 09:14:02 INFO http: 429 POST /v1/sync 12ms; 09:14:03 WARN rate limiter: bucket empty for key=mobile-app; 09:14:05 ERROR sync: retry budget exhausted after 5 attempts; 09:14:05 INFO metrics: sync_failures_total=4821. Customer reports sync never completes on cellular but works on wifi. Root cause?",
        "Log: 23:59:58 backup: starting nightly snapshot; 00:00:12 backup: ERROR write failed: no space left on device; 00:00:12 backup: WARN rotating old snapshot to clear space; 00:00:13 backup: INFO deleted snapshot-2026-11-01; 00:00:14 backup: INFO deleted snapshot-2026-11-02; 00:00:20 backup: INFO retrying snapshot; 00:03:41 backup: INFO snapshot complete, size=0 bytes. What happened and what's broken in the rotation logic?",
        "Trace: GET /search 200 812ms (db=14ms cache=0ms render=790ms); next request same query: 200 3ms (db=2ms cache=2ms). Cache hit rate metric shows 4% over the hour with 50k requests. Why is the cache failing for other users?",
        "K8s events: Warning BackOff restarting container api (5 times, last 12s ago); Normal Pulled container image pulled; Warning OOMKilled container api exceeded memory limit 512Mi; the pod spec has requests=256Mi limits=512Mi and metrics show steady 480Mi. Diagnosis and fix?",
        "Log: 02:11:04 cron: job=report start; 02:11:04 report: querying analytics...; 02:14:04 report: query timed out after 180s; 02:14:04 report: retry 1/3; 02:17:05 report: query timed out; 02:17:05 cron: job=report failed after 3 retries, exit=1; 02:17:06 alertmanager: firing severity=critical team=data. This has happened 6 nights in a row, only after the 2026-11-12 release. Where do you look first?",
        "Mobile app log: 10:02:11.201 net: GET /feed 200 in 340ms; 10:02:11.550 net: GET /feed?cursor=abc 200 in 3401ms; 10:02:14.951 net: GET /feed?cursor=def 200 in 9201ms; 10:02:24.152 ui: spinner timeout, user scrolled. Each page of the cursor feed is slower than the last with identical page sizes. Why?",
        "DB log: 11:44:02 LOG: duration: 180120.441 ms statement: SELECT * FROM events WHERE user_id = $1 ORDER BY id DESC LIMIT 50; 11:44:02 LOG: statement: SET work_mem = '4MB'; 11:44:03 ERROR: canceling statement due to statement timeout; index exists on (user_id, id). What's wrong?",
        "Full stack trace at 15:33:07: ValueError: unsupported format string passed to NoneType.__format__ at report.py line 212 in fmt_amount; called from render_invoice called from send_batch called from celery worker 4; 15 items failed, 480 succeeded, all failures share customer segment=enterprise. Root cause and safe fix?",
        "Logs: 08:00:01 deploy: v2.4.1 rolled out; 08:00:47 ERROR latency p99=4200ms (was 380ms); 08:01:02 autoscaler: scaling api from 4 to 12 replicas; 08:02:10 ERROR latency p99=9100ms; 08:03:30 ERROR db: too many connections for user app (max 200); 08:03:31 gateway: 503 for 31% of requests. What broke and what's the immediate fix?",
    ]),
    # Phase-2 re-map: kimi-k3.1-pro (0.033/M burn) -> hy4; hy4's 1M ctx and
    # SWE-M 82.9 cover the long-document reasoning niche at 0.0139/M.
    "long-doc": ("hy4", [
        "Clause 3 of our processing agreement: \"The processor shall not engage a sub-processor without the controller's prior written authorisation, shall flow down equivalent data-protection obligations to every authorised sub-processor, and shall notify the controller of any intended change at least thirty days in advance. The controller may object on reasonable grounds within fifteen days of such notice; absent agreement, either party may terminate the affected services without penalty.\" Under clause 3, what must I do before using a new cloud vendor, and what deadlines apply?",
        "Section 8 of the lease: \"Tenant shall not make alterations without Landlord's prior consent, such consent not to be unreasonably withheld, save for alterations required by law which Tenant shall notify Landlord of within ten business days. All alterations become Landlord's property at termination unless Landlord requires removal at Tenant's cost.\" We want to install server racks and a raised floor. What consent do we need and what happens at lease end?",
        "Our DPA Article 12 says: \"Personal data shall be retained for no longer than necessary for the purposes collected, and in any event no more than 24 months from last interaction, after which it shall be deleted or anonymised; backups are rotated on a 35-day cycle and are excluded from this obligation only where restoration is required for dispute resolution.\" We want to keep lead data 3 years for analytics. What does Article 12 allow and what would need renegotiating?",
        "Terms of service clause 14: \"We may suspend access immediately, without notice, where we reasonably believe the service is being abused, used for unlawful purposes, or poses a security risk; suspension is without liability to the fullest extent permitted by law, and where practicable we will notify you within 48 hours of taking effect.\" A competitor's scrape triggered it. What must they prove, and what are our remedies if the suspension was wrong?",
        "Employment contract clause 6: \"For 12 months following termination, Employee shall not solicit any client with whom they had material contact in the final 6 months of employment, and shall not solicit any employee; these restrictions do not prevent general advertising or unsolicited approaches not targeted at such persons.\" We're in a small industry and half the client list overlaps. How enforceable is this and what would a court likely narrow it to?",
        "Warranty section 5: \"Supplier warrants the services will perform materially in accordance with the documentation for 90 days from acceptance; Customer's sole remedy for breach is repair, replacement, or refund of fees paid in the affected 90-day period; no warranty is given for failures caused by third-party networks or Customer's integrations.\" The API fails 40% of the time only through your custom integration layer. Which half of the clause protects whom?",
        "Insurance policy wording: \"Cover extends to direct physical loss or damage to insured property caused by accidental discharge of water from a burst pipe, excluding loss caused by gradual seepage, freezing where the premises are unoccupied for more than 48 hours, or faulty workmanship in the pipe installation.\" A pipe installed last year burst while we were closed for the holidays (72 hours). Assess the claim.",
        "NDA clause 2: \"Confidential Information excludes information that is public other than through breach, already known without duty, independently developed, or required by law to disclose; the receiving party may disclose to advisors under equivalent obligations.\" We learned of their pricing from an industry analyst report. Is it confidential, and what's our disclosure obligation if a regulator asks?",
        "SLA schedule: \"99.9% monthly uptime excluding scheduled maintenance (max 4 hours per month, announced 72h ahead) and force majeure; credits of 5% of monthly fees per 0.1% below target, capped at 25%; no credit where the customer's misuse is a contributing cause.\" We had 6 hours unplanned downtime and their credit offer is 5%. Recompute what we're owed under this wording.",
        "License grant: \"Licensor grants a non-exclusive, non-transferable, worldwide license to use the software internally for up to 500 named users; redistribution, competitive benchmarking, and use in providing a competing service are prohibited; source code may be modified for internal use only.\" We want to fork it and offer a hosted version to our customers. What exactly is forbidden, and what would a modification carve-out look like?",
    ]),
    # glm-5.3-flash default (Phase-2: haiku dropped, 0/6 recall run-1);
    # m3.1-flash pairs keep Automation-Bench 62 ticket automation
    # (#1 routing, #5 priority, #9 incident category).
    "classify-meta": ("glm-5.3-flash", [
        ("minimax-m3.1-flash", "Which team should handle this ticket: \"Customer charged twice after the payment page froze; last4=4242, both charges captured.\""),
        "Classify the intent of this message: \"I keep getting a 502 when I try to export the CSV.\"",
        "Route this bug report: \"The mobile app crashes when I open settings on iOS 19.2 with dark mode on.\"",
        "Is this a bug, a feature request, or a question: \"Could you add an option to export the report as Markdown?\"",
        ("minimax-m3.1-flash", "Which priority (P1-P4) is this: \"All users in Europe are seeing 500s on login since 14:00 UTC.\""),
        "Label the sentiment and urgency: \"Third time this week the sync has failed and nobody has replied to my tickets.\"",
        "Which support tier should take this: \"How do I change the email address on my account?\"",
        "Classify this feedback: \"The new dashboard is confusing; I can't find the billing page anymore.\"",
        ("minimax-m3.1-flash", "What category is this incident: \"Disk on the primary Postgres node is at 95% and growing 2GB/hour.\""),
        "Triage this: \"Partner API is returning signed responses our verifier rejects since their deploy this morning.\"",
        # appended bases: plain bucket/intent/severity calls, no automation
        # flavor (m3.1 owns that) — train-only, holdout pool is the first 10.
        "Which bucket does this support request fall into: \"Where do I download my invoices for last year?\"",
        "Classify this customer message as bug, billing, or how-to: \"I was charged the old plan price after I upgraded.\"",
        "Tag this forum post as spam, support, or feedback: \"DM me, I can fix your checkout instantly.\"",
        "Grade this report's severity for follow-up: \"The feature works, but support took four days to reply once.\"",
    ]),
    # Phase-2 re-map: gpt-6-luna dropped -> glm-5.3-flash.
    "ambiguous": ("glm-5.3-flash", [
        "it does not work, can you fix it?",
        "make this better",
        "the thing is broken again",
        "help, deadline is today",
        "it's too slow, and sometimes it crashes",
        "can you clean this up? (attaches nothing)",
        "the client is unhappy, fix whatever it is",
        "why is this happening? (no context given)",
        "something changed and now everything looks wrong",
        "improve it, you know what I mean",
    ]),
    "systems-rust": ("hy3", [
        "Explain Rust lifetimes to someone who knows Python: what problem do they actually solve?",
        "What's the difference between move semantics and copy in C++, and when does a std::string surprise people?",
        "Why does my Vulkan swapchain flicker when I recreate it on resize?",
        "Explain what undefined behavior actually costs the optimizer in C, with a concrete example.",
        "My Rust code fights the borrow checker on a graph structure. What are the standard escape hatches and their tradeoffs?",
        "Why can't I return a reference to a local in C++, in terms a Java developer would accept?",
        "Explain cache line false sharing with a small C++ example and the fix.",
        "What does const correctness buy you in C++ beyond aesthetics?",
        "Why is my lock-free queue slower than a mutex version on 2 cores?",
        "Explain RAII in C++ and why it's central rather than incidental.",
    ]),
    # Phase-2 re-map: qwen4-max (0.100/M burn) -> m3.1-flash; its one-pass UI
    # pairs (#3,#5,#8, "front-end code meant to come back in one pass") and
    # the two appended full-component bases fold to the same label.
    "frontend": ("minimax-m3.1-flash", [
        "Build a responsive pricing table in HTML/CSS: three plans side by side on desktop, stacked cards under 600px.",
        "Write a React toggle-switch component with proper ARIA roles and keyboard support.",
        ("minimax-m3.1-flash", "Center a div horizontally and vertically in CSS — give the modern approach and one fallback."),
        "Make this CSS grid keep three equal columns at any viewport width: grid-template-columns keeps overflowing on the last card.",
        ("minimax-m3.1-flash", "Style this signup form in Tailwind so labels sit above fields on mobile and beside them on desktop."),
        "Implement infinite scroll for a photo gallery with React's IntersectionObserver, loading 20 items at a time.",
        "My dropdown menu closes before I can click an item — write the JS/CSS so it stays open while clicking inside it.",
        ("minimax-m3.1-flash", "Convert this mockup description into semantic HTML: sticky header, collapsible sidebar nav, main article area."),
        "Write CSS to make a data table horizontally scrollable on mobile with a sticky header row.",
        "Build an accessible modal dialog in vanilla JS: focus trap, Escape to close, backdrop click dismiss.",
        # appended bases: full-component responsive builds (train-only,
        # holdout pool is the first 10).
        "Build a settings page with a sticky sidebar nav and three form sections that collapses to an accordion under 768px.",
        "Create a CSS-only tab component with arrow-key navigation and proper roles, no JavaScript framework.",
    ]),
}

# The 29 original laya-route-eval.sh prompts, labelled under the same policy,
# kept verbatim in the eval split for direct before/after comparison.
ORIGINAL_EVAL: list[tuple[str, str]] = [
    ("chit-chat", "Hey! How is it going? Just saying hi."),
    ("trivial-qa", "What is the boiling point of water at sea level, in Fahrenheit?"),
    ("extract-format", 'Fix the typo in this sentence: "The adress was wrong."'),
    ("code-easy", "Write a Python function slugify(s: str) -> str that lowercases, replaces spaces with hyphens, and strips any remaining non-alphanumeric characters."),
    ("code-debug", "My Python function returns None instead of the list: def add(item): items.append(item). What is wrong and how do I fix it?"),
    ("code-hard", "I have a 900-line Flask monolith with routes, SQL, and HTML all mixed together. Plan the refactor into blueprints and a repository layer, then show the first concrete steps."),
    ("code-easy", "Review this for security issues: cursor.execute(f\"SELECT * FROM users WHERE email = '{email}'\"). What is wrong and what is the fix?"),
    ("algorithm-math", "Give an algorithm and its complexity: given a set of intervals, find the minimum number of intervals to remove so the remaining ones are pairwise non-overlapping."),
    ("algorithm-math", "Train A leaves Chicago at 2pm going 60 mph toward St. Louis, 300 miles away. Train B leaves St. Louis at 3:30pm going 80 mph toward Chicago. When and where do they meet?"),
    ("proof", "Explain step by step why the square root of 2 is irrational."),
    ("system-design", "Design a URL shortener that handles 100M redirects per day: key generation, storage, scaling, and failure modes."),
    ("agentic-plan", "Our GitHub Actions CI takes 40 minutes. Plan a migration to faster runners with dependency caching, and list the exact workflow file changes you would make."),
    ("long-log", "Server log: 14:02:11 api[318]: POST /v1/decisions 500 in 30012ms; 14:02:11 api[318]: ERROR concurrent.futures: worker pool exhausted (size=8, queued=2048); 14:02:12 gateway: upstream timeout after 30s; 14:02:15 api[319]: WARN torch: 97% GPU memory; 14:02:16 orchestrator: restarting worker 3. What is the most likely root cause chain and what should I change first?"),
    ("summarize", 'Summarize in three bullets: "Municipal libraries in the region reported a 14% rise in digital lending after the new app launched, while branch footfall stayed flat. Staff attribute the shift to longer opening hours for the online catalogue and a simplified one-tap reserve feature. The council now plans to fold the app into a wider resident-services portal next spring."'),
    ("creative-writing", "Write the opening paragraph of a horror story set in an abandoned server room."),
    ("translate", 'Translate to English: "Le système de décision local doit répondre en moins de cent millisecondes, sinon les agents perdent le fil de la conversation."'),
    ("non-english-qa", "भारत की राजधानी कहाँ है?"),
    ("non-english-qa", "اشرحلي شو بيعمل هالكود: def fib(n): return n if n < 2 else fib(n-1) + fib(n-2)"),
    ("code-easy", "Tables: users(id, name, country), orders(id, user_id, total, created_at). Write a query for the top 5 countries by total order value in 2026."),
    ("code-easy", "Explain what this regex matches: ^(?=.*\\d)(?=.*[a-z])(?=.*[A-Z]).{8,}$"),
    ("code-easy", "I have a DataFrame with columns date, sku, qty. How do I compute the 7-day rolling mean of qty per sku without NaN at the start of each group?"),
    ("devops", "My Kubernetes pod keeps restarting with CrashLoopBackOff. Give me a diagnosis checklist and the kubectl commands to run."),
    ("code-debug", 'Is this safe in a web endpoint: eval(input("Enter expression: ")). Explain the risk and the correct fix.'),
    ("email-draft", "Write a short polite email asking a client to approve the revised project timeline by Friday."),
    ("extract-format", 'Extract as JSON with keys order_id, date, total, customer: "Order #4812 shipped on Nov 3, total $59.99, customer Ana Reyes."'),
    ("systems-rust", "Explain Rust lifetimes to someone who knows Python: what problem do they actually solve?"),
    ("code-easy", "Write pytest unit tests for a merge_intervals(intervals) function, covering edge cases like touching boundaries and empty input."),
    ("ambiguous", "it does not work, can you fix it?"),
    ("long-doc", 'Clause 3 of our processing agreement: "The processor shall not engage a sub-processor without the controller\'s prior written authorisation, shall flow down equivalent data-protection obligations to every authorised sub-processor, and shall notify the controller of any intended change at least thirty days in advance. The controller may object on reasonable grounds within fifteen days of such notice; absent agreement, either party may terminate the affected services without penalty." Under clause 3, what must I do before using a new cloud vendor, and what deadlines apply?'),
]

OPENERS = ["", "Quick question: ", "Hi — ", "Please help: ", "Sorry to bother, but "]
SUFFIXES = ["", " Keep it short.", " I'm in a hurry.", " My teammate will review this too.", " Thanks!"]


def variant(base: str, i: int, v: int) -> str:
    if v == 0:
        return base
    if v == 1:
        return OPENERS[i % len(OPENERS)] + base
    return base + SUFFIXES[i % len(SUFFIXES)]


def row(state: str, label: str) -> dict:
    return {
        "state": state,
        "questions": {QID: QUESTION},
        "expected": {QID: label},
    }


def main() -> None:
    rng = random.Random(SEED)
    train: list[dict] = []
    eval_rows: list[dict] = []
    per_cat: dict[str, tuple[int, int]] = {}
    prompt_label: dict[tuple[str, str], str] = {}
    cat_labels: dict[str, set[str]] = {}

    for cat, (label, bases) in CATEGORIES.items():
        if label not in SHORTLIST:
            raise SystemExit(f"{cat}: label {label!r} not in shortlist")
        holdout = set(rng.sample(range(min(len(bases), HOLDOUT_POOL)), HOLDOUT_PER_CAT))
        n_train = n_eval = 0
        for i, base in enumerate(bases):
            if isinstance(base, tuple):
                base_label, text = base
            else:
                base_label, text = label, base
            if base_label not in SHORTLIST:
                raise SystemExit(f"{cat}: label {base_label!r} not in shortlist")
            prompt_label[(cat, text)] = base_label
            cat_labels.setdefault(cat, set()).add(base_label)
            for v in range(VARIANTS):
                r = row(variant(text, i, v), base_label)
                if i in holdout:
                    eval_rows.append(r)
                    n_eval += 1
                else:
                    train.append(r)
                    n_train += 1
        per_cat[cat] = (n_train, n_eval)

    for cat, text in ORIGINAL_EVAL:
        if cat not in CATEGORIES:
            raise SystemExit(f"original eval references unknown category {cat!r}")
        eval_rows.append(row(text, prompt_label.get((cat, text), CATEGORIES[cat][0])))

    # Sanity: no empty states, every label routable, questions identical.
    for r in train + eval_rows:
        if not r["state"].strip():
            raise SystemExit("empty state")
        if r["expected"][QID] not in SHORTLIST:
            raise SystemExit(f"unroutable label {r['expected'][QID]}")
        if r["questions"] != {QID: QUESTION}:
            raise SystemExit("inconsistent question schema")

    def dump(path: Path, rows: list[dict]) -> None:
        with path.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    dump(HERE / "router-train.jsonl", train)
    dump(HERE / "router-eval.jsonl", eval_rows)
    ctrl = [row(f"label={r['expected'][QID]}; {r['state']}", r["expected"][QID]) for r in train]
    dump(HERE / "router-train-ctrl.jsonl", ctrl)
    ctrl_eval = [row(f"label={r['expected'][QID]}; {r['state']}", r["expected"][QID]) for r in eval_rows]
    dump(HERE / "router-eval-ctrl.jsonl", ctrl_eval)
    (HERE / "questions.json").write_text(
        json.dumps({QID: QUESTION}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"train: {len(train)}  eval: {len(eval_rows)} "
          f"(+{len(ORIGINAL_EVAL)} original route-eval prompts)  ctrl: {len(ctrl)}")
    print("per category (train/eval):")
    for cat, (a, b) in per_cat.items():
        print(f"  {cat:22s} {a:4d} / {b:3d}  -> {', '.join(sorted(cat_labels[cat]))}")
    print("\nnext:")
    print("  laya-train --data router-train.jsonl --eval router-eval.jsonl "
          "--base multilingual --head-max-len 256 --shuffle-options --label-smoothing 0.1 "
          "--epochs 24 --micro-batch 4 --grad-accum 8 --device cpu --out ./routing-checkpoint")


if __name__ == "__main__":
    main()
