# SPEC — 00 SaaS pricing test (style test for Video #1)

GOAL:    In 20 s the viewer gets the core mechanism of "SaaS is dead?": per-seat
         revenue collapses when AI does the work, per-result revenue grows with it.
         Also a test of the channel look and the render pipeline.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps, silent (test).
TIME:    20 s x 30 = 600 frames. Two scenes: seats 0–10 s, chart 10–20 s.

LOOK:    "Dark newsprint". Ground #111214 with a static paper-fibre grain at 5 %.
         Ink #ECE8DF (all read text, structural marks). Context grey #77777B.
         Rules / gridlines #2A2B2E.
         Accents carry meaning only: red #E5484D = revenue lost, green #4CC38A =
         revenue earned. At most one accent focus per beat.
         Type: Inter 900 headlines 76 px, -2 % tracking, line-height 1.05;
         Inter 400/700 body 40–44 px; hero numbers Inter 900 170 px, tabular figures.
         Left-aligned editorial grid: text column x 200–940, graphic x 1000–1780.
OBJECTS: Seat = a person glyph (head circle + shoulders), 100 in a 10 x 10 grid,
         ~80 % of frame height. An empty seat = dashed outline of the same glyph.
         Chart = two lines on a plain axis, labels on the marks, no legend.
MOTION:  Arrivals expo.out / power4.out; line draws power2.inOut; exits power3.in,
         0.2 s. Headline words blur 6 px → 0, 0.07 s apart. Seat stagger 12 ms.
         Count-ups 1.4 s then hold dead still.
SHOTS:
  0.0–4.0   "Software charges per seat." Grid fills, "100 seats × $50" → $5,000 counts up.
  4.0–10.0  Headline swaps: "Then AI does the work of 80." 80 seats drain bottom-up
            to empty outlines (red flash), total counts 5,000 → 1,000 in red, "−80%".
            Takeaway "Same work. 80% less revenue." holds; blur-out at 9.7.
  10.0–16.6 "So pricing moves to results." Axes, then red per-seat line draws down,
            green per-result line draws up, crossover dot at 50 %.
  16.6–20.0 Headline swaps to "Charge for the work, not the worker." Hold ≥ 3 s.
BANNED:  purple/blue gradients, glow, neon, particles, glass cards, everything centred,
         every element fade-and-slide-up, legends, KPI card grids, pills/chips,
         monospace caps labels, corner HUD decoration, text moving while read.
DATA:    Illustrative only (on screen): 100 seats at $50/mo; 5,000 tickets/mo at
         $1 per AI-resolved ticket. Per-seat = 5000·(1−s); per-result = 5000·s.
QA:      frames 3.5 (full grid + $5,000), 8.5 (drained grid, $1,000 red, takeaway),
         15.5 (both lines + crossover), 19.0 (final line).
