"""Stack Economics v2 look: camera, depth & texture, money packets, SFX, root page.

Scene structure (inside a sub-composition):
  #<sid>-grid   parallax dot grid (moves at PARALLAX x the camera)
  #<sid>-cam    camera wrapper: everything in the "world" lives here; the world can be
                wider than one screen (x = 0, 1920, 3840 ... are screen-sized "stations")
Root page: ground, scenes, vignette, stepped film grain, voiceover + SFX <audio> clips.
"""
import json

PARALLAX = 0.35

V2_CSS = """
#root { position: absolute; inset: 0; font-family: "Inter", sans-serif; color: #ece8df; overflow: hidden; }
.grid { position: absolute; left: -400px; top: -300px; width: 8000px; height: 1700px;
        background-image: radial-gradient(circle, rgba(236, 232, 223, 0.08) 1.4px, transparent 1.6px);
        background-size: 40px 40px; }
.cam { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; }
.card { position: absolute; background: #17181b; border: 2px solid #2a2b2e; border-radius: 16px;
        box-shadow: 0 30px 60px rgba(0, 0, 0, 0.45), 0 4px 12px rgba(0, 0, 0, 0.35); }
.persp { position: absolute; perspective: 1400px; }
.h { position: absolute; font-size: 76px; font-weight: 900; line-height: 1.05; letter-spacing: -0.02em; }
.lbl { position: absolute; font-size: 32px; color: #77777b; white-space: nowrap; }
.lbl b { color: #ece8df; }
.tag { position: absolute; font-size: 28px; color: #77777b; }
.red { color: #e5484d; } .green { color: #4cc38a; }
.packet { position: absolute; left: 0; top: 0; padding: 8px 14px; border-radius: 8px; background: #4cc38a;
          color: #111214; font-weight: 900; font-size: 30px; white-space: nowrap;
          box-shadow: 0 0 26px 4px rgba(76, 195, 138, 0.45); }
.trail { position: absolute; left: 0; top: 0; width: 14px; height: 14px; border-radius: 50%; background: #4cc38a; }
.hide { opacity: 0; }
"""

V2_JS = r"""
const tl = gsap.timeline({ paused: true });
const Q = (s) => Array.from(document.querySelectorAll(s));
const INK = "#ece8df", GREY = "#77777b", RED = "#e5484d", GREEN = "#4cc38a";
const inn = (sel, t, gap) => tl.fromTo(sel, { opacity: 0, filter: "blur(6px)" },
  { opacity: 1, filter: "blur(0px)", duration: 0.15, ease: "power4.out", stagger: gap || 0 }, t);
const out = (sel, t) => tl.fromTo(sel, { opacity: 1, filter: "blur(0px)" },
  { opacity: 0, filter: "blur(6px)", duration: 0.18, ease: "power3.in", immediateRender: false }, t);
function val(init, paint) {
  const o = { v: init }; let prev = init, first = true; paint(init);
  return { to(t, v, d, ease) {
    tl.fromTo(o, { v: prev }, { v, duration: d, ease: ease || "power2.inOut", immediateRender: first,
      onUpdate: () => paint(o.v) }, t);
    prev = v; first = false; return this; } };
}
// Camera: one state {x, y, s} drives the world wrapper and the parallax grid together
function camera(sid, start) {
  const cam = document.getElementById(sid + "-cam"), grid = document.getElementById(sid + "-grid");
  const c = { x: start.x || 0, y: start.y || 0, s: start.s || 1 };
  let prev = { ...c }, first = true;
  const paint = () => {
    // the screen centre looks at world point (x + W/2, y + H/2), zoomed by s (W x H = 1920 x 1080 unless SCREEN_W/H set)
    const HW = (typeof SCREEN_W !== "undefined" ? SCREEN_W : 1920) / 2, HH = (typeof SCREEN_H !== "undefined" ? SCREEN_H : 1080) / 2;
    cam.style.transform = "translate(" + (HW - (c.x + HW) * c.s).toFixed(2) + "px," + (HH - (c.y + HH) * c.s).toFixed(2) + "px) scale(" + c.s.toFixed(4) + ")";
    grid.style.transform = "translate(" + (-c.x * PARALLAX).toFixed(2) + "px," + (-c.y * PARALLAX).toFixed(2) + "px)";
  };
  paint();
  return { to(t, q, d, ease) {   // q: {x, y, s}; x/y = world point at the screen's top-left
    const next = { x: q.x ?? prev.x, y: q.y ?? prev.y, s: q.s ?? prev.s };
    tl.fromTo(c, { ...prev }, { ...next, duration: d, ease: ease || "power2.inOut", immediateRender: first, onUpdate: paint }, t);
    prev = next; first = false; return this; } };
}
// A money packet (+ trailing dots) moving along any path function f(u) -> [x, y], u in [0, 1]
function packet(id, f, w, h) {   // w, h: the packet's own size (fixed, never measured per frame)
  const el = document.getElementById(id), tr = Q("." + id + "-tr");
  return val(0, (u) => {
    const [x, y] = f(u); el.style.transform = "translate(" + (x - w / 2).toFixed(1) + "px," + (y - h / 2).toFixed(1) + "px)";
    tr.forEach((d, i) => { const [tx, ty] = f(Math.max(0, u - (i + 1) * 0.012)); d.style.transform = "translate(" + (tx - 7).toFixed(1) + "px," + (ty - 7).toFixed(1) + "px)"; d.style.opacity = (0.55 - i * 0.12).toFixed(2); });
  });
}
"""


