"""Dual-theme look for the second channel (spec: branding/new-channel/STYLE_GUIDE.md).

World A "Story" = warm paper; World B "X-Ray Blueprint" = deep navy. One scene can hold both:
  #<sid>-a-grid / #<sid>-a-cam   paper layer (dot grid + camera world)
  #<sid>-b-grid / #<sid>-b-cam   blueprint layer (line grid + camera world), revealed by iris()
  .hud                           screen-fixed HUD (step pill, stopwatch, status pill)
Use the v2 camera() for each layer: camera(SID + "-a", ...) and camera(SID + "-b", ...).

hoodie_svg(pid, x, y, scale, world)  -> the "YOU" host (white head, burnt-orange hoodie)
HOODIE_RIG_JS                        -> rig(p) with this figure's joint pivots
   faces: neutral, curious, shocked, sweating (blue drops), confident, dizzy
"""
import json
from v2 import V2_JS, DOC_JS, PARALLAX, GRAIN_SVG
from stickman import RIG_JS

PAPER, INK, TAN, SLATE = "#F5F0E6", "#181A1F", "#E2D9C8", "#94A3B8"
NAVY, NAVY_GRID, LINE = "#0F172A", "#1E293B", "#F1F5F9"
HOODIE, DANGER, SAFE, ENERGY, COOL = "#E05A3A", "#EF4444", "#10B981", "#F59E0B", "#38BDF8"

# ------------------------------------------------------------------ the host "YOU"
# Drawn from branding/new-channel/character-sheet.jpg. Box 240x380 (feet ~y 362).
# Big white head (centre 120,53 r 51, light grey under-shade), wide boxy hoodie wider than
# the head, fat sleeves, black mitten hands, black waistband, long thick legs, big oval shoes.
# Pivots: shoulders (74|166, 128), elbows y 180, hips (104|136, 248), knees y 296.
HEAD = (120, 53, 51)


def _hoodie_faces(p):
    s = f'stroke="{INK}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    eyes = f'<circle cx="104" cy="57" r="6.5" fill="{INK}"/><circle cx="137" cy="57" r="6.5" fill="{INK}"/>'
    brows = f'<path d="M94 42 Q102 37 111 40" {s}/><path d="M130 40 Q139 37 147 42" {s}/>'
    wavy = f'<path d="M101 86 q4 -5 8 0 t8 0 t8 0 t8 0 t8 0" stroke="{INK}" stroke-width="4.5" stroke-linecap="round" fill="none"/>'

    def spiral(cx):
        return (f'<path d="M{cx} 57 a3 3 0 1 1 3 3 a6 6 0 1 1 -6 -6 a9 9 0 1 1 9 9" '
                f'stroke="{INK}" stroke-width="3.4" stroke-linecap="round" fill="none"/>')
    f = {
        "neutral": eyes + brows + f'<path d="M104 80 Q120 92 137 80" {s}/>',
        "curious": eyes + f'<path d="M94 43 L111 42" {s}/><path d="M129 37 Q138 30 147 37" {s}/>'
                          f'<path d="M116 86 Q122 81 129 85" {s}/>',
        "shocked": eyes + f'<path d="M93 38 Q102 31 111 36" {s}/><path d="M130 36 Q139 31 148 38" {s}/>'
                   f'<ellipse cx="120" cy="85" rx="9" ry="11.5" fill="{INK}"/><ellipse cx="120" cy="91" rx="5.5" ry="4" fill="{HOODIE}"/>',
        "sweating": eyes + f'<path d="M94 45 L110 38" {s}/><path d="M131 38 L147 45" {s}/>' + wavy +
                    f'<g id="{p}-drops"><path id="{p}-d1" d="M170 18 q-9 14 0 19 q9 -5 0 -19z" fill="{COOL}"/>'
                    f'<path id="{p}-d2" d="M72 52 q-7 11 0 15 q7 -4 0 -15z" fill="{COOL}"/></g>',
        "confident": eyes + f'<path d="M94 41 L111 47" {s}/><path d="M130 43 Q139 35 148 40" {s}/>'
                            f'<path d="M107 84 Q122 92 136 78" {s}/>',
        "dizzy": spiral(102) + spiral(135) + wavy,
    }
    return "".join(f'<g id="{p}-f-{k}" opacity="{1 if k == "neutral" else 0}">{v}</g>' for k, v in f.items())


