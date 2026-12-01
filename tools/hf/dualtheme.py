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
# Box 240x380 like the editorial rig. Pivots: shoulders (94|146, 112), elbows +54,
# hips (108|132, 232), knees +62, feet ~y 356. Head centre (120, 54), r 46.


def _hoodie_faces(p):
    s = f'stroke="{INK}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    eyes = f'<circle cx="104" cy="52" r="5" fill="{INK}"/><circle cx="136" cy="52" r="5" fill="{INK}"/>'
    brows = f'<path d="M97 39 Q104 35 111 38" {s}/><path d="M129 38 Q136 35 143 39" {s}/>'
    spiral = lambda cx: (f'<path d="M{cx} 52 a2.5 2.5 0 1 1 2.5 2.5 a5 5 0 1 1 -5 -5 a7.5 7.5 0 1 1 7.5 7.5" '
                         f'stroke="{INK}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    wavy = f'<path d="M105 77 q3.75 -5 7.5 0 t7.5 0 t7.5 0 t7.5 0" {s}/>'
    f = {
        "neutral": eyes + brows + f'<path d="M107 70 Q120 80 133 70" {s}/>',
        "curious": eyes + f'<path d="M97 41 L111 41" {s}/><path d="M128 34 Q136 28 144 34" {s}/>'
                          f'<path d="M113 76 Q119 71 127 75" {s}/>',
        "shocked": f'<circle cx="104" cy="52" r="6" fill="{INK}"/><circle cx="136" cy="52" r="6" fill="{INK}"/>'
                   f'<path d="M96 33 Q103 27 111 31" {s}/><path d="M129 31 Q137 27 144 33" {s}/>'
                   f'<ellipse cx="120" cy="77" rx="8" ry="10" fill="{INK}"/><ellipse cx="120" cy="82" rx="4.5" ry="3.5" fill="{HOODIE}"/>',
        "sweating": eyes + f'<path d="M97 42 L111 36" {s}/><path d="M129 36 L143 42" {s}/>' + wavy +
                    f'<g id="{p}-drops"><path id="{p}-d1" d="M164 30 q-7 12 0 16 q7 -4 0 -16z" fill="{COOL}"/>'
                    f'<path id="{p}-d2" d="M78 44 q-6 10 0 13 q6 -3 0 -13z" fill="{COOL}"/></g>',
        "confident": eyes + f'<path d="M97 38 L111 43" {s}/><path d="M129 41 Q136 34 144 37" {s}/>'
                            f'<path d="M108 72 Q123 80 135 67" {s}/>',
        "dizzy": spiral(102) + spiral(134) + brows + wavy,
    }
    return "".join(f'<g id="{p}-f-{k}" opacity="{1 if k == "neutral" else 0}">{v}</g>' for k, v in f.items())


def hoodie_svg(pid, x, y, scale=1.0, world="paper", label=None):
    """The host at page position (x, y) = top-left of its 240x380 box. world: paper | blueprint
    (on blueprint the outline and limbs switch to off-white so he stays visible on navy)."""
    ink = INK if world == "paper" else LINE
    shadow = "rgba(24,26,31,0.14)" if world == "paper" else "rgba(241,245,249,0.10)"
    w, h = round(240 * scale, 1), round(380 * scale, 1)
    ol = f'stroke="{ink}" stroke-width="4.5" stroke-linejoin="round"'

    def arm(side, sx):
        sleeve = (f'<path d="M{sx} 112 V166" stroke="{ink}" stroke-width="23" stroke-linecap="round"/>'
                  f'<path d="M{sx} 112 V166" stroke="{HOODIE}" stroke-width="14" stroke-linecap="round"/>')
        fore = (f'<path d="M{sx} 166 V212" stroke="{ink}" stroke-width="23" stroke-linecap="round"/>'
                f'<path d="M{sx} 166 V210" stroke="{HOODIE}" stroke-width="14" stroke-linecap="round"/>'
                f'<ellipse cx="{sx}" cy="226" rx="11" ry="13" fill="{ink}"/>')
        return f'<g id="{pid}-a{side}">{sleeve}<g id="{pid}-e{side}">{fore}</g></g>'

    def leg(side, hx):
        ln = f'stroke="{ink}" stroke-width="9" stroke-linecap="round" fill="none"'
        return (f'<g id="{pid}-l{side}"><path d="M{hx} 232 V294" {ln}/><g id="{pid}-k{side}">'
                f'<path d="M{hx} 294 V350" {ln}/><ellipse cx="{hx + 7}" cy="355" rx="16" ry="8.5" fill="{ink}"/></g></g>')

    lab = ""
    if label:
        lab = (f'<div class="sm-label" id="{pid}-label" style="left:{x}px;top:{round(y + h + 6, 1)}px;'
               f'width:{w}px">{label}</div>')
    return f"""<svg class="sm" id="{pid}-svg" viewBox="0 0 240 380" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-allow-overflow>
  <ellipse cx="120" cy="361" rx="70" ry="11" fill="{shadow}"/>
  <g id="{pid}">
    {leg("A", 108)}{leg("B", 132)}
    <g id="{pid}-torso">
      <rect x="82" y="84" width="76" height="40" rx="20" fill="{HOODIE}" {ol}/>
      <path d="M92 102 Q120 94 148 102 L158 228 Q158 240 146 240 L94 240 Q82 240 82 228 Z" fill="{HOODIE}" {ol}/>
      <path d="M112 104 V136 M128 104 V136" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
      <path d="M109 136 L112 141 L115 136 M125 136 L128 141 L131 136" stroke="#FFFFFF" stroke-width="2.5" fill="none" stroke-linecap="round"/>
      {arm("A", 94)}{arm("B", 146)}
      <g id="{pid}-head"><circle cx="120" cy="54" r="46" fill="#FFFFFF" stroke="{ink}" stroke-width="5"/>{_hoodie_faces(pid)}</g>
    </g>
  </g>
</svg>{lab}"""


# Same rig API as the editorial host, with this figure's pivots
HOODIE_RIG_JS = (RIG_JS
                 .replace('aA: ["#" + p + "-aA", "120 122"]', 'aA: ["#" + p + "-aA", "94 112"]')
                 .replace('aB: ["#" + p + "-aB", "120 122"]', 'aB: ["#" + p + "-aB", "146 112"]')
                 .replace('eA: ["#" + p + "-eA", "120 178"]', 'eA: ["#" + p + "-eA", "94 166"]')
                 .replace('eB: ["#" + p + "-eB", "120 178"]', 'eB: ["#" + p + "-eB", "146 166"]')
                 .replace('lA: ["#" + p + "-lA", "120 228"]', 'lA: ["#" + p + "-lA", "108 232"]')
                 .replace('lB: ["#" + p + "-lB", "120 228"]', 'lB: ["#" + p + "-lB", "132 232"]')
                 .replace('kA: ["#" + p + "-kA", "120 292"]', 'kA: ["#" + p + "-kA", "108 294"]')
                 .replace('kB: ["#" + p + "-kB", "120 292"]', 'kB: ["#" + p + "-kB", "132 294"]')
                 .replace("aA: 8, aB: -8,", "aA: 6, aB: -6,").replace("lA: 9, lB: -9,", "lA: 3, lB: -3,"))
assert HOODIE_RIG_JS.count('"94 112"') == 1 and HOODIE_RIG_JS.count('"132 294"') == 1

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
