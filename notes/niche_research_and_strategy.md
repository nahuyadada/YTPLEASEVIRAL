# YouTube Channel Strategy & Niche Research (Claude + HyperFrames)

*Saved from conversation on 2026-12-01*

---

## 1. Your Core Advantage: Claude + HyperFrames

**HyperFrames** (by HeyGen) turns Claude Code into a programmatic motion-graphics engine using HTML/CSS/JS/GSAP rendered deterministically to MP4.

Instead of competing in generic AI-video/stock-footage "slop" niches (which YouTube increasingly demonetizes for repetitive/inauthentic content), lean into formats where **code-driven visuals look cleaner and take a fraction of the time of After Effects**:
- Animated line, bar, and cash-flow charts
- System architecture & workflow diagrams
- Clean UI recreations & code blocks
- Animated SVG maps, trade routes, and timelines
- 2D physics, math, and probability visualizers

---

## 2. How to Research & Validate Niches

### A. Hunt for "Outlier" Videos
Look for **small or newer channels (<20K–50K subs) getting 5x–40x+ their subscriber count** in views within the last 30–90 days. That proves viewer demand currently exceeds creator supply.
- Use `outlier_finder.py` in the parent folder (`--max-subs 50000 --min-ratio 3`).
- Study **packaging** (title + curiosity gap + thumbnail concept) and **comment sections** (viewer follow-up questions = free sequel ideas).

### B. Catch Text Trends Before They Hit Video
Turn fast-moving text/data stories into visual explainers:
- **Reddit:** `r/dataisbeautiful`, `r/explainlikeimfive`, `r/technology`, `r/economics` (*Top -> This Week*)
- **Hacker News / arXiv / Product Hunt:** Viral papers, benchmarks, dev/AI drama
- **Substack & X:** Viral threads, financial breakdowns, and charts
- **Google Trends:** "Rising" queries over the past 7–30 days

### C. Three Validation Filters
1. **Reusable Component Moat:** Can you reuse 80% of your HyperFrames components (charts, callout cards, timelines, map layers) across videos?
2. **Monetization Safety:** Original scripts + real data + custom programmatic visuals = safe monetization and high retention.
3. **High Advertiser RPM:** Target Tier-1 English audiences in Finance, Tech/AI, Economics, Geopolitics, or Science (\$8–\$30+ RPM).

---

## 3. Top Trending & High-RPM Niches (Late 2026)

### 1. The "AI Bubble" & AI Economy Reality Checks (\$12–\$25+ RPM)
- **Trending angles:** The **"AI Accountability Gap"** (surging enterprise cloud/AI spend vs. flat EBIT impact), debt-leveraged data-center buildouts, and who actually profits vs. pays in the AI stack.
- **HyperFrames visuals:** Animated balance sheets, circular hyperscaler-to-chipmaker cash-flow diagrams, capex vs. revenue charts.

### 2. Visual Science, Math & "Paradoxes Explained" (\$8–\$18 RPM)
- **Trending angles:** *"Every [Paradox / Concept] Explained in X Minutes"* compendiums, physics/probability paradoxes, counterintuitive math. Small channels are breaking out at 20x–40x subscriber counts here.
- **HyperFrames visuals:** Minimalist dark-mode 2D diagrams, branching timelines, probability simulations.

### 3. Geopolitics, Semiconductors & Resource Chokepoints (\$10–\$22+ RPM)
- **Trending angles:**
  - **AI Chip & Cloud Export Controls** and ASEAN (Malaysia/Singapore) neutrality
  - **Global Nuclear & SMR Boom** to power AI data centers (vs. fuel-cycle dependencies)
  - **Rare Earth Midstream Chokepoints** (chemical smelting & permanent magnets)
  - **Europe's €10B Autonomous Human Spaceflight Push** (ESA ministerial vote)
- **HyperFrames visuals:** Animated SVG maps, chokepoint zooms, supply-chain flowcharts.

### 4. Agentic AI, System Design & Fintech Rails (\$12–\$25+ RPM)
- **Trending angles:** Autonomous enterprise workflows, **"Agentic Payments"** (new banking/payment rails built for AI agents executing transactions), and *"Why [Company]'s Business Model Is So Strange"* breakdowns.
- **HyperFrames visuals:** Architecture node graphs, UI mockups, unit-economics waterfalls.

---

## 4. Verified Live Outliers (Captured 2026-12-01)

 Full raw data is in [`../live_outliers.json`](../live_outliers.json).

| Outlier Ratio | Views | Channel Subs | Views/Day | Video & Link |
| :--- | :---: | :---: | :---: | :--- |
| **41.1x** | 66.6K | 1.6K | 3.2K | [Every Paradox That Breaks Reality Explained in 12 Minutes](https://www.youtube.com/watch?v=3HHl3Oy34io) — *Karakulya Explains* (3w ago) |
| **10.3x** | 2.7M | 265K | 97.1K | [Why Hasn't The AI Bubble Popped (Yet)?](https://www.youtube.com/watch?v=7rtn4doHIuY) — *MonkeyExplains* (4w ago) |
| **2.5x** | 130.7K | 51.8K | 4.7K | [The Most Disturbing Physics Paradoxes Explained](https://www.youtube.com/watch?v=fReTfd55mfI) — *Bluntly Explained* (4w ago) |
| **1.3x** | 459.9K | 362K | 459.9K | [A Once in a Lifetime AI Crash Is Coming...](https://www.youtube.com/watch?v=UCSNAwSn4Nk) — *ProfSteveKeen* (1d ago) |
| **1.1x** | 292.2K | 265K | 58.4K | [Who's Actually Paying For The AI Bubble?](https://www.youtube.com/watch?v=nw_xhJ2Mq9Q) — *MonkeyExplains* (5d ago) |

---

## 5. Fast Launch Action Plan

1. **Pick 1–2 lanes** (e.g., *AI/Tech Economics* or *Visual Paradoxes/Systems*).
2. **Run a small-channel outlier scan:**
   ```powershell
   python ..\outlier_finder.py --preset hyperframes --max-subs 50000 --min-ratio 3 --export ..\small_channel_outliers.json
   ```
3. **Feed the JSON to Claude Code** to extract winning title hooks, draft an original script with real numbers, and generate reusable **HyperFrames** scene components.
4. **Batch-test 3–5 videos** (Shorts or 3–8 min explainers) before over-optimizing templates.