def hoodie_svg(pid, x, y, scale=1.0, world="paper", label=None):
    """The host at page position (x, y) = top-left of its 240x380 box. world: paper | blueprint
    (on blueprint the outline and limbs switch to off-white so he stays visible on navy)."""
    ink = INK if world == "paper" else LINE
    shadow = "rgba(24,26,31,0.14)" if world == "paper" else "rgba(241,245,249,0.10)"
    w, h = round(240 * scale, 1), round(380 * scale, 1)
    ol = f'stroke="{ink}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
    cx, cy, r = HEAD

    def arm(side, sx):
        # outlines start below the shoulder / elbow so the fills hide the seams (one continuous sleeve)
        up = (f'<path d="M{sx} 146 V178" stroke="{ink}" stroke-width="31" stroke-linecap="round"/>'
              f'<path d="M{sx} 128 V180" stroke="{HOODIE}" stroke-width="21" stroke-linecap="round"/>')
        fore = (f'<path d="M{sx} 194 V218" stroke="{ink}" stroke-width="29" stroke-linecap="round"/>'
                f'<path d="M{sx} 172 V218" stroke="{HOODIE}" stroke-width="19" stroke-linecap="round"/>')
        hand = (f'<path d="M{sx - 12} 226 Q{sx - 16} 252 {sx} 254 Q{sx + 15} 252 {sx + 12} 226 Z" fill="{ink}"/>'
                f'<ellipse cx="{sx + (9 if side == "B" else -9)}" cy="236" rx="6" ry="9" fill="{ink}"/>')
        return f'<g id="{pid}-a{side}">{up}<g id="{pid}-e{side}">{hand}{fore}</g></g>'

    def leg(side, hx, toe):
        ln = f'stroke="{ink}" stroke-width="11" stroke-linecap="round" fill="none"'
        return (f'<g id="{pid}-l{side}"><path d="M{hx} 248 V296" {ln}/><g id="{pid}-k{side}">'
                f'<path d="M{hx} 296 V348" {ln}/><ellipse cx="{hx + toe}" cy="352" rx="21" ry="11" fill="{ink}"/></g></g>')

    lab = ""
    if label:
        lab = (f'<div class="sm-label" id="{pid}-label" style="left:{x}px;top:{round(y + h + 6, 1)}px;'
               f'width:{w}px">{label}</div>')
    return f"""<svg class="sm" id="{pid}-svg" viewBox="0 0 240 380" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-allow-overflow>
  <defs><clipPath id="{pid}-hc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>
  <ellipse cx="120" cy="362" rx="82" ry="12" fill="{shadow}"/>
  <g id="{pid}">
    {leg("A", 104, -4)}{leg("B", 136, 4)}
    <g id="{pid}-torso">
      <rect x="70" y="226" width="100" height="24" rx="7" fill="{ink}"/>
      <path d="M92 104 Q70 108 68 132 L66 226 Q66 236 76 236 L164 236 Q174 236 174 226 L172 132 Q170 108 148 104 Z" fill="{HOODIE}" {ol}/>
      <path d="M78 122 Q66 92 94 82 L146 82 Q174 92 162 122 Q142 134 120 134 Q98 134 78 122 Z" fill="{HOODIE}" {ol}/>
      <path d="M106 120 L120 136 L134 120" fill="none" stroke="{ink}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
      <path d="M111 124 V154 M129 124 V154" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>
      <path d="M107 154 L111 162 L115 154 Z M125 154 L129 162 L133 154 Z" fill="#FFFFFF"/>
      {arm("A", 74)}{arm("B", 166)}
      <g id="{pid}-head">
        <circle cx="{cx}" cy="{cy}" r="{r}" fill="#E4E4E7"/>
        <circle cx="{cx + 5}" cy="{cy - 6}" r="{r}" fill="#FFFFFF" clip-path="url(#{pid}-hc)"/>
        <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-width="5.5"/>
        {_hoodie_faces(pid)}
      </g>
    </g>
  </g>
</svg>{lab}"""


