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
# Body and face style of branding/new-channel/character-sheet.jpg, built for animation:
#  - the six faces (and the head shade) are traced from the sheet by tools/hf/trace_host.py
#  - the body is clean vector drawn live by the rig: a sleeveless hoodie, and stick arms and legs, each ONE
#    rounded stroke (shoulder->elbow->wrist, hip->knee->foot) recomputed every frame from the joint angles,
#    so joints never crack.
# Box 240 x 380 (scale 1 = 380 px tall), feet at y ~362.
_HP = None


def _host_parts():
    global _HP
    if _HP is None:
        import os
        _HP = json.load(open(os.path.join(os.path.dirname(__file__), "host_parts.json")))
    return _HP


HEAD_C, HEAD_R = (120, 60), 53
GEOM = {"sA": [93, 130], "sB": [147, 130], "hA": [110, 246], "hB": [130, 246],
        "upper": 56, "fore": 50, "arm": 10, "thigh": 60, "shin": 56, "ol": 5, "leg": 11}
TORSO = "M101 108 Q90 112 89 138 L86 228 Q86 241 98 241 L142 241 Q154 241 154 228 L151 138 Q150 112 139 108 Z"
HOOD = "M89 127 Q79 98 101 88 L139 88 Q161 98 151 127 Q136 139 120 139 Q104 139 89 127 Z"


def hoodie_svg(pid, x, y, scale=1.0, world="paper", label=None):
    """The host at page position (x, y) = top-left of his 240x380 box (feet at y + 362*scale).
    world: paper | blueprint (outline and limbs switch to off-white on navy)."""
    P = _host_parts()
    hx, hy, hr = P["head"]
    ink = INK if world == "paper" else LINE
    shadow = "rgba(24,26,31,0.14)" if world == "paper" else "rgba(241,245,249,0.10)"
    w, h = round(240 * scale, 1), round(380 * scale, 1)
    G, o = GEOM, GEOM["ol"]
    k = HEAD_R / hr                                   # traced face space -> head
    ftf = f"translate({HEAD_C[0]} {HEAD_C[1]}) scale({k:.5f}) translate({-hx} {-hy})"
    faces = ""
    for name, f in P["faces"].items():
        parts = f'<path d="{f["ink"]}" fill="{INK}"/>'
        if "red" in f:
            parts += f'<path d="{f["red"]}" fill="{HOODIE}"/>'
        if "blue" in f:
            parts += f'<g id="{pid}-d1"><path d="{f["blue"]}" fill="{COOL}"/></g><g id="{pid}-d2"></g>'
        faces += f'<g id="{pid}-f-{name}" opacity="{1 if name == "neutral" else 0}">{parts}</g>'
    def arm(s):
        # no sleeves: a stick arm (same ink stroke as the legs) from the hoodie's shoulder, and a small mitten
        return (f'<g id="{pid}-arm{s}"><path id="{pid}-o{s}" fill="none" stroke="{ink}" stroke-width="{G["arm"]}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
                f'<g id="{pid}-h{s}"><ellipse cx="0" cy="8" rx="8.5" ry="10" fill="{ink}"/>'
                f'<ellipse cx="{-7.5 if s == "A" else 7.5}" cy="3" rx="3.8" ry="6" fill="{ink}" '
                f'transform="rotate({25 if s == "A" else -25} {-7.5 if s == "A" else 7.5} 3)"/></g></g>')
    leg = lambda s: (f'<path id="{pid}-g{s}" fill="none" stroke="{ink}" stroke-width="{G["leg"]}" stroke-linecap="round" stroke-linejoin="round"/>'
                     f'<ellipse id="{pid}-s{s}" cx="0" cy="0" rx="21" ry="11" fill="{ink}"/>')
    lab = ""
    if label:
        lab = (f'<div class="sm-label" id="{pid}-label" style="left:{x}px;top:{round(y + h + 6, 1)}px;'
               f'width:{w}px">{label}</div>')
    return f"""<svg class="sm" id="{pid}-svg" viewBox="0 0 240 380" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-allow-overflow>
  <ellipse cx="120" cy="364" rx="78" ry="10" fill="{shadow}"/>
  <g id="{pid}" data-world="{world}">
    {leg("A")}{leg("B")}
    <rect x="91" y="228" width="58" height="26" rx="8" fill="{ink}"/>
    <path d="{TORSO}" fill="{ink}" stroke="{ink}" stroke-width="{2 * o}" stroke-linejoin="round"/>
    <path d="{TORSO}" fill="{HOODIE}"/>
    {arm("A")}{arm("B")}
    <path d="{HOOD}" fill="{HOODIE}" stroke="{ink}" stroke-width="{o}" stroke-linejoin="round"/>
    <path d="M107 124 L120 139 L133 124" fill="none" stroke="{ink}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="111" cy="131" r="3.6" fill="{ink}"/><circle cx="129" cy="131" r="3.6" fill="{ink}"/>
    <path d="M111 132 V160 M129 132 V160" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round"/>
    <path d="M107.5 159 L111 167 L114.5 159 Z M125.5 159 L129 167 L132.5 159 Z" fill="#FFFFFF"/>
    <g id="{pid}-head">
      <circle cx="{HEAD_C[0]}" cy="{HEAD_C[1]}" r="{HEAD_R}" fill="#FFFFFF"/>
      <g transform="{ftf}"><path d="{P["layers"]["shade"]}" fill="{SHADE if world == "paper" else "#CBD5E1"}"/>{faces}</g>
      <circle cx="{HEAD_C[0]}" cy="{HEAD_C[1]}" r="{HEAD_R}" fill="none" stroke="{ink}" stroke-width="5.5"/>
    </g>
  </g>
</svg>{lab}"""


