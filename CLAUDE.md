# Stack Economics — YouTube explainer channel (repo: YTPLEASEVIRAL)

Faceless YouTube explainer channel. Every video is a programmatic motion-graphics
piece built with **HyperFrames** (HTML/CSS/GSAP compositions rendered to MP4).

## Channel niche (two lanes, one channel)

1. **The AI Bubble & Tech Economics** — follow the money. Capex vs. revenue,
   circular AI deals (who invests in whom, who buys whose chips/cloud),
   valuations vs. actual earnings, who is really paying for the AI build-out.
2. **Agentic AI, System Design & Strange Business Models** — how things work
   under the hood: AI agent architectures, how tech systems are wired, SaaS and
   AI pricing models, odd ways companies make money.

The shared thread: *"Here is the hidden mechanism, drawn so you can see it."*
Every video should leave the viewer with one diagram they could redraw.

## Visual style (non-negotiable)

- **Clean dark-mode editorial.** Think financial newspaper graphics on a dark
  background, not a tech-startup landing page.
- Core visual vocabulary:
  - **Editorial charts** — bar/line charts with clear labels, sourced numbers,
    one highlighted series, the rest muted.
  - **Cash-flow diagrams** — boxes for companies, arrows for money, arrow
    thickness = dollar amount. Circular deals drawn as visible loops.
  - **System architecture graphs** — nodes and edges that build up step by step
    (user → agent → tools → model → data).
- Restrained palette: near-black background, off-white text, grey for context,
  **one or two accent colours** used only for emphasis (e.g. green = money in,
  red = money out / loss).
- Strong typography hierarchy; big numbers; generous whitespace.
- **Banned:** generic "AI" purple/blue gradients, glowing neon brains, robot
  stock imagery, floating particles, glassmorphism for its own sake.
- Always show sources on screen for any number (small caption, bottom corner).
- Default format: 1920×1080, 30 fps.

## Locked channel template — `videos/01-agents-cost-test/`

Approved 2026-12-01. **Start every new video by copying this project** and
keep its tokens and motion rules unchanged:

- Ground `#111214` + static 5 % paper grain + very subtle dot grid
  (1.4 px dots, 40 px spacing, 7 % ink). Ink `#ECE8DF`, grey `#77777B`,
  rules `#2A2B2E`, node edges `#3A3B3F`.
- Red `#E5484D` = cost / loss / failure. Green `#4CC38A` = revenue / success.
  Accents carry meaning only.
- Inter throughout: headlines 900 / 76 px / −2 % tracking, hero numbers
  900 / 170 px tabular figures, labels 28–40 px. Left text column x 200–940,
  graphic x 1000–1780. Headline + first object visible on frame 0 (thumbnail).
- Diagram nodes: dark fill, 3 px border, 10 px radius; the **active node lights
  up with a soft glow** in its state colour (ink / red / green), then fades back.
  That subtle node glow is the only glow allowed.
- Bars: 110 px tall, 14 px rounded corners, revealed with `clip-path` (never
  `scaleX`, which squishes labels). A value label rides the growing edge.
  A dashed reference line marks the baseline being compared against.
- Headline swaps: the old line fully blurs out **before** the new one starts.
- Words appear as the narrator says them (word-level cues).
- Punchline lines (e.g. "You see one.") hold an extra **0.3–0.4 s** after the
  last word lands before the scene exits or cuts.
- Illustrative numbers must say "Illustrative" on screen; real ones get a source.

## v2 rules — documentary motion graphics (from Video #2 on)

These extend the template above; where they conflict, v2 wins. Reference
implementation: `tools/hf/` (stickman rig, camera, textures, SFX) and
`videos/03-v2-look-test/`.

1. **Length & pacing:** target **8:30–9:30** = **~1,400–1,450 spoken words** at
   Daniel's 0.93× speed. That comfortably clears YouTube's 8-minute mid-roll mark.
2. **Documentary motion, not a slide deck:**
   - **Camera:** every scene lives inside a GSAP camera wrapper. Use slow
     push-ins, sideways pans between beats (one continuous world, not a cut to
     black) and subtle 3D perspective tilts on cards.
   - **Real-world anchors:**
     - Company logos/badges (Nvidia, Microsoft, OpenAI, Amazon, Anthropic…)
       come from **official press kits / brand pages**, unaltered.
     - "SEC filing / press release" cards quote **real text, verbatim**, with
       the document name, date and link on screen. A translucent red or yellow
       highlighter sweeps the key line. Never invent or paraphrase inside a
       quote card.
     - Animated stock/capex curves and custom SVG icons (GPUs, server racks,
       cash stacks).
   - **Constant micro-motion:** no 3–6 s static holds. Something moves every
     2–3 s: green dollar packets travelling along curved Bezier paths, gentle
     camera drift, or progressive callout highlights. Glowing money packets are
     allowed (an extension of the node-glow rule); everything else stays glow-free.
   - **Depth & texture:** a parallax dot grid (moves slower than the camera),
     a stepped film grain, a soft vignette, and elevated foreground cards with
     a soft drop shadow.
