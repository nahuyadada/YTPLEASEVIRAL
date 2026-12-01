# New Channel Visual & Animation Spec (Dual-Theme Long-Form)

> **Purpose:** Feed this file + the 3 reference images in `branding/new-channel/` directly to Claude Code so every HyperFrames scene matches our exact visual identity.

---

## 1. Channel Identity & Audience

- **Audience:** All-ages general audience (kids, teens, adults, seniors) — smart-curious tone, zero jargon barrier, never childish (do **not** trigger "Made for Kids" / COPPA).
- **Content Pillars:**
  1. **Human Body Glitches** (*"What actually happens inside your body when..."*)
  2. **Everyday Hidden Mechanics** (*"How ordinary machines/systems actually work"*)
  3. **Weird History & "What If" Survival** (*"How long would you survive..."*)
- **Format:** Long-form `1920×1080`, 30 fps, target **8:30–10:30** (~1,400–1,600 spoken words) to clear YouTube's 8-minute mid-roll mark.
- **Core Thread:** *"Show the human moment first, then peel away the surface so the viewer can literally see the mechanism."*

---

## 2. The Dual-Theme Visual System (Non-Negotiable)

Every video alternates smoothly between **two distinct worlds** so the viewer's eyes never fatigue and every explanation feels tangible:

### World A — Story Mode (Warm Paper)
Used for hooks, relatable everyday setups, stickman reactions, and chapter breather/scorecard beats.
- **Background:** Warm cream paper `#F5F0E6` + subtle 4% paper grain + fine dot grid (`1.4 px` dots, `40 px` spacing, `8%` dark ink).
- **Primary Ink:** Deep charcoal `#181A1F`.
- **Muted Environment Props:** Warm tan/sand `#E2D9C8` and soft slate `#94A3B8` so the character and callouts always own the foreground.
- **Shadow:** Soft flat dark ellipse (`rgba(24, 26, 31, 0.14)`) grounding the stickman's feet.

### World B — X-Ray Blueprint Mode (Deep Navy)
Used whenever we zoom *inside* the body, machine, or physics to show how it actually works.
- **Background:** Deep technical navy `#0F172A` + subtle thin engineering grid (`#1E293B`, `40 px` spacing).
- **Technical Linework:** Crisp off-white `#F1F5F9` (`2–3 px` uniform strokes, rounded caps/joins).
- **Cutaway Rules:** Outer skin/casing fades to 25% wireframe; active internal parts light up with meaning-only accent colors.

### Shared Semantic Accent Palette (Meaning Only)
| Role | Hex | Used For |
| :--- | :--- | :--- |
| **Brand Hoodie / Hero** | `#E05A3A` | Stickman's burnt-orange terracotta hoodie (pops on both `#F5F0E6` and `#0F172A`) |
| **Danger / Pressure / Pain** | `#EF4444` | Cracks, heat, nerve spikes, `STOP` / `DANGER` pills |
| **Safe / Intact / Flow** | `#10B981` | Healing, intact status, normal readings, `STATUS: INTACT` pills |
| **Energy / Trigger / Motion** | `#F59E0B` | Sparks, flow arrows, active step highlights, directional vectors |
| **Info / Water / Cool** | `#38BDF8` | Sweat drops, fluid flow, oxygen, cold temperatures |

---

## 3. Official Protagonist: White-Head Expressive Stickman ("YOU")

Reference: `branding/new-channel/character-sheet.jpg`

- **Head:** Oversized crisp pure-white circle (`#FFFFFF`) with thick uniform dark charcoal stroke (`#181A1F`, `4–5 px`). No nose, no ears, no hair.
- **Face:** Solid dark dot eyes, bold floating eyebrows, simple expressive mouth line.
  - Required expressions: `neutral`, `curious`, `shocked`, `sweating` (with falling `#38BDF8` drops), `confident`, `dizzy` (spiral eyes).
- **Torso:** Flat 2D **burnt-orange terracotta hoodie (`#E05A3A`)** with `#181A1F` outline and two simple white drawstrings. (No corporate tie.)
- **Limbs:** Clean `#181A1F` stick arms and legs with rounded caps, simple dark oval shoes, driven by GSAP joint rotations (shoulders, elbows, hips, knees, body lean).
- **Role:** Always acts as **"YOU"** — the viewer's crash-test dummy experiencing the scenario.

---

## 4. Signature UI & Motion Grammar (Inspired by Our 4 References)

1. **Persistent Lightweight HUD (when relevant):**
   - **Top-left:** Chapter / step pill (`STEP 1 / 4`, `ERA 3`).
   - **Top-right:** Live tabular stopwatch (`00:04.20`) and/or status pill (`STATUS: INTACT`, `HEART RATE: 140 BPM`).
2. **Bold Pill-Badge Typography:**
   - Clean geometric sans-serif (**Inter** or **Plus Jakarta Sans**), heavy weights (`800–900`) for headlines, tabular figures for all numbers/timers.
   - Highlight punchline words inside rounded colored pill badges (`YOUR BODY` `[REACTS IN 0.2s]`) rather than walls of text.
3. **Cutaway + Synced Mini-Telemetry (X-Ray Mode):**
   - Thin white leader-lines pointing to 2–3 short uppercase labels (`1. PRESSURE`, `2. SIGNAL`, `3. RESPONSE`).
   - Animated flow particles / moving arrows along Bezier paths.
   - `NORMAL vs. YOU` horizontal comparison bars (revealed via `clip-path`, never `scaleX`).
   - Small bordered **live corner telemetry box** (sine wave, heart rate, pressure gauge) synced to the main animation.
4. **Breather / Scorecard Frames:**
   - Between chapters, cut for 1.5–2.5 seconds to a clean minimalist warm-paper card (e.g., hourglass icon + `YOU LASTED: 2 MINUTES`, or a horizontal timeline arrow) to reset pacing.
5. **Motion & Audio Rules:**
   - **Camera wrapper:** Every scene lives inside a GSAP camera container (slow push-ins, smooth sideways pans, and zoom-in transitions from Story Mode straight into X-Ray Blueprint Mode).
   - **Constant micro-motion:** No static holds longer than 2 seconds — particles flow, timers tick, eyebrows shift, or camera drifts.
   - **Crisp SFX:** Pair every mechanical click, pop, swoosh, heartbeat, pill-pop, and timer tick with tight sound effects.
   - **Banned:** Generic 3D renders, photorealistic stock footage, neon purple AI gradients, messy sketch lines.

---

## 5. Reference Files to Attach When Prompting Claude

- `branding/new-channel/character-sheet.jpg` — Stickman proportions, hoodie color, and 6 expressions.
- `branding/new-channel/story-mode-ref.jpg` — Warm-paper Story Mode framing, HUD, and pill typography.
- `branding/new-channel/blueprint-mode-ref.jpg` — Deep-navy X-Ray Blueprint Mode, cutaways, comparison bars, and corner telemetry box.