# Same rig API as the editorial host, with this figure's pivots
HOODIE_RIG_JS = (RIG_JS
                 .replace('aA: ["#" + p + "-aA", "120 122"]', 'aA: ["#" + p + "-aA", "74 128"]')
                 .replace('aB: ["#" + p + "-aB", "120 122"]', 'aB: ["#" + p + "-aB", "166 128"]')
                 .replace('eA: ["#" + p + "-eA", "120 178"]', 'eA: ["#" + p + "-eA", "74 180"]')
                 .replace('eB: ["#" + p + "-eB", "120 178"]', 'eB: ["#" + p + "-eB", "166 180"]')
                 .replace('lA: ["#" + p + "-lA", "120 228"]', 'lA: ["#" + p + "-lA", "104 248"]')
                 .replace('lB: ["#" + p + "-lB", "120 228"]', 'lB: ["#" + p + "-lB", "136 248"]')
                 .replace('kA: ["#" + p + "-kA", "120 292"]', 'kA: ["#" + p + "-kA", "104 296"]')
                 .replace('kB: ["#" + p + "-kB", "120 292"]', 'kB: ["#" + p + "-kB", "136 296"]')
                 .replace("aA: 8, aB: -8,", "aA: 4, aB: -4,").replace("lA: 9, lB: -9,", "lA: 2, lB: -2,"))
assert HOODIE_RIG_JS.count('"74 128"') == 1 and HOODIE_RIG_JS.count('"136 296"') == 1

# ------------------------------------------------------------------ CSS
DUAL_CSS = f"""
#root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; color: {INK}; overflow: hidden; }}
.layer {{ position: absolute; inset: 0; overflow: hidden; }}
.paper {{ background: {PAPER}; }}
.bp {{ background: {NAVY}; color: {LINE}; }}
.grid {{ position: absolute; left: -400px; top: -300px; width: 8000px; height: 1700px; }}
.paper .grid {{ background-image: radial-gradient(circle, rgba(24,26,31,0.08) 1.4px, transparent 1.6px); background-size: 40px 40px; }}
.bp .grid {{ background-image: linear-gradient({NAVY_GRID} 1px, transparent 1px), linear-gradient(90deg, {NAVY_GRID} 1px, transparent 1px);
            background-size: 40px 40px; }}
.cam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; }}
.prop {{ position: absolute; background: {TAN}; }}
.sm {{ position: absolute; overflow: visible; }}
.sm-label {{ position: absolute; text-align: center; font-size: 32px; font-weight: 800; }}
.hd {{ position: absolute; font-size: 120px; font-weight: 900; line-height: 1; letter-spacing: -0.02em; white-space: nowrap; }}
.pillh {{ position: absolute; font-size: 84px; font-weight: 900; line-height: 1; padding: 14px 36px 16px; border-radius: 60px;
          white-space: nowrap; letter-spacing: -0.01em; }}
.hud {{ position: absolute; z-index: 5; color: {INK}; font-weight: 800; white-space: nowrap; font-variant-numeric: tabular-nums; }}
.hpill {{ font-size: 34px; padding: 10px 26px; border: 3.5px solid currentColor; border-radius: 40px; }}
.watch {{ font-size: 64px; font-weight: 900; display: flex; align-items: center; gap: 16px; }}
.watch svg {{ width: 58px; height: 58px; }}
.status {{ font-size: 30px; padding: 8px 22px; border-radius: 30px; color: #FFFFFF; }}
.tagi {{ position: absolute; z-index: 5; font-size: 28px; color: #64748B; font-weight: 600; }}
.callout {{ position: absolute; font-size: 40px; font-weight: 600; letter-spacing: 0.04em; color: {LINE}; white-space: nowrap; }}
.tele {{ position: absolute; border: 2px solid #334155; border-radius: 6px; background: rgba(15,23,42,0.88); overflow: hidden; }}
.tele .tl {{ position: absolute; left: 16px; top: 10px; font-size: 24px; font-weight: 700; letter-spacing: 0.06em; color: {LINE}; }}
.cmp {{ position: absolute; font-size: 30px; font-weight: 700; letter-spacing: 0.04em; color: {LINE}; white-space: nowrap; }}
.cbar {{ position: absolute; height: 44px; border-radius: 6px; clip-path: inset(0 100% 0 0 round 6px); }}
.hide {{ opacity: 0; }}
.w {{ display: inline-block; }}
"""

# ------------------------------------------------------------------ HTML helpers
STOPWATCH = ('<svg viewBox="0 0 48 48"><circle cx="24" cy="27" r="17" fill="none" stroke="currentColor" stroke-width="4.5"/>'
             '<path d="M24 27 L24 17 M19 5 H29 M24 5 V10 M38 12 L41 9" stroke="currentColor" stroke-width="4.5" '
             'stroke-linecap="round"/></svg>')