3. **Official host: the Editorial stickman** (locked 2026-12-01; `tools/hf/stickman.py`,
   `style="editorial"`, the default). Approved look: `videos/04-host-styles/host-style-1-editorial.mp4`.
   - **Look:** thick rounded strokes in `#F4F4F5`, an oversized round head,
     expressive eyebrows and dot eyes, and a small **red tie `#EF4444`**. The tie is
     drawn **in front of the arms**.
   - **Grounding:** a soft dark shadow ellipse sits under the feet.
   - **Rig:** shoulders, elbows, hips and knees, plus body lean, all driven by GSAP
     joint rotations.
   - **Faces:** `neutral`, `confident`, `confused`, `sweating` (with falling
     drops), `shocked`.
   - **Props:** `$` bill, laptop, GPU.
   - **Company characters:** the same figure with a colour-coded tie, `tie="nvidia"`
     etc. (green Nvidia, blue Microsoft, white OpenAI, orange Amazon, coral
     Anthropic…, see `TIE`). Always add a text label under them too.
   - **Money flows:** curved paths drawn with `flow_svg()` (`tools/hf/v2.py`), with
     an arrowhead at the end and one mid-path, so the direction is always readable.
   - The other styles (`line`, `sketchy`, `pill`) stay in the rig for one-off gags only.
4. **Audio polish:**
   - **SFX synced to `vo_words.json` cues**, from the bundled Pixabay library
     (commercial use OK, no attribution needed):
     - soft click on reveals
     - quiet low thud on red failures/overruns
     - short whoosh on camera pans (rotate takes)
     - pop when a money packet lands

     SFX sit at volume ~0.2–0.35, under Daniel. Never use synthesised tones.
   - **Optional background music** at the final mux:
     `python tools/mux.py in.mp4 out.mp4 --bg-music track.mp3`. The track is
     mixed ~18 dB below Daniel's measured loudness (`amix normalize=0`), with a
     2 s fade-in and 4 s fade-out. You supply the music track.

## Voiceover — Cartesia (fixed narrator)

- **Narrator voice ID: `47c38ca4-5f35-497b-b1a3-415245fb35e1`** ("Daniel",
  en-US male). Use it for every video. Model `sonic-3.6`, API version
  `2026-08-14` (pinned in `tools/voiceover.py`).
- Key: `CARTESIA_API_KEY`. In cloud sessions it is also saved as a network
  secret for `api.cartesia.ai`, so the proxy injects it (scripts send a
  placeholder). Never write the key into any file; `.env` is git-ignored.
- Pipeline per video:
  1. Write the narration to `script.txt` in the video folder.
  2. `python ../../tools/voiceover.py script.txt assets` → `assets/vo.wav` +
     `assets/vo_words.json` (word-level timestamps via `/tts/sse`,
     `add_timestamps: true`).
  3. `python sync.py` → maps words to animation cues and writes them into each
     scene between `/* CUES */` markers, plus scene/root durations into
     `index.html`. The voice is the clock: animation follows the words.
  4. HyperFrames `check`, `snapshot`, then `render`.
- **Full-length videos** (`videos/02-agents-cost/` is the reference):
  `SCRIPT.md` beats (`## N · Title — m:ss`) → `python make_vo.py` (one Cartesia call
  per beat, 1.5 s pauses between beats, speed 0.93) → `python build.py` (one scene
  per beat, every cue = a spoken word; shared helpers in `build_lib.py`) → check →
  snapshot every scene → render. Re-running `make_vo.py` + `build.py` re-syncs all.

## Strategy (from `notes/niche_research_and_strategy.md`)

**Our edge:** code-driven visuals (charts, cash-flow diagrams, architecture
graphs, UI recreations) look cleaner than stock-footage "AI slop" and take a
fraction of the time of After Effects. YouTube increasingly demonetizes
repetitive/inauthentic content — we win with **original scripts + real data +
custom programmatic visuals**.

