# SPEC — 01 AI agents cost test (style test for Video #1)

GOAL:    In 20 s the viewer sees why an AI agent costs more than the demo suggests:
         one request is many model calls, and failed checks loop back and bill again.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps. Cartesia narration (assets/vo.wav); timing driven by sync.py cues.
TIME:    Set by the voiceover: 21.2 s of speech + 2.3 s hold = 23.5 s. Scenes split before "The demo".

LOOK:    Same as 00 ("dark newsprint"): ground #111214 + 5 % static grain, ink #ECE8DF,
         grey #77777B, rules #2A2B2E. Red #E5484D = cost / failure, green #4CC38A = success.
         Inter 900 headlines 76 px; meter 170 px tabular; labels 32–40 px.
         Text column x 200–940; diagram x 1000–1780.
OBJECTS: Architecture graph: You → Agent (plans) → Search / Code / Docs (tools) →
         Check → Answer, plus a retry loop from Check back to Agent on the left.
         A request = a small ink packet travelling the edges.
         Bill = two horizontal bars: one clean pass vs. three passes stacked.
MOTION:  Arrivals expo.out; packet hops power2.inOut 0.35–0.4 s, faster on retries;
         exits power3.in 0.2 s. Meter steps on each arrival, then holds still.
SHOTS:
  0.0–2.0   "One request. Many hidden steps." Graph builds top to bottom.
  2.0–4.6   Pass 1: packet You→Agent→3 tools→Check. Check flashes red "✗". $0.20.
  4.6–6.8   Retry loop (red path), pass 2, ✗ again. $0.40.
  6.8–8.8   Pass 3, Check ✓ green → Answer. $0.60, 15 model calls.
  8.5–11.0  "3 attempts. You see one." Blur-out.
  11.0–16.2 "The demo shows one pass." Bar 1 $0.20; bar 2 grows pass + retry + retry = $0.60.
  16.2–20.0 "Agents bill per attempt, not per answer." Hold ≥ 3 s.
BANNED:  as 00, plus glowing "AI brain" nodes, robot imagery, animated dashed "data flow" loops.
         Exception (owner-approved): a soft state-coloured glow on the ACTIVE diagram node only.
DATA:    Illustrative (on screen): $0.20 per pass = 5 model calls (plan, 3 tools, check).
QA:      frames 1.9, 4.0, 8.6, 10.0, 15.5, 19.0.
