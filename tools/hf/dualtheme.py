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
# The drawing from branding/new-channel/character-sheet.jpg, traced into rig parts by
# tools/hf/trace_host.py (-> host_parts.json). Coordinates are the 4x crop: 1040 x 2280.
# Faces are the sheet's six busts fitted to the head. Arms and legs sit behind the torso,
# so their tops slide under the hoodie when they swing.
_HP = None


def _host_parts():
    global _HP
    if _HP is None:
        import os
        _HP = json.load(open(os.path.join(os.path.dirname(__file__), "host_parts.json")))
    return _HP


HOST_W, HOST_H = 1040, 2280
# clip polygons (4x crop coordinates) and joint pivots
ARM_A = [(240, 785), (382, 990), (312, 1300), (297, 1340), (289, 1400), (292, 1665), (55, 1665), (55, 1420),
         (78, 1200), (150, 820)]
ARM_B = [(790, 780), (850, 880), (905, 1100), (928, 1400), (925, 1665), (733, 1665), (736, 1400), (720, 1340),
         (697, 1040)]
ELBOW_Y = 1180
PIV = {"aA": (270, 930), "aB": (765, 930), "eA": (220, 1180), "eB": (800, 1180),
       "lA": (418, 1440), "lB": (598, 1440), "kA": (418, 1760), "kB": (598, 1760), "lean": (500, 2180)}


def _poly(pts):
    return " ".join(f"{x},{y}" for x, y in pts)


def hoodie_svg(pid, x, y, scale=1.0, world="paper", label=None):
    """The host at page position (x, y) = top-left of his box; scale 1 = 380 px tall
    (box 173 x 380, feet at ~y + 363*scale). world: paper | blueprint (ink flips to off-white)."""
    P = _host_parts()
    L, F = P["layers"], P["faces"]
    hx, hy, hr = P["head"]
    ink = INK if world == "paper" else LINE
    shadow = "rgba(24,26,31,0.14)" if world == "paper" else "rgba(241,245,249,0.10)"
    k = 380 / HOST_H * scale
    w, h = round(HOST_W * k, 1), round(HOST_H * k, 1)
    big = (-400, -400, HOST_W + 800, HOST_H + 800)

    art = (f'<g id="{pid}-art"><path d="{L["orange"]}" fill="{HOODIE}"/>'
           f'<path d="{L["strings"]}" fill="#FFFFFF"/><path d="{L["ink"]}" fill="{ink}"/></g>')

    def layers(clip):
        return f'<g clip-path="url(#{pid}-{clip})"><use href="#{pid}-art"/></g>'

    clips = {
        "uA": f'<polygon points="{_poly([(240, 785), (382, 990), (338, ELBOW_Y + 20), (60, ELBOW_Y + 20), (150, 820)])}"/>',
        "fA": f'<polygon points="{_poly([(70, ELBOW_Y - 10), (344, ELBOW_Y - 10)] + [p for p in ARM_A if p[1] > ELBOW_Y])}"/>',
        "uB": f'<polygon points="{_poly([(790, 780), (850, 880), (912, ELBOW_Y + 20), (714, ELBOW_Y + 20), (697, 1040)])}"/>',
        "fB": f'<polygon points="{_poly([(712, ELBOW_Y - 10), (912, ELBOW_Y - 10)] + [p for p in ARM_B if p[1] > ELBOW_Y])}"/>',
        "tA": '<rect x="330" y="1400" width="178" height="370"/>', "sA": '<rect x="150" y="1750" width="358" height="480"/>',
        "tB": '<rect x="508" y="1400" width="182" height="370"/>', "sB": '<rect x="508" y="1750" width="362" height="480"/>',
    }
    defs = art + "".join(f'<clipPath id="{pid}-{n}">{c}</clipPath>' for n, c in clips.items())
    # torso: everything above the legs, minus the two arms (a mask, so the arms' hands are not kept)
    defs += (f'<mask id="{pid}-torso" maskUnits="userSpaceOnUse" x="-400" y="-400" width="1840" height="2700">'
             f'<rect x="-400" y="-400" width="1840" height="1845" fill="#fff"/>'
             f'<polygon points="{_poly(ARM_A)}" fill="#000"/><polygon points="{_poly(ARM_B)}" fill="#000"/></mask>')

    def joint(cx, cy, r, fill):
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'

    def arm(s):
        ex, ey = PIV["e" + s]
        return (f'<g id="{pid}-a{s}"><g id="{pid}-e{s}">{joint(ex, ey, 58, HOODIE)}{layers("f" + s)}</g>'
                f'{layers("u" + s)}</g>')

    def leg(s):
        kx, ky = PIV["k" + s]
        return f'<g id="{pid}-l{s}">{layers("t" + s)}<g id="{pid}-k{s}">{joint(kx, ky, 27, ink)}{layers("s" + s)}</g></g>'

    # torso side edges where the sleeves' inner lines were (seen when an arm swings away)
    edges = (f'<path d="M367 1000 L297 1300 L300 1340 L440 1340 L450 1000 Z M712 1050 L733 1340 L620 1340 L620 1050 Z" fill="{HOODIE}"/>'
             f'<path d="M367 960 L297 1300 L295 1340 M712 1000 L733 1340" stroke="{ink}" stroke-width="26" stroke-linecap="round" fill="none"/>')
    faces = ""
    for name, f in F.items():
        parts = f'<path d="{f["ink"]}" fill="{INK}"/>'
        if "red" in f:
            parts += f'<path d="{f["red"]}" fill="{HOODIE}"/>'
        if "blue" in f:
            parts += f'<g id="{pid}-d1"><path d="{f["blue"]}" fill="{COOL}"/></g><g id="{pid}-d2"></g>'
        faces += f'<g id="{pid}-f-{name}" opacity="{1 if name == "neutral" else 0}">{parts}</g>'
    head = (f'<g id="{pid}-head"><circle cx="{hx}" cy="{hy}" r="{hr + 4}" fill="#FFFFFF"/>'
            f'<path d="{L["shade"]}" fill="{SHADE if world == "paper" else "#CBD5E1"}"/>'
            f'<circle cx="{hx}" cy="{hy}" r="{hr + 14}" fill="none" stroke="{ink}" stroke-width="30"/>{faces}</g>')
    lab = ""
    if label:
        lab = (f'<div class="sm-label" id="{pid}-label" style="left:{x}px;top:{round(y + h + 6, 1)}px;'
               f'width:{w}px">{label}</div>')
    return f"""<svg class="sm" id="{pid}-svg" viewBox="0 0 {HOST_W} {HOST_H}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-allow-overflow>
  <defs>{defs}</defs>
  <ellipse cx="500" cy="2192" rx="350" ry="46" fill="{shadow}"/>
  <g id="{pid}">
    {leg("A")}{leg("B")}{arm("A")}{arm("B")}
    <g id="{pid}-torso">{edges}<g mask="url(#{pid}-torso)"><use href="#{pid}-art"/></g>{head}</g>
  </g>
</svg>{lab}"""