**Every topic must pass three filters:**
1. **Reusable component moat** — can ~80% of the scenes reuse our existing
   HyperFrames components (chart, flow diagram, callout card, timeline)?
2. **Monetization safety** — original script, real sourced numbers, custom visuals.
3. **High advertiser RPM** — Tier-1 English audience in tech/AI/finance/economics.
   Our lanes sit around **$12–$25+ RPM**.

**Trending angles to mine:**
- AI economy: the "AI Accountability Gap" (huge enterprise AI/cloud spend vs.
  flat profit impact), debt-funded data-centre build-outs, who profits vs. who
  pays in the AI stack, circular hyperscaler ↔ chipmaker ↔ AI-lab cash flows.
- Agentic AI: autonomous enterprise workflows, **"agentic payments"** (payment
  rails built for AI agents), *"Why [Company]'s Business Model Is So Strange"*.
- Visuals for these: animated balance sheets, capex-vs-revenue charts,
  architecture node graphs, UI mockups, unit-economics waterfalls.

**Topic research method:**
- Hunt **outliers**: small/new channels (<20K–50K subs) pulling 5x–40x their
  sub count in views within 30–90 days = demand exceeds supply. Study the
  packaging (title, curiosity gap, thumbnail) and comments (follow-up
  questions = free sequel ideas).
- Catch text trends before they hit video: Reddit (r/dataisbeautiful,
  r/explainlikeimfive, r/technology, r/economics), Hacker News, arXiv,
  Substack/X finance threads, Google Trends "rising".
- Launch plan: batch-test 3–5 videos (Shorts or 3–8 min) before
  over-optimizing templates.

## Project files

- `notes/niche_research_and_strategy.md` — full strategy (source of truth if it
  conflicts with this file). Also covers adjacent niches we are *not* doing
  right now (science paradoxes, geopolitics/chokepoint maps).
- `ai_biz_outliers.json`, `biz_system_outliers.json`, `live_outliers.json` —
  outlier scans from 2026-12-01. Each entry: `title`, `channel_name`, `views`,
  `subscribers`, `outlier_ratio` (= views ÷ subscribers), `views_per_day`,
  `age_days`, `duration_seconds`, `query`.
- `outlier_finder.py` + `README.md` — zero-dependency scraper (Python 3.10+).
  Small-channel scan:
  `python outlier_finder.py --preset hyperframes --max-subs 50000 --min-ratio 3 --export small_channel_outliers.json`

**What the 2026-12-01 scans showed:** "AI bubble" is the biggest demand pool
(multiple 1M–2.7M-view videos, e.g. *Why Hasn't The AI Bubble Popped (Yet)?*,
*Who's Actually Paying For The AI Bubble?*) but is crowded by mid-size channels
(MonkeyExplains has 4 hits). The clearest **tiny-channel** breakouts are in the
agent/SaaS lane: *Why AI Agents Make You Less Productive* (15x, 1.5K subs),
*SaaS is dead* (7.3x, 1.1K subs), *AI agent ontology* (5.3x, 3.8K subs).

## Installed skills (`.claude/skills/`)

- `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use` — build,
  preview and render videos; ready-made blocks (charts, captions, transitions);
  voiceover/music/SFX.
- `gsap-*` — animation API reference (timelines, easing, stagger).
- `frontend-design` — layout/typography/aesthetic direction.
- `explainer-video`, `diagram-animation`, `isometric-animation`,
  `whiteboard-animation` — scripting, storyboarding and diagram reveals.
- Also: `style-sampling`, `reverse-any-video`, `slideshow`, `wrapped-video`,
  `figma`, `remotion-to-hyperframes`.

Read `hyperframes` first before building or editing any video.

## Workflow for a new video

1. **Pick the topic** from the outlier JSON files (high outlier score + fits a lane).
2. **Research & fact-check** — collect real numbers with sources.
3. **Script** — hook in first 10 s, one core question, ~8–12 min, plain English.
4. **Storyboard** — scene list; each scene = one idea + one visual (chart,
   cash-flow diagram, or architecture graph) + narration lines.
5. **Voiceover** — generate/record, then transcribe for timing.
6. **Build** — one HyperFrames sub-composition per scene in `compositions/`,
   mounted by `index.html`; reuse registry blocks before hand-writing.
7. **Check & preview** — `npx hyperframes check`, then preview in Studio.
8. **Render** to MP4, review, then thumbnail + title.

Keep each video in its own folder under `videos/<nn>-<slug>/`.