SHADE = "#E4E4E7"
HOODIE_RIG_JS = r"""
function rig(p) {
  const G = __GEOM__;
  const st = { aA: 20, eA: -8, aB: -20, eB: 8, lA: 2, kA: 0, lB: -2, kB: 0, lean: 0 };
  const el = (id) => document.getElementById(p + "-" + id);
  const root = el("svg").querySelector("#" + p);
  const dir = (a) => { const r = a * Math.PI / 180; return [-Math.sin(r), Math.cos(r)]; };
  const f1 = (v) => v.toFixed(1);
  function draw() {
    ["A", "B"].forEach((s) => {
      const sh = G["s" + s], a = st["a" + s], e = st["e" + s];
      const d1 = dir(a), d2 = dir(a + e);
      const elb = [sh[0] + G.upper * d1[0], sh[1] + G.upper * d1[1]];
      const wr = [elb[0] + G.fore * d2[0], elb[1] + G.fore * d2[1]];
      const P = (q) => f1(q[0]) + " " + f1(q[1]);
      el("o" + s).setAttribute("d", "M" + P(sh) + " L" + P(elb) + " L" + P(wr));
      el("h" + s).setAttribute("transform", "translate(" + f1(wr[0]) + " " + f1(wr[1]) + ") rotate(" + f1(a + e) + ")");
      const hp = G["h" + s], l = st["l" + s], k = st["k" + s];
      const t1 = dir(l), t2 = dir(l + k);
      const kn = [hp[0] + G.thigh * t1[0], hp[1] + G.thigh * t1[1]];
      const ft = [kn[0] + G.shin * t2[0], kn[1] + G.shin * t2[1]];
      el("g" + s).setAttribute("d", "M" + f1(hp[0]) + " " + f1(hp[1] - 6) + " L" + f1(kn[0]) + " " + f1(kn[1]) + " L" + f1(ft[0]) + " " + f1(ft[1]));
      const sa = (l + k) * 0.6;
      el("s" + s).setAttribute("transform", "translate(" + f1(ft[0]) + " " + f1(ft[1]) + ") rotate(" + f1(sa) + ") translate(" + (s === "A" ? -4 : 7) + " 3)");
    });
    root.setAttribute("transform", "rotate(" + f1(st.lean) + " 120 362)");
  }
  draw();
  const prev = { ...st, x: 0, y: 0 }, first = {};
  const rot = (k, v, t, d, e) => {
    const o = { v: prev[k] };
    tl.fromTo(o, { v: prev[k] }, { v, duration: d, ease: e, immediateRender: !first[k],
      onUpdate: () => { st[k] = o.v; draw(); } }, t);
    first[k] = true; prev[k] = v;
  };
  Object.keys(st).forEach((k) => rot(k, st[k], 0, 0.001, "none"));
  let face = "neutral";
  const api = {
    pose(t, q, d, e) {
      d = d === undefined ? 0.45 : d; e = e || "power3.out";
      ["A", "B"].forEach((s) => {
        if (q["a" + s]) {
          // guard: arms and hands never swing in across the body (the bunched-hands / crossed-lines look)
          // unless the pose asks for it with cross: true (e.g. grabbing a foot, pointing across)
          let [sa, se] = q["a" + s];
          if (!q.cross) {
            const sg = s === "A" ? 1 : -1;            // A swings out with +, B with -
            if (sa * sg < 3) sa = 3 * sg;
            if ((sa + se) * sg < 0) se = -sa;
          }
          rot("a" + s, sa, t, d, e); rot("e" + s, se, t, d, e);
        }
        if (q["l" + s]) { rot("l" + s, q["l" + s][0], t, d, e); rot("k" + s, q["l" + s][1], t, d, e); }
      });
      if (q.lean !== undefined) rot("lean", q.lean, t, d, e);
      ["x", "y"].forEach((k) => {
        if (q[k] === undefined) return;
        tl.fromTo("#" + p + "-svg", { [k]: prev[k] }, { [k]: q[k], duration: d, ease: e, immediateRender: !first[k] }, t);
        first[k] = true; prev[k] = q[k];
      });
      return api;
    },
    face(t, name) {
      if (name === face) return api;
      tl.fromTo("#" + p + "-f-" + face, { opacity: 1 }, { opacity: 0, duration: 0.08, ease: "none", immediateRender: false }, t);
      tl.fromTo("#" + p + "-f-" + name, { opacity: 0 }, { opacity: 1, duration: 0.08, ease: "none", immediateRender: false }, t);
      face = name; return api;
    },
    sweat(t0, t1) {
      for (let t = t0; t < t1 - 0.5; t += 0.7)
        tl.fromTo("#" + p + "-d1", { y: 0, opacity: 1 }, { y: 120, opacity: 0, duration: 0.6, ease: "power1.in", immediateRender: false }, t);
      return api;
    },
    shake(t, d, deg) {
      const n = Math.max(2, Math.round(d / 0.07)), base = prev.lean;
      for (let i = 0; i < n; i++) rot("lean", base + (i % 2 ? -deg : deg) * (1 - i / n), t + i * (d / n), d / n, "sine.inOut");
      rot("lean", base, t + d, 0.08, "sine.out");
      return api;
    },
  };
  return api;
}
""".replace("__GEOM__", json.dumps(GEOM))

