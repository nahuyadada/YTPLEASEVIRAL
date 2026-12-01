# YTPLEASEVIRAL — YouTube explainer channel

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

## Project files

- `notes/niche_research_and_strategy.md` — full strategy & style notes (source of truth if it conflicts with this file).
- `ai_biz_outliers.json`, `biz_system_outliers.json` — scraped breakout YouTube
  "outlier" videos (videos that massively outperform their channel's average).
  Use them to pick topics, titles and hooks.
- `outlier_finder.py` + `README.md` — the scraper that produces those JSON files.

> Note: as of the first Claude setup session these files lived only on the
> owner's PC and were not yet pushed to this repo. If they are missing, ask
> for them rather than guessing their contents.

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
