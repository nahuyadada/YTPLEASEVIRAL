# Video #1 — "AI Agents Cost More Than They Save (Here's the Math)"

Status: **OUTLINE approved 2026-12-01** with changes → full script in `SCRIPT.md` (draft v1).
Target: ~6 min (≈ 900 spoken words at Daniel's ~150 wpm), 9 beats.
Built on the locked template (`videos/01-agents-cost-test/`).

Rule used throughout: every number is either **[S#] sourced** (shown on screen
with its source line) or **[CALC] our own math**, with the assumptions on screen
and labelled "Our calculation". Benchmarks name the model generation they tested,
so nothing older is passed off as today's state of the art.

---

## Beat map

| # | Time | Beat | Core visual (template component) | Key numbers |
|---|------|------|----------------------------------|-------------|
| 1 | 0:00–0:30 | **Cold open: the receipt** | Big number on a receipt-style line: "$4.20 to try. $13.86 to succeed." | S5, CALC-3 |
| 2 | 0:30–1:10 | **Chat vs. agent: one question, many calls** | Architecture graph from the template (You → Agent → tools → Check), packet + cost meter | S1 |
| 3 | 1:10–2:05 | **Context bloat: the agent re-reads everything, every step** | Staircase chart: context size per step, 10k → 108k tokens; stacked area = what you pay for | S2, S3, CALC-1 |
| 4 | 2:05–2:40 | **Caching: the one switch that changes the bill** | Two bars, $6.20 vs. $0.85, dashed line at the cached price | S3, CALC-1 |
| 5 | 2:40–3:40 | **Reliability: why the check fails** | Step-chain diagram (compounding) + 4 benchmark bars, each labelled with year/model | S4, S5, S6, S7, CALC-2 |
| 6 | 3:40–4:15 | **Cost per success, not cost per try** | Template bill scene: pass + retry + retry; $4.20 ÷ 30.3% = $13.86 | S5, CALC-3 |
| 7 | 4:15–4:50 | **The human cost nobody budgets: checking the work** | Two arrows: "expected −24% time" vs. "measured +19%" | S8 |
| 8 | 4:50–5:30 | **What companies are finding out** | Two big stat cards in sequence (not a grid): 40%+ projects cancelled by 2027; ~5% of pilots with measurable P&L | S9, S10 |
| 9 | 5:30–6:10 | **When agents DO pay off + close** | Checklist built as a flow: high-value task → narrow workflow → caching → automatic verifier. End line: "Agents bill per attempt, not per answer." | S1, S7 |

---

## Beat-by-beat

### 1 · Cold open — the receipt (0:00–0:30)
> "In 2025, Carnegie Mellon researchers set AI agents loose in a fake software
> company. The best one cost four dollars and twenty cents per task. It also
> finished fewer than one in three. So the real price of one finished task wasn't
> $4.20. It was closer to fourteen dollars. Here's where that money goes."

- On screen: "$4.20 per attempt" → "30.3% finished" → "$13.86 per finished task".
- Source line: TheAgentCompany, CMU et al., Gemini 2.5 Pro via OpenHands.

### 2 · Chat vs. agent (0:30–1:10)
- A chat is one model call. An agent plans, calls tools, reads results, checks
  itself, and loops; every one of those steps is a model call.
- **S1:** Anthropic's own data: agents use **~4× the tokens of a chat**;
  multi-agent systems **~15×**.
- Visual: reuse the template graph; meter counts model calls.

### 3 · Context bloat (1:10–2:05)
- The mechanism viewers don't know: an agent re-sends its **entire history** on
  every step. Step 50 re-reads steps 1–49.
- **S2:** Manus: a typical task takes **~50 tool calls**; input-to-output tokens
  run **~100 : 1**. The agent mostly pays to *re-read*, not to *write*.
- **CALC-1:** 50 steps, 10k-token start, +2k per step → **2.95 M input tokens**
  for one task (the last step alone reads 108k).
- Visual: staircase of context bars that grows step by step; the reread part in
  grey, the new part in ink.

### 4 · Caching (2:05–2:40)
- **S3 (official price lists, Dec 2026):** Claude Sonnet 5.5 is $2 per million
  input tokens, $10 output, but only **$0.10** for cached input (0.05×). OpenAI
  GPT-5.5 is $5 input, $30 output, $0.50 cached.
- **CALC-1 result:** the same 50-step task costs about **$6.20 uncached vs.
  $0.85 cached**. A one-off chat reply is under a cent (~$0.009).
- Point: whether a team engineered caching can decide whether an agent is
  affordable. Manus calls cache hit rate the single most important metric (S2).

### 5 · Reliability (2:40–3:40)
- **CALC-2 (compounding):** if each step is right 95% of the time, a 20-step
  task finishes cleanly **36%** of the time; 50 steps, **8%**.
- Real benchmarks, oldest → newest, each labelled with its year and model:
  - **S4 WebArena (2023):** best GPT-4 agent **14.4%** vs. humans **78.2%**.
  - **S5 TheAgentCompany (2025):** best agent **30.3%** of office tasks.
  - **S6 CRMArena-Pro (Salesforce, 2025):** ~**58%** single-turn →
    ~**35%** multi-turn.
  - **S7 τ-bench (Sierra, 2024):** GPT-4o **~61%** on one try, but only
    **~25%** chance of solving the same issue **8 times in a row**.
- Line: "Models are improving fast. But the longer and more open-ended the task,
  the more chances it has to break."

### 6 · Cost per success (3:40–4:15)
- Reuse the template bill scene. **CALC-3:** $4.20 ÷ 0.303 = **$13.86 per
  finished task**; on average **3.3 tries** per success, and only if failures
  can be detected and retried automatically.
- Line: "The demo shows one pass. Your bill shows every attempt."

### 7 · The human cost (4:15–4:50)
- **S8 METR (2025, randomized trial):** experienced developers *expected* AI to
  cut their time by **24%**; it *increased* it by **19%**. Afterwards they still
  believed it had made them ~20% faster.
- Point: someone has to check the agent's work, and that time is rarely on the
  invoice. (Caveat on screen: early-2025 tools, 16 developers, large familiar
  codebases.)

### 8 · What companies are finding (4:50–5:30)
- **S9 Gartner (June 2025):** predicts **over 40%** of agentic AI projects
  will be cancelled by end of 2027, citing **escalating costs**, unclear value,
  and weak risk controls.
- **S10 MIT NANDA, "The GenAI Divide" (2025):** only **~5%** of enterprise gen-AI
  pilots extract measurable P&L value. We say "about 5% show measurable value",
  not the press version ("95% fail").

### 9 · When agents pay off + close (5:30–6:10)
- Not a doom video, but a buyer's guide. Agents earn their keep when:
  1. the task is worth far more than the tokens (S1: Anthropic's own condition);
  2. the workflow is narrow and repeatable (S6: workflow execution was the one
     skill above 83%);
  3. caching is engineered in (S3 / CALC-1);
  4. a cheap automatic check catches failures before a human has to.
- Close on the template line: **"Agents bill per attempt, not per answer."**
- End hook to next video (AI money loop): "Next: who is actually paying for all
  these tokens."

---

## Sources (verified 2026-12-01)

Primary sources were read directly unless noted.

- **S1** Anthropic Engineering, "How we built our multi-agent research system"
  (Jun 2025): "agents typically use about 4× more tokens than chat interactions,
  and multi-agent systems use about 15× more tokens than chats."
  https://www.anthropic.com/engineering/multi-agent-research-system
- **S2** Manus, "Context Engineering for AI Agents: Lessons from Building Manus"
  (Jul 2025): input-to-output ratio "around 100:1"; "a typical task in Manus
  requires around 50 tool calls"; KV-cache hit rate is "the single most important
  metric." https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus
- **S3** Official price lists, read 2026-12-01:
  Claude: https://platform.claude.com/docs/en/about-claude/pricing
  (Sonnet 5.5: $2 in / $10 out / $0.10 cache hit / $2.50 5-min cache write; Opus 5.5:
  $4 / $20 / $0.20). OpenAI: https://developers.openai.com/api/docs/pricing
  (gpt-5.5: $5 / $30 / $0.50 cached).
- **S4** Zhou et al., "WebArena" (2023/ICLR 2024): best GPT-4 agent 14.41% vs.
  human 78.24%. https://arxiv.org/abs/2307.13854
- **S5** Xu et al., "TheAgentCompany" (CMU et al., v2 2025), Table: OpenHands +
  Gemini-2.5-Pro 30.3% success, 27.2 steps, $4.2 per task.
  https://arxiv.org/abs/2412.14161
- **S6** Salesforce AI Research, "CRMArena-Pro" (May 2025): ~58% single-turn,
  ~35% multi-turn; workflow execution >83%. https://arxiv.org/abs/2505.18878
- **S7** Yao et al. / Sierra, "τ-bench" (2024): GPT-4o pass^1 ~61% retail;
  pass^8 ~25%. https://sierra.ai/blog/benchmarking-ai-agents ·
  https://arxiv.org/abs/2406.12045
- **S8** METR, "Measuring the Impact of Early-2025 AI on Experienced Open-Source
  Developer Productivity" (Jul 2025): +19% time vs. −24% forecast.
  https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
- **S9** Gartner press release (25 Jun 2025).
  https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027
  *(read via search result + wide coverage; press release page not fetched directly)*
- **S10** MIT NANDA, "The GenAI Divide: State of AI in Business 2025".
  *(secondary: Fortune, The Register; the original PDF was not read. Use the
  conservative "~5% extract measurable value" wording or swap it out.)*

## Our calculations (shown on screen as "Our calculation")

- **CALC-1** 50 steps (S2), 10k-token starting context, +2k new tokens per step,
  output = input/100 (S2), Sonnet 5.5 prices (S3). Input 2.95 M tokens, output
  30k. Uncached **$6.20**; cached (prefix read at $0.10, new tokens written at
  $2.50) **$0.85**. One chat reply (2k in / 500 out) ≈ **$0.009**.
- **CALC-2** Independent steps at 95% each: 0.95²⁰ = 36%, 0.95⁵⁰ = 8%
  (illustrative of compounding, not a measured rate).
- **CALC-3** $4.20 ÷ 0.303 = $13.86 per finished task; expected tries
  1 ÷ 0.303 ≈ 3.3, assuming independent retries with failure detected.

## Found but NOT used (couldn't verify the primary source)

- FinOps Foundation "State of FinOps 2026" (73% say AI costs exceeded
  projections); McKinsey / "60% of agentic cost is response refinement";
  Gartner Mar-2026 "5–30× tokens per task"; Uber's $1,500/month token cap.
  These came only from aggregators. If you want any of them, I'll check the
  original reports first.