# ------------------------------------------------------------------ CSS
DUAL_CSS = f"""
#root {{ position: absolute; inset: 0; font-family: "Inter", sans-serif; color: {INK}; overflow: hidden; }}
.layer {{ position: absolute; inset: 0; overflow: hidden; }}
.paper {{ background: {PAPER}; }}
.bp {{ background: {NAVY}; color: {LINE}; }}
.grid {{ position: absolute; left: -400px; top: -300px; width: 8000px; height: 2600px; }}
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
  { clipPath: "circle(" + IR + "px at " + cx + "px " + cy + "px)", duration: d, ease: "power2.in", immediateRender: false }, t);
// The world a scene opens in: startMode(sel, true) = X-Ray already open, false = Story (call once, first)
const startMode = (sel, open) => { const c = "px at " + SCREEN_W / 2 + "px " + SCREEN_H / 2 + "px)";
  return tl.fromTo(sel, { clipPath: "circle(" + (open ? IR : 0) + c }, { clipPath: "circle(" + (open ? IR : 0) + c, duration: 0.001 }, 0); };
// X-Ray -> Story: the blueprint layer closes back to a point
const irisClose = (sel, t, d, cx, cy) => tl.fromTo(sel, { clipPath: "circle(" + IR + "px at " + cx + "px " + cy + "px)" },
  { clipPath: "circle(0px at " + cx + "px " + cy + "px)", duration: d, ease: "power2.inOut", immediateRender: false }, t);
// Stopwatch: shows scene time (scaled) as mm:ss.cc
function stopwatch(sel, t0, t1, rate) {
  const e = document.querySelector(sel), o = { v: 0 };
  const f = (s) => { const m = Math.floor(s / 60), r = s - m * 60; return String(m).padStart(2, "0") + ":" + r.toFixed(2).padStart(5, "0"); };
  e.textContent = f(0);
  tl.fromTo(o, { v: 0 }, { v: (t1 - t0) * (rate || 1), duration: t1 - t0, ease: "none", onUpdate: () => e.textContent = f(o.v) }, t0);
}
"""


