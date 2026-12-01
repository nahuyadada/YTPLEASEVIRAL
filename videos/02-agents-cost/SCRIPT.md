# Stack Economics — Video #1 script (APPROVED 2026-12-01)

**Title (working):** AI Agents Cost More Than They Save (Here's the Math)
**Narrator:** Cartesia "Daniel" (`47c38ca4-…`) · **Target:** 8:30–9:00

Format: each beat has the **spoken line** (exactly what goes to `script.txt`),
then **ON SCREEN** notes. Source tags `[S#]` match `OUTLINE.md`; `[CALC]` lines
show "Our calculation" plus the assumptions on screen. Every benchmark shows its
**source + year** on screen.

---

## 1 · The receipt — 0:00

Here's a receipt from the future of work.
In twenty twenty-five, researchers at Carnegie Mellon built a fake software company and put AI agents to work in it.
In their published results, the best agent cost four dollars and twenty cents per task.
It finished thirty percent of them.
So the real price of one finished task was not four dollars and twenty cents.
It was thirteen dollars and eighty-six cents.
Now compare that to asking a chatbot a question. One reply costs less than one cent.
Same models. Same price list. A bill that's more than a thousand times bigger.
Here's exactly where that money goes.

> ON SCREEN: receipt lines print one by one: "$4.20 per attempt" → "30.3% finished"
> → total line "$13.86 per finished task" (red). Then a tiny second receipt:
> "1 chat reply: < $0.01". Source: *TheAgentCompany, CMU et al., 2025 [S5]* ·
> chat cost *Our calculation, Claude Sonnet 5.5 list price [S3]*.

## 2 · Chat vs. agent — 0:40

A chatbot does one thing: you ask, it answers. One model call.
An agent works in a loop.
It plans. It calls a tool, like search or a code runner. It reads the result. It decides what to do next. Then it checks its own work.
Every one of those steps is another model call, and every call is billed.
Anthropic published its own numbers on this.
Its agents use about four times more tokens than a chat.
Its multi-agent systems, where several agents work together, use about fifteen times more.
And that's typical.
The expensive part is hiding inside the loop.

> ON SCREEN: template graph (You → Agent → Search / Code / Docs → Check → Answer),
> packet + model-call meter. Then two bars: "Agent ≈ 4× chat", "Multi-agent ≈ 15×".
> Source: *Anthropic Engineering, 2025 [S1]*.

## 3 · Context bloat — 1:25

Here's the part most people miss.
A language model has no memory between calls.
So on every single step, the agent sends the whole conversation again. Every instruction, every tool result, everything it has done so far.
Step one reads the task. Step fifty reads the task, plus all forty-nine steps before it.
The team behind the agent Manus shared real numbers.
A typical task takes around fifty tool calls.
And for every one token the agent writes, it reads about one hundred.
Let's run that.
Start with ten thousand tokens of context, and add two thousand new tokens of results each step.
By step fifty, a single call is reading a hundred and eight thousand tokens.
Add up all fifty steps, and one task reads almost three million tokens.
And this is why people watch the wrong number.
On every price list, output tokens look like the expensive part. On Claude Sonnet five point five, output costs five times more than input.
But when an agent reads a hundred tokens for every one it writes, input is most of the bill.
You're not paying the agent to think. You're paying it to re-read.

> ON SCREEN: staircase of 50 bars growing 10k → 108k (grey = re-read history,
> ink = new tokens). Counter "Total read: 2.95M tokens". Source: *Manus, 2025 [S2]*
> · *Our calculation: 50 steps, 10k start, +2k per step*. Then two price chips: "Input $2" vs "Output $10"
> (Sonnet 5.5 [S3]); a 100:1 split bar shows input dwarfing output.

## 4 · Caching — 2:30

There is one switch that changes this bill completely. It's called prompt caching.
If the start of the conversation hasn't changed, the provider can reuse it instead of processing it again, and charge far less.
On Anthropic's current price list, Claude Sonnet five point five costs two dollars per million input tokens.
Cached input costs ten cents. Twenty times cheaper.
So that same fifty-step task costs about six dollars and twenty cents without caching.
With caching, about eighty-five cents.
The team at Manus called cache hit rate the single most important number for a production agent.
But caching is fragile. The cache only works while the start of the prompt stays exactly the same.
Manus warns that even a timestamp at the top of the prompt, or adding and removing tools mid-task, can wipe it out, and every step after that is billed at full price again.
Same agent. Same answer. A seven times smaller bill.

> ON SCREEN: two bars, "$6.20 uncached" vs "$0.85 cached", dashed line at the cached
> price. Price chips from the official lists (Sonnet 5.5 $2 / $0.10; GPT-5.5 $5 /
> $0.50). Source: *Anthropic & OpenAI price lists, Dec 2026 [S3]* · *Manus, 2025
> [S2]* · *Our calculation*. Fragility: a cache bar that snaps red when a timestamp
> token is inserted at the start (illustrative of [S2]'s warning).

## 5 · Reliability — 3:15

But tokens are only half the bill. The other half is failure.
Long tasks break in a very simple way. Errors compound.
If every step is ninety-five percent reliable, a twenty-step task finishes cleanly only about a third of the time.
At fifty steps, it's eight percent.
And real benchmarks show it.
In twenty twenty-three, on WebArena, the best GPT-4 agent completed fourteen percent of everyday web tasks. Humans completed seventy-eight.
In twenty twenty-five, on Carnegie Mellon's office test, the best agent finished thirty percent.
On Salesforce's CRM benchmark, top agents solved fifty-eight percent of one-shot requests, but only thirty-five percent once the task became a real back-and-forth conversation.
And Sierra measured something even more important: consistency.
GPT-4o solved sixty-one percent of retail support cases on one try.
But the chance it would solve the same case eight times in a row was about twenty-five percent.
Models are getting better fast. But the longer and messier the task, the more places it can break.

> ON SCREEN: step-chain of 20 links, links turn red as 0.95ⁿ falls (36%, then 50
> links → 8%) · *Our calculation*. Then one benchmark bar at a time, each with its
> label: **WebArena · CMU · 2023** (GPT-4 14.4% vs. human 78.2%) [S4] ·
> **TheAgentCompany · CMU et al. · 2025** (30.3%) [S5] · **CRMArena-Pro ·
> Salesforce · 2025** (58% → 35%) [S6] · **τ-bench · Sierra · 2024** (pass¹ 61% →
> pass⁸ 25%) [S7].

## 6 · Cost per success — 4:35

So now put the two halves together.
A failed attempt still costs money. You pay for the tokens either way.
If an agent finishes thirty percent of tasks, you need about three attempts for every success.
Four dollars and twenty cents, divided by thirty percent, is thirteen dollars and eighty-six cents per finished task.
The demo shows one pass. Your bill shows every attempt.

> ON SCREEN: template bill scene: bar "pass 1" + "retry" + "retry"; price rides
> the edge to $13.86; dashed line at $4.20. Source: *[S5]* · *Our calculation
> ($4.20 ÷ 0.303)*.

## 7 · Scale math — 5:05

Now scale it to a real team.
Say a company wants an agent to handle ten thousand tasks a month.
If you budget with the demo price, four dollars and twenty cents a try, you expect forty-two thousand dollars.
But to finish ten thousand tasks at a thirty percent success rate, you need about thirty-three thousand attempts.
That's a token bill of about one hundred and thirty-nine thousand dollars a month.
Now the savings side.
Median pay for US software developers and testers is about sixty-four dollars an hour.
If each task would have taken a developer fifteen minutes, the agent saves about sixteen dollars a task.
That's about one hundred and sixty-one thousand dollars a month.
And notice how much depends on reliability.
If the agent's success rate doubled to sixty percent, you'd need about seventeen thousand attempts, and the token bill would drop to around seventy thousand dollars.
At thirty percent, on paper, it still works. Barely.
But that's only the token bill.

> ON SCREEN: three horizontal bars, built in order: "Budgeted at demo price
> $42,000" (ink) · "Actual token bill $138,600" (red, rides the edge) · "Assumed
> savings $161,100" (green). Dashed line at $161,100. Sources: *BLS, May 2025:
> median pay, software developers, QA analysts & testers $64.44/hr [S11]* ·
> *Our calculation; 10,000 tasks/month and 15 min/task are assumptions*. Sensitivity: the red
> bar shrinks to $70,000 when the label flips "30% → 60% success" (*Our calculation*).

## 8 · Beyond tokens — 6:05

Here's what never shows up on the API invoice.
First, someone has to catch the failures.
Across these benchmarks, agents failed somewhere between roughly forty and seventy percent of the time.
An agent can't always tell when it's wrong, so a person has to check the output.
Give that reviewer just two minutes per attempt, at the same sixty-four dollars an hour.
Across thirty-three thousand attempts, that's another seventy-one thousand dollars a month.
Now the total is about two hundred and ten thousand dollars, to save one hundred and sixty-one.
At five minutes per review, the total hits three hundred and sixteen thousand — almost double what you saved.
And there's more.
You need a test suite, called evals, to know whether the agent still works after every change.
You need monitoring, and someone on call when it breaks.
And every time the model is updated, prompts and tools need fixing again.
None of that is a token. All of it is cost.

> ON SCREEN: the Scale Math chart continues: a "Human review $70,900" segment
> stacks onto the red bar, passing the green savings line → total "$209,500" vs
> "$161,100". Then a quiet list builds as a flow, not cards: "Evals → Monitoring →
> On-call → Re-tuning after model updates", labelled *"not on the invoice"*.
> Sources: failure range from *[S5] [S6] [S7]* (39%–70%) · *Our calculation:
> 2 min per review × 33,003 attempts × $64.44/hr [S11]*.

## 9 · The human cost — 7:10

And here's the strangest part: we're bad at noticing it.
In twenty twenty-five, the research group METR ran a randomized trial with experienced open-source developers.
Before starting, they expected AI tools to make them twenty-four percent faster.
In reality, they took nineteen percent longer.
And afterwards, they still believed they'd been about twenty percent faster.
If the people using the tools can't feel the cost, it won't show up in the budget either.

> ON SCREEN: two arrows on one axis: "Expected: 24% faster" (green, pointing left)
> vs "Measured: 19% slower" (red, pointing right); then "Felt: 20% faster" ghosted.
> Source: *METR randomized trial, July 2025 [S8]*. Caveat line: *16 developers,
> early-2025 tools, large familiar codebases*.

## 10 · What companies are finding — 7:45

Companies are starting to see the full bill.
In June twenty twenty-five, Gartner predicted that over forty percent of agentic AI projects will be cancelled by the end of twenty twenty-seven.
The reasons it gave: escalating costs, unclear business value, and weak risk controls.

> ON SCREEN: one hero number "40%+" with the line "of agentic AI projects cancelled
> by end of 2027 (forecast)". Source: *Gartner press release, June 2025 [S9]*.

## 11 · When agents do pay off — 8:05

So are AI agents a scam? No. They're a tool with a very specific price tag.
They pay off when four things are true.
One. The task is worth far more than the tokens. Anthropic says this itself: multi-agent systems only make sense when the task is valuable enough.
Two. The workflow is narrow and repeatable. On Salesforce's benchmark, agents did best on the most structured tasks, step-by-step workflows, at over eighty-three percent.
Three. Caching is built in from day one. On our example task, that's the difference between six dollars twenty and eighty-five cents.
Four. A cheap automatic check catches failures, before a person has to. Every failure a machine catches is one a human doesn't get paid to find.
Get those right, and the math can work.
Skip them, and remember one thing.
Agents bill per attempt, not per answer.

> ON SCREEN: the four conditions build as one flow (value → narrow → cache →
> auto-check), each node lighting green. Sources: *[S1] [S6] [S3]*. Final line in
> the template's closing headline style, held ≥ 3 s. End card: next video, "Who's
> actually paying for all these tokens?"

---

## Word count & timing

Spoken words: **1364** (target 1,300–1,400). At Daniel's
measured pace (~161 wpm from the test) plus beat pauses and punchline holds,
that is about **8:40–9:00**. The exact length is set by the voiceover once
approved.

## New source added for this draft

- **S11** U.S. Bureau of Labor Statistics, Occupational Outlook Handbook,
  "Software Developers, Quality Assurance Analysts, and Testers" (page modified
  30 Nov 2026): 2025 median pay **$64.44 per hour** for the combined group
  (software developers alone: $135,980/yr, May 2025).
  https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm

## Assumptions to confirm (shown on screen as assumptions)

- 10,000 tasks per month (your example).
- 15 minutes of developer time saved per task (the savings side).
- 2 minutes of human review per attempt (main case), 5 minutes (worse case).
- Retries are independent, and every failure is caught (otherwise it's worse).

## Changes from the outline

- MIT stat **dropped** (beat 8 is Gartner only).
- Cold open now contrasts **$13.86 vs. < 1¢ per chat reply**.
- **New beats:** 7 Scale Math, 8 Beyond Tokens.