def hud_html(step="STEP 1 / 3", status="STATUS: INTACT", status_col=SAFE):
    """Step pill (top-left), stopwatch + status pill (top-right). Green pills take dark text (contrast)."""
    txt = INK if status_col == SAFE else "#FFFFFF"
    return (f'<div class="hud hpill" id="hud-step" style="left:70px;top:58px">{step}</div>'
            f'<div class="hud watch" id="hud-watch" style="right:70px;top:46px">{STOPWATCH}<span id="hud-time">00:00.00</span></div>'
            f'<div class="hud status" id="hud-status" style="right:70px;top:130px;background:{status_col};color:{txt}" data-layout-allow-overlap>{status}</div>')


def leader(lid, pts, label, lx, ly):
    """Thin white leader line through pts [(x,y)...] (anchor first, with a small ring) + an uppercase label."""
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    ax, ay = pts[0]
    return (f'<svg style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible" data-layout-allow-overflow>'
            f'<path id="{lid}-ln" d="{d}" fill="none" stroke="{LINE}" stroke-width="2.5" pathLength="1" '
            f'stroke-dasharray="1 1.2" stroke-dashoffset="1"/><circle id="{lid}-dot" cx="{ax}" cy="{ay}" r="7" fill="{NAVY}" '
            f'stroke="{LINE}" stroke-width="2.5" opacity="0"/></svg>'
            f'<div class="callout hide" id="{lid}" style="left:{lx}px;top:{ly}px">{label}</div>')