def dual_scene_doc(sid, css, paper_html, bp_html, hud, js, world_w=None, cues=None, w=1920, h=1080):
    """w x h: the frame (1920x1080 landscape, 1080x1920 for vertical Shorts)."""
    world_w = world_w or w
    """A scene with both worlds. The blueprint layer starts hidden (clip radius 0)."""
    return f"""<template>
  <style>{DUAL_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="{w}" data-height="{h}">
    <div class="layer paper" id="{sid}-a" data-layout-ignore>
      <div class="grid" id="{sid}-a-grid" data-layout-ignore></div>
      <div class="cam" id="{sid}-a-cam" style="width:{world_w}px;height:{h}px" data-layout-allow-overflow>
{paper_html}
      </div>
    </div>
    <div class="layer bp" id="{sid}-b" style="clip-path:circle(0px at {w // 2}px {h // 2}px)" data-layout-ignore>
      <div class="grid" id="{sid}-b-grid" data-layout-ignore></div>
      <div class="cam" id="{sid}-b-cam" style="width:{world_w}px;height:{h}px" data-layout-allow-overflow>
{bp_html}
      </div>
    </div>
{hud}
  </div>
  <script>
    (function () {{
      const SID = "{sid}";
      const SCREEN_W = {w}, SCREEN_H = {h}, IR = {1150 if w >= h else 2300};
      const T = {json.dumps(cues or {})};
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


def dual_root_doc(total, hosts, audio_html, w=1920, h=1080):
    """Root page for the dual-theme channel: paper-tone ground, soft vignette, stepped 4 % grain."""
    host_html = "\n".join(
        f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{s}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" '
        f'data-width="{w}" data-height="{h}"></div>' for sid, s, d in hosts)
    steps = int(total * 15)
    grain = GRAIN_SVG.replace("0 0 0 0 1  0 0 0 0 1  0 0 0 0 1", "0 0 0 0 0.45  0 0 0 0 0.42  0 0 0 0 0.38")
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; background: {PAPER}; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: "Inter", sans-serif; color: {INK}; }}
      #vignette {{ position: absolute; inset: 0; pointer-events: none; z-index: 9;
        background: radial-gradient(ellipse 80% 75% at 50% 50%, rgba(24,26,31,0) 60%, rgba(24,26,31,0.22) 100%); }}
      #grain {{ position: absolute; left: -200px; top: -200px; width: {w + 400}px; height: {h + 400}px; opacity: 0.04;
        pointer-events: none; z-index: 10; background-image: url("{grain}"); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{w}" data-height="{h}">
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