def scene_doc(sid, css, world_html, js, cues=None, world_w=1920):
    """A v2 sub-composition: parallax grid + camera world. `js` runs after V2_JS (+ any rigs)."""
    return f"""<template>
  <style>{V2_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div class="grid" id="{sid}-grid" data-layout-ignore></div>
    <div class="cam" id="{sid}-cam" style="width:{world_w}px" data-layout-allow-overflow>
{world_html}
    </div>
  </div>
  <script>
    (function () {{
      const T = {json.dumps(cues or {})};
      const PARALLAX = {PARALLAX};
{V2_JS}
{js}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""


# ------------------------------------------------------------------ SFX
SFX = {   # bundled Pixabay library (media-use skill): name -> (file, default volume)
    "click": ("click-soft.mp3", 0.30),
    "click2": ("click.mp3", 0.22),
    "thud": ("impact-bass-1.mp3", 0.28),
    "whoosh": ("whoosh-short.mp3", 0.30),
    "whoosh2": ("whoosh.mp3", 0.22),
    "pop": ("pop.mp3", 0.28),
    "ping": ("ping.mp3", 0.20),               # status pill change
    "zoom": ("whoosh-cinematic.mp3", 0.26),   # Story -> X-Ray zoom transition
    "tick": ("key-press.mp3", 0.14),          # HUD step / timer tick
}
SFX_SRC = "/home/user/YTPLEASEVIRAL/.claude/skills/media-use/audio/assets/sfx"


def _sfx_len(f):
    import json as _j, os as _o
    m = _j.load(open(_o.path.join(SFX_SRC, "manifest.json")))
    for k, v in (m.get("sounds", m) if isinstance(m, dict) else {}).items():
        if isinstance(v, dict) and _o.path.basename(v.get("file", "")) == f:
            return v["duration"]
    raise KeyError(f)


def sfx_tags(events, track=4):
    """events: [(t_seconds_global, name)] -> <audio> clips (each with an id, on one lane)."""
    out, lane_end = [], {}
    for i, (t, name) in enumerate(sorted(events)):
        f, vol = SFX[name]
        dur = _sfx_len(f)
        lane = track                     # lowest SFX lane free at time t (overlaps get the next lane)
        while lane_end.get(lane, -1) > t:
            lane += 1
        lane_end[lane] = t + dur
        out.append(f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{f}" data-start="{round(t, 3)}" '
                   f'data-duration="{dur}" data-track-index="{lane}" data-volume="{vol}"></audio>')
    return "\n".join(out)


def copy_sfx(project_dir):
    import os, shutil
    os.makedirs(os.path.join(project_dir, "assets/sfx"), exist_ok=True)
    for f, _ in SFX.values():
        shutil.copy(os.path.join(SFX_SRC, f), os.path.join(project_dir, "assets/sfx", f))


# ------------------------------------------------------------------ root page
GRAIN_SVG = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='400' height='400'>"
             "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='7' "
             "stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0'/></filter>"
             "<rect width='400' height='400' filter='url(%23n)'/></svg>")


def root_doc(total, hosts, audio_html):
    """hosts: [(sid, start, dur)]. Grain steps every 2 frames (film grain), vignette on top."""
    host_html = "\n".join(
        f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{s}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" '
        f'data-width="1920" data-height="1080"></div>' for sid, s, d in hosts)
    steps = int(total * 15)
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #111214; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: "Inter", sans-serif; color: #ece8df; }}
      #vignette {{ position: absolute; inset: 0; pointer-events: none; z-index: 9;
        background: radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%); }}
      #grain {{ position: absolute; left: -200px; top: -200px; width: 2320px; height: 1480px; opacity: 0.06;
        pointer-events: none; z-index: 10; background-image: url("{GRAIN_SVG}"); }}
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
      // Film grain: the noise plate jumps to a new offset every 2 frames (deterministic)
      const hop = (seed) => (p) => {{ const k = Math.floor(p * {steps}); const v = Math.sin(k * 12.9898 + seed) * 43758.5453; return v - Math.floor(v); }};
      tl.fromTo("#grain", {{ x: 0, y: 0 }}, {{ x: -190, duration: {total}, ease: hop(1.7) }}, 0);
      tl.fromTo("#grain", {{ y: 0 }}, {{ y: -190, duration: {total}, ease: hop(4.1), immediateRender: false }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


# ------------------------------------------------------------------ money-flow paths with arrowheads
def flow_svg(sid, paths, w=3840, h=1080):
    """paths: [(id, d, colour, label_or_None)]. Curved paths get an arrowhead at the end and one
    mid-path (marker-mid needs a vertex there: write d as two curve segments). Draw them with
    tl.fromTo(path, {strokeDashoffset: 1}, {strokeDashoffset: 0}) using pathLength="1"."""
    cols = sorted({c for _, _, c, _ in paths})
    defs = "".join(
        f'<marker id="{sid}-ah-{c.strip("#")}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" '
        f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>' for c in cols)
    body = "".join(
        f'<path id="{pid}" d="{d}" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="butt" pathLength="1" '
        f'stroke-dasharray="1" stroke-dashoffset="1" marker-mid="url(#{sid}-ah-{c.strip("#")})" '
        f'marker-end="url(#{sid}-ah-{c.strip("#")})"/>' for pid, d, c, _ in paths)
    return (f'<svg class="flows" viewBox="0 0 {w} {h}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;'
            f'overflow:visible" data-layout-allow-overflow><defs>{defs}</defs>{body}</svg>')


# ------------------------------------------------------------------ documentary components
DOC_CSS = """
.doc { position: absolute; background: #ece8df; color: #111214; border-radius: 10px; padding: 30px 38px 34px;
       box-shadow: 0 30px 60px rgba(0,0,0,0.5), 0 4px 12px rgba(0,0,0,0.35); font-size: 32px; line-height: 1.45; }