SHADE = "#E4E4E7"
_J = ",\n              ".join(f'{k}: ["#" + p + "-{k if k != "lean" else ""}", "{x} {y}"]'.replace('-", "', '", "')
                              for k, (x, y) in PIV.items())
HOODIE_RIG_JS = RIG_JS.replace(RIG_JS[RIG_JS.index("const J = {"):RIG_JS.index("};", RIG_JS.index("const J = {")) + 2],
                               "const J = { " + _J + " };")
HOODIE_RIG_JS = HOODIE_RIG_JS.replace("aA: 8, aB: -8, eA: 0, eB: 0, lA: 9, lB: -9,", "aA: 0, aB: 0, eA: 0, eB: 0, lA: 0, lB: 0,")
assert '"270 930"' in HOODIE_RIG_JS and '"500 2180"' in HOODIE_RIG_JS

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


# ------------------------------------------------------------------ foley (real recordings, Mixkit)
# Real recorded foley from Mixkit (Sound Effects Free License: free for commercial YouTube videos, no
# attribution; raw files must not be redistributed, so they are fetched, not committed). Fetch + trim +
# measure once per checkout:  python tools/hf/foley/fetch_mixkit.py  (-> tools/hf/foley/mixkit/foley.json)
# Each file is level-matched and its hit time measured; a cue at t starts the file at t - peak so the hit
# lands on the frame. Names: step1..3, bump, punch, pill, click, tick, whoosh, zoom, heartbeat, thud,
# alarm, signal.
FOLEY_DIR = __import__("os").path.join(__import__("os").path.dirname(__file__), "foley", "mixkit")
FOLEY_VOL = 0.9


def _foley():
    import os
    f = os.path.join(FOLEY_DIR, "foley.json")
    if not os.path.exists(f):
        raise SystemExit("Foley not fetched yet: run  python tools/hf/foley/fetch_mixkit.py")
    return json.load(open(f))


def foley_tags(events, track=4, vol=None):
    """events: [(t_hit_seconds, name) or (t, name, volume)] -> <audio> clips from assets/foley/."""
    F, out, lane_end = _foley(), [], {}
    for i, ev in enumerate(sorted(events)):
        t, name = ev[0], ev[1]
        v = ev[2] if len(ev) > 2 else (vol or FOLEY_VOL)
        m = F[name]
        start = max(0.0, round(t - m["peak"], 3))
        lane = track
        while lane_end.get(lane, -1) > start:
            lane += 1
        lane_end[lane] = start + m["dur"]
        out.append(f'      <audio id="fx{i}" class="clip" src="assets/foley/{m["file"]}" data-start="{start}" '
                   f'data-duration="{m["dur"]}" data-track-index="{lane}" data-volume="{v}"></audio>')
    return "\n".join(out)


def copy_foley(project_dir):
    import os, shutil
    os.makedirs(os.path.join(project_dir, "assets/foley"), exist_ok=True)
    for m in _foley().values():
        shutil.copy(os.path.join(FOLEY_DIR, m["file"]), os.path.join(project_dir, "assets/foley", m["file"]))