def telemetry(tid, x, y, w, h, title, color=ENERGY, calm=6, burst=34, length=2400):
    """Corner telemetry box: a scrolling wave (calm, then a burst). Animate with
    tl.fromTo('#<tid>-wave', {x: 0}, {x: -(length - w), ...})."""
    import math
    pts, mid = [], h / 2 + 14
    for i in range(0, length + 1, 6):
        a = calm if i < length * 0.45 else burst * (1 if i < length * 0.8 else 0.55)
        pts.append(f"{i},{mid + a * math.sin(i / 18):.1f}")
    return (f'<div class="tele hide" id="{tid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div class="tl">{title}</div>'
            f'<svg id="{tid}-wave" style="position:absolute;left:0;top:0;width:{length}px;height:{h}px" viewBox="0 0 {length} {h}">'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round"/></svg></div>')


# ------------------------------------------------------------------ docs
IRIS_JS = r"""
// Story -> X-Ray: the blueprint layer opens as a circle from screen point (cx, cy)
const iris = (sel, t, d, cx, cy) => tl.fromTo(sel, { clipPath: "circle(0px at " + cx + "px " + cy + "px)" },
  { clipPath: "circle(1150px at " + cx + "px " + cy + "px)", duration: d, ease: "power2.in" }, t);
// Stopwatch: shows scene time (scaled) as mm:ss.cc
function stopwatch(sel, t0, t1, rate) {
  const e = document.querySelector(sel), o = { v: 0 };
  const f = (s) => { const m = Math.floor(s / 60), r = s - m * 60; return String(m).padStart(2, "0") + ":" + r.toFixed(2).padStart(5, "0"); };
  e.textContent = f(0);
  tl.fromTo(o, { v: 0 }, { v: (t1 - t0) * (rate || 1), duration: t1 - t0, ease: "none", onUpdate: () => e.textContent = f(o.v) }, t0);
}
"""


def dual_scene_doc(sid, css, paper_html, bp_html, hud, js, world_w=1920):
    """A scene with both worlds. The blueprint layer starts hidden (clip radius 0)."""
    return f"""<template>
  <style>{DUAL_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div class="layer paper" id="{sid}-a" data-layout-ignore>
      <div class="grid" id="{sid}-a-grid" data-layout-ignore></div>
      <div class="cam" id="{sid}-a-cam" style="width:{world_w}px" data-layout-allow-overflow>
{paper_html}
      </div>
    </div>
    <div class="layer bp" id="{sid}-b" style="clip-path:circle(0px at 960px 540px)" data-layout-ignore>
      <div class="grid" id="{sid}-b-grid" data-layout-ignore></div>
      <div class="cam" id="{sid}-b-cam" style="width:{world_w}px" data-layout-allow-overflow>
{bp_html}
      </div>
    </div>
{hud}
  </div>
  <script>
    (function () {{
      const SID = "{sid}";
      const PARALLAX = {PARALLAX};
{V2_JS}
{DOC_JS}
{IRIS_JS}
{HOODIE_RIG_JS}
{js}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""


def dual_root_doc(total, hosts, audio_html):
    """Root page for the dual-theme channel: paper-tone ground, soft vignette, stepped 4 % grain."""
    host_html = "\n".join(
        f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{s}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" '
        f'data-width="1920" data-height="1080"></div>' for sid, s, d in hosts)
    steps = int(total * 15)
    grain = GRAIN_SVG.replace("0 0 0 0 1  0 0 0 0 1  0 0 0 0 1", "0 0 0 0 0.45  0 0 0 0 0.42  0 0 0 0 0.38")
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {PAPER}; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: "Inter", sans-serif; color: {INK}; }}
      #vignette {{ position: absolute; inset: 0; pointer-events: none; z-index: 9;
        background: radial-gradient(ellipse 80% 75% at 50% 50%, rgba(24,26,31,0) 60%, rgba(24,26,31,0.22) 100%); }}
      #grain {{ position: absolute; left: -200px; top: -200px; width: 2320px; height: 1480px; opacity: 0.04;
        pointer-events: none; z-index: 10; background-image: url("{grain}"); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080">
{host_html}
      <div id="vignette" data-layout-ignore></div>
      <div id="grain" data-layout-ignore></div>
{audio_html}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const hop = (seed) => (p) => {{ const k = Math.floor(p * {steps}); const v = Math.sin(k * 12.9898 + seed) * 43758.5453; return v - Math.floor(v); }};
      tl.fromTo("#grain", {{ x: 0, y: 0 }}, {{ x: -190, duration: {total}, ease: hop(1.7) }}, 0);
      tl.fromTo("#grain", {{ y: 0 }}, {{ y: -190, duration: {total}, ease: hop(4.1), immediateRender: false }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


# ------------------------------------------------------------------ foley (earshot)
# Custom foley for this channel, made with earshot (github.com/Leonxlnx/earshot, MIT; every sound
# rendered by code, ours to use). Regenerate: cd tools/hf/foley && earshot make --spec spec.json -o .
# name -> (file, volume, file duration s, peak s). A cue at t starts the file at t - peak so the hit
# lands on the frame (earshot: "start it at t minus peak_s").
FOLEY_DIR = __import__("os").path.join(__import__("os").path.dirname(__file__), "foley")
FOLEY = {
    "step":      ("step.mp3", 0.30, 0.408, 0.12),       # step/wood
    "bump":      ("bump.mp3", 0.50, 0.360, 0.02),       # knock/table - a stubbed toe, a hit on wood
    "pill":      ("pill.mp3", 0.55, 0.096, 0.01),       # thump/appear - pill badge / card appears
    "click":     ("click.mp3", 0.32, 0.096, 0.00),      # tick/key - a word or callout highlighted
    "tick":      ("tick.mp3", 0.28, 0.288, 0.04),       # stopwatch/tick - HUD step / timer
    "whoosh":    ("whoosh.mp3", 0.32, 0.264, 0.08),     # flick/thin - quick move, signal travelling
    "zoom":      ("zoom.mp3", 0.40, 2.016, 0.55),       # whoosh/deep - Story -> X-Ray zoom
    "heartbeat": ("heartbeat.mp3", 0.45, 3.480, 2.73),  # heart/beat - lub-dub lub-dub
    "thud":      ("thud.mp3", 0.50, 0.240, 0.03),       # thump/door - red warning / failure
    "blip":      ("blip.mp3", 0.28, 0.192, 0.01),       # blip/soft - status pill change
}


def foley_tags(events, track=4):
    """events: [(t_hit_seconds, name)] -> <audio> clips from assets/foley/, peak placed on t_hit."""
    out, lane_end = [], {}
    for i, (t, name) in enumerate(sorted(events)):
        f, vol, dur, peak = FOLEY[name]
        start = max(0.0, round(t - peak, 3))
        lane = track
        while lane_end.get(lane, -1) > start:
            lane += 1
        lane_end[lane] = start + dur
        out.append(f'      <audio id="fx{i}" class="clip" src="assets/foley/{f}" data-start="{start}" '
                   f'data-duration="{dur}" data-track-index="{lane}" data-volume="{vol}"></audio>')
    return "\n".join(out)


def copy_foley(project_dir):
    import os, shutil
    os.makedirs(os.path.join(project_dir, "assets/foley"), exist_ok=True)
    for f, *_ in FOLEY.values():
        shutil.copy(os.path.join(FOLEY_DIR, f), os.path.join(project_dir, "assets/foley", f))