.doc .src { font-size: 28px; color: #5c5c60; font-weight: 700; margin-bottom: 14px; letter-spacing: 0.01em; }
.doc .src span { font-weight: 400; }
.doc p { margin: 0 0 10px; }
.hl { background-image: linear-gradient(rgba(250, 204, 21, 0.62), rgba(250, 204, 21, 0.62)); background-repeat: no-repeat;
      background-size: 0% 100%; -webkit-box-decoration-break: clone; box-decoration-break: clone; padding: 0 2px; color: inherit; }
.hl.r { background-image: linear-gradient(rgba(229, 72, 77, 0.45), rgba(229, 72, 77, 0.45)); }
.badge { position: absolute; height: 64px; padding: 0 26px; border-radius: 32px; background: #1a1b1e; border: 3px solid #3a3b3f;
         display: flex; align-items: center; font-size: 30px; font-weight: 800; white-space: nowrap; }
.badge i { width: 14px; height: 14px; border-radius: 50%; margin-right: 12px; display: inline-block; }
.big { position: absolute; font-size: 170px; font-weight: 900; line-height: 1; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }
.val { position: absolute; font-size: 52px; font-weight: 900; line-height: 1; white-space: nowrap; font-variant-numeric: tabular-nums; }
.bar { position: absolute; height: 110px; border-radius: 14px; clip-path: inset(0 100% 0 0 round 14px); }
.seg { position: absolute; top: 0; height: 110px; display: flex; align-items: center; padding-left: 22px; font-size: 30px;
       font-weight: 700; color: #111214; white-space: nowrap; overflow: hidden; }
.dash { position: absolute; width: 0; border-left: 3px dashed rgba(236, 232, 223, 0.45); }
.node { position: absolute; display: flex; align-items: center; justify-content: center; background: #1a1b1e;
        border: 3px solid #3a3b3f; border-radius: 10px; font-size: 32px; font-weight: 700; text-align: center; }
.cap { position: absolute; font-size: 44px; font-weight: 800; line-height: 1.2; }
.w { display: inline-block; }
"""

DOC_JS = r"""
const EDGE = "#3a3b3f", NOGLOW = "0 0 0 0 rgba(0,0,0,0)";
const GLOWS = { [INK]: "0 0 28px 2px rgba(236,232,223,0.22)", [RED]: "0 0 28px 2px rgba(229,72,77,0.32)", [GREEN]: "0 0 28px 2px rgba(76,195,138,0.32)" };
const hl = (sel, t, d) => tl.fromTo(sel, { backgroundSize: "0% 100%" }, { backgroundSize: "100% 100%", duration: d || 0.7, ease: "power2.inOut" }, t);
const glow = (sel, t, c) => tl.fromTo(sel, { borderColor: EDGE, boxShadow: NOGLOW }, { borderColor: c, boxShadow: GLOWS[c], duration: 0.2, ease: "none", immediateRender: false }, t);
const unglow = (sel, t, c) => tl.fromTo(sel, { borderColor: c, boxShadow: GLOWS[c] }, { borderColor: EDGE, boxShadow: NOGLOW, duration: 0.5, ease: "power2.out", immediateRender: false }, t);
const say = (sel, times) => Q(sel).forEach((el, i) => inn(el, times[Math.min(i, times.length - 1)]));
const fade = (sel, t, to, d) => tl.fromTo(sel, { opacity: 1 }, { opacity: to, duration: d || 0.4, ease: "power2.inOut", immediateRender: false }, t);
const tint = (sel, t, a, b, d) => tl.fromTo(sel, { color: a }, { color: b, duration: d || 0.3, immediateRender: false }, t);
// Horizontal bar of full width W revealed to w px; a value label rides the edge
function grow(barSel, W, labSel, fmt, perPx) {
  const b = document.querySelector(barSel), l = labSel ? document.querySelector(labSel) : null;
  return val(0, (w) => { b.style.clipPath = "inset(0 " + Math.max(0, W - w).toFixed(1) + "px 0 0 round 14px)";
    if (l) { l.style.transform = "translateX(" + w.toFixed(1) + "px)"; if (fmt) l.textContent = fmt(w * perPx); } });
}
// Vertical bar (bottom anchored, full height H) revealed to h px; label rides the top
function growUp(barSel, H, labSel, fmt, perPx) {
  const b = document.querySelector(barSel), l = labSel ? document.querySelector(labSel) : null;
  return val(0, (h) => { b.style.clipPath = "inset(" + Math.max(0, H - h).toFixed(1) + "px 0 0 0 round 12px)";
    if (l) { l.style.transform = "translateY(" + (-h).toFixed(1) + "px)"; if (fmt) l.textContent = fmt(h * perPx); } });
}
const counter = (el, fmt) => { const e = document.querySelector(el); return val(0, (v) => e.textContent = fmt(v)); };
// A packet riding an SVG path (world coordinates), with trailing dots
function pathPacket(pid, pathSel, w, h) {
  const p = document.querySelector(pathSel), L = p.getTotalLength();
  return packet(pid, (u) => { const q = p.getPointAtLength(Math.max(0, Math.min(1, u)) * L); return [q.x, q.y]; }, w, h);
}
// Draw a flow path on; it (and its arrowheads) stay invisible until it starts drawing
const draw = (sel, t, d) => {
  tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.12, ease: "none" }, t);
  tl.fromTo(sel, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d || 0.8, ease: "power2.inOut" }, t);
};
"""


def doc_card(cid, x, y, w, src, date, paras, hide=True):
    """A paper filing / press-release card. paras: list of strings; mark spans with
    [[text|id]] (yellow) or [[text|id|r]] (red). Returns HTML."""
    import re as _re

    def mk(m):
        txt, mid = m.group(1), m.group(2)
        red = " r" if m.group(3) else ""
        return f'<mark class="hl{red}" id="{mid}">{txt}</mark>'
    body = "".join(f"<p>{_re.sub(r'\[\[(.+?)\|([\w-]+)(?:\|(r))?\]\]', mk, p)}</p>" for p in paras)
    return (f'<div class="doc{" hide" if hide else ""}" id="{cid}" style="left:{x}px;top:{y}px;width:{w}px">'
            f'<div class="src">{src} <span>· {date}</span></div>{body}</div>')


def badge(bid, x, y, name, color, hide=True):
    return (f'<div class="badge{" hide" if hide else ""}" id="{bid}" style="left:{x}px;top:{y}px;border-color:{color}">'
            f'<i style="background:{color}"></i>{name}</div>')


def words_html(text, cls="w hide", color_idx=None):
    color_idx = color_idx or {}
    return " ".join(f'<span class="{cls}{(" " + color_idx[i]) if i in color_idx else ""}">{w}</span>'
                    for i, w in enumerate(text.split()))


def cam_plan(stations, dur, drift=0.03, pan=1.0):
    """stations: [(t, k)] - camera arrives at station k (world x = 1920*k) at time t (pan starts t).
    Between pans the camera drifts in slowly (micro-motion). Scene exit is a whip to the right."""
    js = ['const cam = camera(SID, { x: -380, y: 0, s: 1 });', 'cam.to(0, { x: 0 }, 0.55, "power3.out");']
    pts = [(0.55, 0)] + [(t, k) for t, k in stations]
    for i, (t, k) in enumerate(pts):
        if i > 0:
            js.append(f'cam.to({t:.3f}, {{ x: {1920 * k}, s: 1 }}, {pan}, "power2.inOut");')
            t = t + pan
        nxt = pts[i + 1][0] if i + 1 < len(pts) else dur - 0.5
        if nxt - t > 0.6:
            js.append(f'cam.to({t:.3f}, {{ s: {1 + drift} }}, {nxt - t:.3f}, "sine.inOut");')
    js.append(f'cam.to({dur - 0.5:.3f}, {{ x: {1920 * pts[-1][1] + 420}, s: {1 + drift} }}, 0.5, "power2.in");')
    return "\n".join(js)
