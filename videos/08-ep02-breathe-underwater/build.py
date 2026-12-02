#!/usr/bin/env python3
"""Episode 2 - What If You Could Breathe Underwater Forever?  (dual-theme channel)

python build.py  ->  compositions/s1..s9.html + index.html (voiceover + foley)
Every cue is a word Daniel says (assets/vo_words.json); re-running re-syncs everything.
Foley: python ../../tools/hf/foley/fetch_mixkit.py once per checkout (Mixkit + earshot fill).
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "hf"))
sys.path.insert(0, os.path.join(HERE, "..", "02-agents-cost"))
from dualtheme import (hoodie_svg, hud_html, leader, telemetry, dual_scene_doc, dual_root_doc, foley_tags,  # noqa
                       copy_foley, _foley, GEOM, INK, TAN, SLATE, LINE, NAVY, HOODIE, DANGER, SAFE, ENERGY, COOL)
from build_lib import Cues                                                                                      # noqa

VO = json.load(open(os.path.join(HERE, "assets/vo_words.json")))
WORDS, BEATS = VO["words"], VO["beats"]
LEAD, END_HOLD = 0.45, 3.2
starts = [0.0] + [round(b["start"] - LEAD, 3) for b in BEATS[1:]]
total = round(VO["duration"] + END_HOLD, 2)
ends = starts[1:] + [total]
FX = []                       # (global hit time, name[, vol])
FOLEY = _foley()
PAPER = "#F5F0E6"
COFFEE = "#7A4A2A"

# ------------------------------------------------------------------ shared CSS / JS
CSS = f"""
.pl {{ position: absolute; font-size: 36px; font-weight: 900; padding: 10px 26px 12px; border-radius: 40px; white-space: nowrap;
       letter-spacing: 0.01em; font-variant-numeric: tabular-nums; }}
.card {{ position: absolute; background: #FBF8F1; border: 4px solid {INK}; border-radius: 26px;
         box-shadow: 0 18px 40px rgba(24,26,31,0.16); }}
.ct {{ position: absolute; font-size: 34px; font-weight: 800; color: {INK}; white-space: nowrap; }}
.lab {{ position: absolute; font-size: 30px; font-weight: 800; letter-spacing: 0.05em; white-space: nowrap; }}
.big {{ position: absolute; font-size: 150px; font-weight: 900; line-height: 1; letter-spacing: -0.03em;
        font-variant-numeric: tabular-nums; white-space: nowrap; }}
.src {{ position: absolute; z-index: 5; left: 70px; top: 1020px; font-size: 28px; color: #64748B; font-weight: 600; white-space: nowrap; }}
.dot {{ position: absolute; left: 0; top: 0; width: 14px; height: 14px; border-radius: 50%; }}
.amber {{ background: {ENERGY}; box-shadow: 0 0 14px 3px rgba(245,158,11,0.55); }}
.black {{ position: absolute; inset: 0; background: #08090B; }}
"""

EP_JS = r"""
const pop = (sel, t, from) => { inn(sel, t);
  tl.fromTo(sel, { scale: from || 0.6 }, { scale: 1, duration: 0.4, ease: "back.out(2.6)", immediateRender: false }, t); };
const swap = (a, b, t) => { tl.fromTo(a, { opacity: 1 }, { opacity: 0, duration: 0.1, immediateRender: false }, t); pop(b, t, 0.75); };
const show = (sel, t, d) => tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: d || 0.3, ease: "power2.out" }, t);
const hide = (sel, t, d) => tl.fromTo(sel, { opacity: 1 }, { opacity: 0, duration: d || 0.3, ease: "power2.in", immediateRender: false }, t);
const hudTo = (t, col) => tl.fromTo(["#hud-step", "#hud-watch"], { color: col === "#F1F5F9" ? "#181A1F" : "#F1F5F9" },
  { color: col, duration: 0.3, immediateRender: false }, t);
function watchFmt(s) { const m = Math.floor(s / 60), r = s - m * 60; return String(m).padStart(2, "0") + ":" + r.toFixed(2).padStart(5, "0"); }
function hudWatch(segs) {          // segs: [[t, value, dur]] tweened in order (value in seconds)
  const e = document.getElementById("hud-time");
  const w = val(segs[0][1], (v) => e.textContent = watchFmt(Math.max(0, v)));
  segs.slice(1).forEach(([t, v, d]) => w.to(t, v, d, "none"));
}
// a word-by-word line: each .w child of sel appears at its spoken time
const sayLine = (sel, times) => Q(sel + " .w").forEach((el, i) => inn(el, times[Math.min(i, times.length - 1)]));
// a dot that rides a path between u0 and u1 (0..1), looping n times, then holds (frozen)
function rideLoop(id, pathSel, t0, t1, period, phase) {
  const p = document.querySelector(pathSel), L = p.getTotalLength(), el = document.getElementById(id);
  const o = { u: phase };
  const paint = () => { const u = o.u % 1, q = p.getPointAtLength(u * L); el.style.transform = "translate(" + (q.x - 7).toFixed(1) + "px," + (q.y - 7).toFixed(1) + "px)"; };
  paint();
  const n = (t1 - t0) / period;
  tl.fromTo(o, { u: phase }, { u: phase + n, duration: t1 - t0, ease: "none", immediateRender: false, onUpdate: paint }, t0);
}
"""


class Scene:
    def __init__(self, n):
        self.n, self.sid = n, f"s{n}"
        self.t0, self.dur = starts[n - 1], round(ends[n - 1] - starts[n - 1], 3)
        self.c = Cues(WORDS, n, self.t0)
        self.T = {}

    def fx(self, t, name, vol=None):
        """foley whose hit lands at scene time t"""
        if 0 <= t < self.dur + 0.5:
            FX.append((round(self.t0 + t, 3), name) + ((vol,) if vol else ()))

    def bed(self, t_start, name, vol=None):
        """foley that STARTS at scene time t_start (ambiences, drones)"""
        self.fx(t_start + FOLEY[name]["peak"], name, vol)

    def cue(self, **kw):
        for k, v in kw.items():
            self.T[k] = self.c(*v) if isinstance(v, tuple) else self.c(v)

    def write(self, paper, bp, hud, js, css=""):
        doc = dual_scene_doc(self.sid, CSS + css, paper, bp, hud, EP_JS + js, cues=self.T)
        open(os.path.join(HERE, f"compositions/{self.sid}.html"), "w").write(doc)


def words(text, cls="w hide", colors=None):
    colors = colors or {}
    return " ".join(f'<span class="{cls}"{(" style=" + chr(34) + "color:" + colors[i] + chr(34)) if i in colors else ""}>{w}</span>'
                    for i, w in enumerate(text.split()))


def pill(pid, x, y, text, bg, fg="#FFFFFF", size=36, hide=True):
    return (f'<div class="pl{" hide" if hide else ""}" id="{pid}" style="left:{x}px;top:{y}px;background:{bg};color:{fg};'
            f'font-size:{size}px" data-layout-allow-overlap>{text}</div>')


def status(pid, text, col, hide=True):
    fg = INK if col in (SAFE, ENERGY) else "#FFFFFF"
    return (f'<div class="hud status{" hide" if hide else ""}" id="{pid}" style="right:70px;top:130px;background:{col};'
            f'color:{fg}" data-layout-allow-overlap>{text}</div>')


def step2(pid, text, col=INK, hide=True):
    return (f'<div class="hud hpill{" hide" if hide else ""}" id="{pid}" style="left:70px;top:58px;color:{col}" '
            f'data-layout-allow-overlap>{text}</div>')


def src(text, sid):
    return f'<div class="src" id="{sid}-src">{text}</div>'


def wrist(side, a, e, x, y, s):
    """page position of a host's wrist for a held pose (matches HOODIE_RIG_JS geometry)"""
    d = lambda ang: (-math.sin(math.radians(ang)), math.cos(math.radians(ang)))
    sh = GEOM["s" + side]
    d1, d2 = d(a), d(a + e)
    lx = sh[0] + GEOM["upper"] * d1[0] + GEOM["fore"] * d2[0]
    ly = sh[1] + GEOM["upper"] * d1[1] + GEOM["fore"] * d2[1]
    return x + lx * s, y + ly * s


def stopwatch_svg(wid, x, y, size, hide=False):
    return f"""<svg id="{wid}" class="{'hide' if hide else ''}" viewBox="0 0 120 140" style="position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size * 140 / 120}px;overflow:visible">
  <rect x="50" y="4" width="20" height="16" rx="4" fill="{DANGER}" stroke="{INK}" stroke-width="5"/>
  <rect x="54" y="18" width="12" height="10" fill="{INK}"/>
  <path d="M96 34 L106 24" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
  <circle cx="60" cy="82" r="50" fill="#FBF8F1" stroke="{INK}" stroke-width="7"/>
  <circle cx="60" cy="82" r="38" fill="none" stroke="{TAN}" stroke-width="4"/>
  <g id="{wid}-hand"><path d="M60 82 V52" stroke="{DANGER}" stroke-width="6" stroke-linecap="round"/></g>
  <circle cx="60" cy="82" r="6" fill="{INK}"/>
</svg>"""


def mug_svg(mid, x, y, size, hide=False, tilt=0):
    return f"""<svg id="{mid}" class="{'hide' if hide else ''}" viewBox="0 0 80 80" style="position:absolute;left:{x}px;top:{y}px;width:{size}px;height:{size}px;overflow:visible">
  <g transform="rotate({tilt} 40 40)"><path d="M60 30 Q78 30 76 46 Q74 60 58 58" fill="none" stroke="{INK}" stroke-width="6"/>
  <path d="M14 18 H62 L58 70 Q57 76 50 76 H26 Q19 76 18 70 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
  <path d="M18 26 H58" stroke="{COFFEE}" stroke-width="8"/></g>
</svg>"""


def room(scale=1.0, dx=0):
    """the bedroom: window, wall clock, desk (muted tan/slate props)"""
    return f"""
      <div class="prop" style="left:{120 + dx}px;top:150px;width:1700px;height:760px;border-radius:340px;opacity:0.40"></div>
      <div class="prop" style="left:{520 + dx}px;top:170px;width:330px;height:300px;border-radius:8px"></div>
      {"".join(f'<div class="prop" style="left:{536 + dx + ox}px;top:{186 + oy}px;width:141px;height:126px;background:#F5F0E6;border-radius:4px"></div>' for ox in (0, 157) for oy in (0, 142))}
      <svg id="bird" style="position:absolute;left:0;top:0;width:60px;height:30px;overflow:visible" viewBox="0 0 60 30">
        <path id="bird-w" d="M2 20 Q16 2 30 18 Q44 2 58 20" fill="none" stroke="{SLATE}" stroke-width="6" stroke-linecap="round"/></svg>
      <svg style="position:absolute;left:{170 + dx}px;top:200px;width:220px;height:220px;overflow:visible" viewBox="0 0 220 220">
        <circle cx="110" cy="110" r="96" fill="#EDE6D8" stroke="{TAN}" stroke-width="14"/>
        {"".join(f'<path d="M{110 + 78 * math.sin(math.radians(a)):.1f} {110 - 78 * math.cos(math.radians(a)):.1f} L{110 + 88 * math.sin(math.radians(a)):.1f} {110 - 88 * math.cos(math.radians(a)):.1f}" stroke="{SLATE}" stroke-width="5" stroke-linecap="round"/>' for a in range(0, 360, 30))}
        <path d="M110 110 L110 62" stroke="{SLATE}" stroke-width="9" stroke-linecap="round"/>
        <path d="M110 110 L146 110" stroke="{SLATE}" stroke-width="9" stroke-linecap="round"/>
        <g id="sec"><path d="M110 122 L110 34" stroke="{DANGER}" stroke-width="4" stroke-linecap="round"/></g>
        <circle cx="110" cy="110" r="8" fill="{SLATE}"/></svg>
      <div class="prop" style="left:{1240 + dx}px;top:640px;width:560px;height:30px;border-radius:6px;background:#D9CDB6"></div>
      <div class="prop" style="left:{1270 + dx}px;top:670px;width:30px;height:216px;background:#D9CDB6"></div>
      <div class="prop" style="left:{1740 + dx}px;top:670px;width:30px;height:216px;background:#D9CDB6"></div>
      <div class="prop" style="left:{1520 + dx}px;top:500px;width:16px;height:140px;background:#D9CDB6"></div>
      <div class="prop" style="left:{1460 + dx}px;top:470px;width:140px;height:50px;border-radius:70px 70px 8px 8px;background:#D9CDB6"></div>
"""


HOST_S = 1.6
HOST_Y = round(880 - 362 * HOST_S)


# ================================================================== Episode 2 scenes
SURF = 560                   # water surface (story world y)
WATER = "rgba(56,189,248,0.16)"
CLOCK_JS = r"""
// elapsed underwater clock, H:MM:SS (value in seconds), tweened between milestones
function clock(segs) {
  const e = document.getElementById("hud-time");
  const f = (s) => { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
    return h + ":" + String(m).padStart(2, "0") + ":" + String(r).padStart(2, "0"); };
  const w = val(segs[0][1], (v) => e.textContent = f(v));
  segs.slice(1).forEach(([t, v, d]) => w.to(t, v, d, "power1.inOut"));
}
// seabed life: seaweed sway, fish cross, bubble columns rise (t0..t1)
function seaLife(p, t0, t1) {
  for (let i = 0; i < 6; i++) for (let t = t0 + i * 0.3; t < t1 - 1.2; t += 2.4)
    tl.fromTo("#" + p + "sw" + i, { rotation: -6, transformOrigin: "50% 100%" }, { rotation: 6, duration: 1.2, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
  [0, 1].forEach((i) => tl.fromTo("#" + p + "fish" + i, { x: 0 }, { x: -2300 + i * 200, duration: (t1 - t0) * (i ? 0.8 : 1.0), ease: "none" }, t0));
  for (let i = 0; i < 8; i++) for (let t = t0 + i * 0.55; t < t1 - 3; t += 4.4)
    tl.fromTo("#" + p + "bc" + i, { y: 0, opacity: 0.8 }, { y: -700, opacity: 0, duration: 3.0, ease: "none", immediateRender: false }, t);
}
// drifting water particles (x-ray), frame 0 on
function driftAnim(p, n, t0, t1) {
  for (let i = 0; i < n; i++) { const a = 10 + (i % 4) * 5, per = 1.6 + (i % 3) * 0.5;
    for (let t = t0 + (i % 5) * 0.3; t < t1 - per * 2; t += per * 2)
      tl.fromTo("#" + p + i, { x: -a, y: a / 2 }, { x: a, y: -a / 2, duration: per, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t); }
}
const cal = (id, t) => { tl.fromTo("#" + id + "-dot", { opacity: 0 }, { opacity: 1, duration: 0.15 }, t);
  tl.fromTo("#" + id + "-ln", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t); inn("#" + id, t + 0.3); };
// bubbles rising in a loop from (x, y)
function bubbles(prefix, n, t0, t1, rise) {
  for (let i = 0; i < n; i++) for (let t = t0 + i * 0.35; t < t1 - 1.2; t += n * 0.35)
    tl.fromTo("#" + prefix + i, { y: 0, opacity: 0.9, x: 0 }, { y: -rise, x: (i % 2 ? 14 : -14), opacity: 0, duration: 1.2, ease: "power1.out", immediateRender: false }, t);
}
"""
EP2_JS = EP_JS + CLOCK_JS


def water(top=SURF, h=1700, wid="sea"):
    return (f'<div id="{wid}" style="position:absolute;left:-200px;top:{top}px;width:2320px;height:{h}px;background:{WATER};pointer-events:none"></div>'
            f'<svg style="position:absolute;left:-200px;top:{top - 14}px;width:2320px;height:30px;overflow:visible" viewBox="0 0 2320 30">'
            f'<path id="{wid}-w" d="{" ".join(("M" if i == 0 else "L") + f"{i} {15 + 8 * math.sin(i / 60):.1f}" for i in range(0, 2321, 20))}" fill="none" stroke="{COOL}" stroke-width="4"/></svg>')


def bubble_html(prefix, n, x, y, r=9):
    return "".join(f'<div id="{prefix}{i}" style="position:absolute;left:{x + (i % 3) * 14 - 14}px;top:{y}px;width:{r + (i % 2) * 5}px;height:{r + (i % 2) * 5}px;'
                   f'border-radius:50%;border:3px solid {COOL};opacity:0"></div>' for i in range(n))


def gills(gid, x, y, s, hide=True):
    """three gill slits on the side of the neck (page coords of the host box top-left x, y, scale s)"""
    gx, gy = x + 86 * s, y + 92 * s
    return (f'<svg id="{gid}" class="{"hide" if hide else ""}" style="position:absolute;left:{gx}px;top:{gy}px;width:{40 * s}px;height:{40 * s}px;overflow:visible" viewBox="0 0 40 40">'
            + "".join(f'<path d="M{6 + k * 9} 6 Q{1 + k * 9} 20 {6 + k * 9} 34" fill="none" stroke="{DANGER}" stroke-width="3.5" stroke-linecap="round"/>' for k in range(3))
            + "</svg>")


def mask_svg(mid, x, y, s, hide=True):
    """snorkel mask over the host's eyes (host box top-left x, y, scale s)"""
    return (f'<svg id="{mid}" class="{"hide" if hide else ""}" viewBox="0 0 240 380" style="position:absolute;left:{x}px;top:{y}px;width:{240 * s}px;height:{380 * s}px;overflow:visible">'
            f'<rect x="84" y="34" width="72" height="38" rx="16" fill="rgba(56,189,248,0.35)" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M72 50 H84 M156 50 H170" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M168 44 V-6 Q168 -18 156 -18" fill="none" stroke="{HOODIE}" stroke-width="9" stroke-linecap="round"/></svg>')


def bars(prefix, x, y, rows, title, wmax=520, h=56, gap=78, label_w=330, font=34):
    """comparison bars: rows = [(label, value_text, width_px, colour)] -> html (labels hidden, bars clip-revealed)"""
    out = f'<div class="cmp hide" id="{prefix}T" style="left:{x}px;top:{y}px;font-size:26px;color:{SLATE}">{title}</div>'
    for i, (lab, vt, w, col) in enumerate(rows):
        yy = y + 44 + i * gap
        out += (f'<div class="cmp hide" id="{prefix}L{i}" style="left:{x}px;top:{yy + 8}px;font-size:{font}px;color:{col if i else LINE}">{lab}</div>'
                f'<div class="cbar" id="{prefix}B{i}" style="left:{x + label_w}px;top:{yy}px;width:{w}px;height:{h}px;background:{col}"></div>'
                f'<div class="cmp hide" id="{prefix}V{i}" style="left:{x + label_w + w + 16}px;top:{yy + 8}px;font-size:{font}px;color:{col}">{vt}</div>')
    return out


def bars_js(prefix, rows, times):
    js = f'inn("#{prefix}T", {times[0] - 0.3:.3f});'
    for i, (_, _, w, _) in enumerate(rows):
        t = times[i]
        js += (f'inn("#{prefix}L{i}", {t - 0.2:.3f}); grow("#{prefix}B{i}", {w}).to({t:.3f}, {w}, 0.6, "power3.out");'
               f'inn("#{prefix}V{i}", {t + 0.45:.3f});')
    return js


def depth_ruler(rid, x, y0, y1, marks):
    """vertical depth ruler; marks = [(frac, text)]"""
    out = (f'<svg style="position:absolute;left:{x}px;top:{y0}px;width:60px;height:{y1 - y0}px;overflow:visible">'
           f'<path d="M30 0 V{y1 - y0}" stroke="{LINE}" stroke-width="3"/>'
           + "".join(f'<path d="M18 {f * (y1 - y0):.0f} H42" stroke="{LINE}" stroke-width="3"/>' for f, _ in marks) + "</svg>")
    out += "".join(f'<div class="lab hide" id="{rid}{i}" style="left:{x + 56}px;top:{y0 + f * (y1 - y0) - 18:.0f}px;color:{LINE};font-size:28px">{t}</div>'
                   for i, (f, t) in enumerate(marks))
    out += f'<div id="{rid}m" style="position:absolute;left:{x + 16}px;top:{y0 - 14}px;width:28px;height:28px;border-radius:50%;background:{DANGER}"></div>'
    return out


def pier():
    return f"""
      <div class="prop" style="left:-200px;top:{SURF - 50}px;width:900px;height:36px;border-radius:6px;background:#D9CDB6"></div>
      {"".join(f'<div class="prop" style="left:{x}px;top:{SURF - 14}px;width:30px;height:260px;background:#D9CDB6"></div>' for x in (60, 330, 600))}
      <div class="prop" style="left:1100px;top:190px;width:640px;height:300px;border-radius:150px;opacity:0.45"></div>
"""


def seabed(prefix, floor, x0=-200, x1=2120):
    """sand floor, rocks, swaying seaweed, two passing fish and bubble columns (muted props only)"""
    hills = " ".join(f"L{x} {floor + 18 * math.sin(x / 170):.0f}" for x in range(x0, x1 + 1, 40))
    out = (f'<svg style="position:absolute;left:0;top:0;width:10px;height:10px;overflow:visible">'
           f'<path d="M{x0} {floor} {hills} L{x1} {floor + 600} L{x0} {floor + 600} Z" fill="{TAN}"/>'
           f'<ellipse cx="{x0 + 520}" cy="{floor - 6}" rx="70" ry="34" fill="#D9CDB6"/><ellipse cx="{x0 + 1660}" cy="{floor - 4}" rx="90" ry="40" fill="#D9CDB6"/></svg>')
    for i, x in enumerate([x0 + 300, x0 + 380, x0 + 980, x0 + 1500, x0 + 1580, x0 + 1900]):
        h = 150 + (i % 3) * 50
        out += (f'<svg id="{prefix}sw{i}" style="position:absolute;left:{x}px;top:{floor - h}px;width:40px;height:{h}px;overflow:visible" viewBox="0 0 40 {h}">'
                f'<path d="M20 {h} Q4 {h * 0.7:.0f} 20 {h * 0.45:.0f} Q36 {h * 0.2:.0f} 20 0" fill="none" stroke="{SLATE}" stroke-width="9" stroke-linecap="round"/></svg>')
    for i, (y, sz) in enumerate([(floor - 330, 1.0), (floor - 520, 0.75)]):
        out += (f'<svg id="{prefix}fish{i}" viewBox="0 0 120 50" style="position:absolute;left:{x1 - 100}px;top:{y}px;width:{120 * sz}px;height:{50 * sz}px;overflow:visible">'
                f'<path d="M10 25 Q40 2 80 18 L110 6 L104 25 L110 44 L80 32 Q40 48 10 25 Z" fill="{SLATE}" opacity="0.7"/></svg>')
    for i in range(8):
        out += (f'<div id="{prefix}bc{i}" style="position:absolute;left:{x0 + 260 + i * 230}px;top:{floor - 40}px;width:{10 + i % 3 * 4}px;height:{10 + i % 3 * 4}px;'
                f'border-radius:50%;border:3px solid {COOL};opacity:0"></div>')
    return out


def drift(prefix, n=18, area=(420, 260, 1500, 980), seed=3):
    import random
    rnd = random.Random(seed)
    return "".join(f'<div id="{prefix}{i}" style="position:absolute;left:{rnd.uniform(area[0], area[2]):.0f}px;top:{rnd.uniform(area[1], area[3]):.0f}px;'
                   f'width:{8 + i % 3 * 3}px;height:{8 + i % 3 * 3}px;border-radius:50%;background:{COOL};opacity:0.35"></div>' for i in range(n))


def host_y(feet, s):
    return round(feet - 362 * s)


# ================================================================== 1 · The dive
def s1():
    sc = Scene(1); c = sc.c
    sc.cue(dive="dive off", sink="sink ten feet", inhale="you just inhale", choke="no choking", gills="brand-new pair",
           forever="breathe underwater forever", ships="sunken ships", reefs="coral reefs", house="build a house",
           ultimate="ultimate superpower", catch="except there is a catch", body="doesnt mean", emergency="medical emergency",
           three=("three hours",), lets="lets dive in", minute="minute by minute")
    T = sc.T
    s = 1.25
    hx, hy = 330, host_y(SURF - 50, s)
    jump_x, sink_y = 620, 560           # host travel: into the water, 'ten feet' under
    paper = pier() + seabed("sb", 1500) + f"""
      {hoodie_svg("you", hx, hy, s)}
      {gills("gil", hx + jump_x, hy + sink_y, s)}
      {bubble_html("bb", 6, hx + jump_x + 150 * s, hy + sink_y + 40 * s)}
      {water()}
      {pill("p-ship", 1180, 1240, "EXPLORE SUNKEN SHIPS", SLATE, size=40)}
      {pill("p-reef", 1180, 1320, "SWIM CORAL REEFS", SLATE, size=40)}
      {pill("p-house", 1180, 1400, "LIVE ON THE SEA FLOOR", SLATE, size=40)}
      <div class="hd hide" id="h1" style="left:130px;top:1250px;font-size:104px">GILLS WON'T</div>
      {pill("h1p", 124, 1370, "SAVE YOU", DANGER, size=80)}
      {pill("h1t", 560, 1376, "< 3 HOURS", INK, size=64)}
"""
    hud = (hud_html("DIVE IN", "GILLS: ACTIVE", SAFE) + status("st-phys", "PHYSICS: DISAGREES", DANGER) +
           f'<div class="tagi" style="right:70px;top:1020px;color:#475569">Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", false);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.0 });
      A.to(0, { s: 1.04, x: 20 }, T.dive, "sine.inOut")
       .to(T.dive + 0.6, { x: 0, y: 420, s: 1.0 }, 1.6, "power2.inOut")
       .to(T.dive + 2.2, { s: 1.04, x: 30, y: 440 }, T.lets - T.dive - 2.2, "sine.inOut")
       .to(T.lets, { x: 140, y: 160, s: 1.7 }, T.minute - T.lets + 1.0, "power2.inOut");
      clock([[0, 0], [T.dive + 1.0, 0, 0.01], [T.dive + 1.0, T.lets - T.dive, T.lets - T.dive - 1.0]]);
      seaLife("sb", 0, __DUR__);
      const Y = rig("you"); Y.face(0, "confident");
      Y.pose(0.3, { lA: [-18, 6], lB: [16, 12], aA: [20, -6], aB: [-12, -6] }, 0.4, "sine.inOut")
       .pose(0.7, { lA: [12, 10], lB: [-16, 4], aA: [10, -6], aB: [-20, -6] }, 0.4, "sine.inOut");
      // the dive: crouch, leap, arc into the water and sink
      Y.pose(T.dive - 0.5, { lA: [-30, 60], lB: [-30, 60], aA: [150, -10], aB: [-150, 10], lean: 8, y: 20 }, 0.35, "power2.out");
      Y.pose(T.dive - 0.15, { x: __JX__ * 0.5, y: -140, lA: [4, 0], lB: [-4, 0], lean: 40 }, 0.45, "power2.out");
      Y.pose(T.dive + 0.3, { x: __JX__, y: 140, lean: 160 }, 0.4, "power2.in");
      Y.pose(T.dive + 0.7, { y: __SY__, lean: 0, aA: [40, -20], aB: [-40, 20], lA: [10, 20], lB: [-10, 20] }, 1.6, "power2.out");
      for (let t = T.dive + 2.4; t < T.lets + 4; t += 1.6) {                                    // treading water
        Y.pose(t, { lA: [14, 30], lB: [-6, 10], aA: [50, -30], aB: [-30, 20], y: __SY__ - 10 }, 0.8, "sine.inOut");
        Y.pose(t + 0.8, { lA: [-6, 10], lB: [14, 30], aA: [30, -20], aB: [-50, 30], y: __SY__ + 10 }, 0.8, "sine.inOut"); }
      pop("#gil", T.gills, 0.5); Y.face(T.inhale, "neutral").face(T.choke, "confident");
      bubbles("bb", 6, T.inhale, T.catch, 220);
      pop("#p-ship", T.ships); pop("#p-reef", T.reefs); pop("#p-house", T.house);
      Y.pose(T.ultimate, { aA: [150, -20], aB: [-150, 20] }, 0.4, "back.out(2)").pose(T.ultimate + 1.2, { aA: [40, -20], aB: [-40, 20] }, 0.5);
      swap("#hud-status", "#st-phys", T.catch); Y.face(T.catch, "curious").face(T.body, "sweating").sweat(T.body, T.lets);
      hide("#p-ship, #p-reef, #p-house", T.body - 0.4, 0.3);
      inn("#h1", T.emergency); pop("#h1p", T.emergency + 0.6); pop("#h1t", T.three);
      hide("#h1, #h1p, #h1t", T.lets - 0.2, 0.3);
      Y.face(T.lets, "shocked");
    """.replace("__JX__", str(jump_x)).replace("__SY__", str(sink_y)).replace("__DUR__", str(sc.dur))
    sc.fx(0.42, "step1", 0.6); sc.fx(0.82, "step2", 0.6); sc.fx(T["dive"] - 0.4, "step3", 0.6)
    sc.fx(T["dive"] + 0.65, "splash_in"); sc.fx(T["dive"] + 1.0, "plop", 0.7); sc.bed(T["dive"] + 1.2, "under_hum", 0.5)
    sc.fx(T["inhale"] + 0.3, "bubbles"); sc.fx(T["gills"], "pill"); sc.fx(T["ships"], "click"); sc.fx(T["reefs"], "click")
    sc.fx(T["house"], "click"); sc.fx(T["catch"], "thud"); sc.fx(T["catch"] + 0.05, "alarm", 0.5); sc.fx(T["emergency"] + 0.6, "pill")
    sc.fx(T["three"], "pill"); sc.fx(T["lets"] + 0.4, "bubbles", 0.6)
    sc.write(paper, "", hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 2 · Trap 1: oxygen
def s2():
    sc = Scene(2); c = sc.c
    sc.cue(five="first five minutes", stairs="ten flights", why="heres why", packed="packed with oxygen", liter="every liter",
           sea="seawater", thirty="thirty times less", denser="eight hundred times", chest="pulling air", syrup="syrupy water",
           gallons="fifty gallons", bathtub="whole bathtub", fish="fish pull", brain="a human brain", twenty="twenty percent",
           marathon="running a marathon")
    T = sc.T
    s = 1.3
    hx, hy = 860, host_y(900, s)
    paper = seabed("sb", 980) + f"""
      {water(top=-400, h=2200)}
      {hoodie_svg("you", hx, hy, s)}
      {gills("gil", hx, hy, s, hide=False)}
      {bubble_html("bb", 6, hx + 150 * s, hy + 40 * s)}
      <div class="big hide" id="t5" style="left:130px;top:220px;font-size:120px">5 MIN</div>
      {pill("p-stairs", 124, 360, "BREATHING LIKE A SPRINT", DANGER, size=44)}
"""
    # X-Ray: one litre of air vs one litre of seawater
    import random
    rnd = random.Random(2)
    air = [(rnd.uniform(560, 860), rnd.uniform(380, 680)) for _ in range(70)]
    sea = [(rnd.uniform(1060, 1360), rnd.uniform(380, 680)) for _ in range(70)]
    o2_sea = [(1120, 460), (1300, 610)]
    bp = f"""
      <div class="hd hide" id="bh" style="left:130px;top:170px;font-size:76px;color:{LINE}">1 LITRE OF…</div>
      <div class="card" id="boxA" style="left:540px;top:360px;width:340px;height:340px;background:rgba(15,23,42,0.6);border:3px solid {LINE};opacity:0"></div>
      <div class="card" id="boxW" style="left:1040px;top:360px;width:340px;height:340px;background:rgba(56,189,248,0.10);border:3px solid {COOL};opacity:0"></div>
      <div class="lab hide" id="labA" style="left:540px;top:310px;color:{ENERGY}">AIR · 210 mL O₂</div>
      <div class="lab hide" id="labW" style="left:1040px;top:310px;color:{COOL}">SEAWATER · ~6 mL O₂</div>
      {"".join(f'<div class="dot amber hide" id="oa{i}" style="transform:translate({x - 7:.0f}px,{y - 7:.0f}px)"></div>' for i, (x, y) in enumerate(air))}
      {"".join(f'<div class="dot hide" id="ow{i}" style="background:{COOL};opacity:0.5;transform:translate({x - 7:.0f}px,{y - 7:.0f}px)"></div>' for i, (x, y) in enumerate(sea))}
      {"".join(f'<div class="dot amber hide" id="os{i}" style="transform:translate({x - 7}px,{y - 7}px)"></div>' for i, (x, y) in enumerate(o2_sea))}
      {pill("p30", 1420, 480, "30× LESS O₂", DANGER, size=48)}
      {pill("p800", 1420, 560, "800× DENSER", SLATE, size=48)}
      <svg id="tub" class="hide" viewBox="0 0 300 160" style="position:absolute;left:1060px;top:740px;width:300px;height:160px;overflow:visible">
        <path d="M10 40 H290 Q286 140 220 146 H80 Q14 140 10 40 Z" fill="none" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>
        <clipPath id="tubc"><path d="M10 40 H290 Q286 140 220 146 H80 Q14 140 10 40 Z"/></clipPath>
        <rect id="tubw" x="0" y="40" width="300" height="120" fill="{COOL}" opacity="0.55" clip-path="url(#tubc)" style="transform-origin:150px 146px"/></svg>
      <div class="lab hide" id="labTub" style="left:1060px;top:912px;color:{LINE};font-size:34px">~50 GAL EVERY MINUTE</div>
      <div class="lab hide" id="labTub2" style="left:1060px;top:962px;color:{SLATE};font-size:28px">Our estimate · depends on gill efficiency</div>
      {pill("pfish", 1420, 640, "FISH: COLD-BLOODED", SLATE, size=34)}
      {pill("pbrain", 1420, 712, "BRAIN: 20% OF ENERGY", HOODIE, size=34)}
      {bars("cb", 130, 760, [("AIR", "210 mL/L", 520, SAFE), ("WATER", "~6 mL/L · 30× LESS", 18, DANGER)], "OXYGEN PER LITRE", label_w=170)}
      {telemetry("tele", 1590, 850, 250, 120, "BREATH EFFORT", color=DANGER)}
"""
    hud = (hud_html("TRAP 1 / 4", "OXYGEN: 3%", DANGER) +
           src("O₂: air ≈ 210 mL/L, seawater (20 °C) ≈ 5–7 mL/L · water ≈ 800× denser · brain ≈ 20% of resting energy", "s2"))
    js = """
      startMode("#" + SID + "-b", false);
      clock([[0, 300]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.06 }); A.to(0, { s: 1.0 }, 1.0, "power2.out").to(1.0, { s: 1.04, x: 30 }, T.why, "sine.inOut");
      seaLife("sb", 0, T.why + 1);
      const Y = rig("you"); Y.face(0, "sweating").sweat(0.5, T.why);
      for (let t = 0.4; t < T.why; t += 0.9) Y.pose(t, { lean: 3, aA: [50, -40], aB: [-50, 40] }, 0.45, "sine.inOut").pose(t + 0.45, { lean: -2, aA: [30, -20], aB: [-30, 20] }, 0.45, "sine.inOut");
      bubbles("bb", 6, 0.3, T.why + 0.5, 240);
      pop("#t5", T.five); pop("#p-stairs", T.stairs);
      iris("#" + SID + "-b", T.why, 0.6, 960, 540); hudTo(T.why + 0.4, "#F1F5F9");
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.15 });
      B.to(T.why, { s: 1.0 }, 1.4, "power3.out").to(T.why + 1.4, { s: 1.03, x: 20 }, T.gallons - T.why - 1.4, "sine.inOut")
       .to(T.gallons, { x: -60, y: 120, s: 1.08 }, 1.2, "power2.inOut").to(T.fish, { x: 0, y: 40, s: 1.02 }, 1.2, "power2.inOut");
      inn("#bh", T.packed - 0.4);
      tl.fromTo("#boxA", { opacity: 0, rotationY: 20 }, { opacity: 1, rotationY: 0, duration: 0.5 }, T.packed); inn("#labA", T.liter);
      tl.fromTo("[id^=oa]", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.25, stagger: 0.01, immediateRender: false }, T.liter + 0.2);
      tl.fromTo("#boxW", { opacity: 0, rotationY: 20 }, { opacity: 1, rotationY: 0, duration: 0.5 }, T.sea); inn("#labW", T.sea + 0.3);
      tl.fromTo("[id^=ow]", { opacity: 0 }, { opacity: 0.5, duration: 0.25, stagger: 0.008, immediateRender: false }, T.sea + 0.3);
      tl.fromTo("[id^=os]", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1.3, duration: 0.3, immediateRender: false }, T.sea + 1.0);
      // the air dots zip, the water dots crawl (micro-motion)
      for (let i = 0; i < 70; i += 3) { for (let t = T.liter + 0.6; t < T.marathon; t += 0.5) tl.fromTo("#oa" + i, { x: 0 }, { x: 6, duration: 0.25, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t); }
      for (let i = 0; i < 70; i += 4) { for (let t = T.sea + 0.6; t < T.marathon; t += 1.6) tl.fromTo("#ow" + i, { y: 0 }, { y: 4, duration: 0.8, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t); }
      pop("#p30", T.thirty); pop("#p800", T.denser);
      __BARS__
      show("#tub", T.gallons - 0.2, 0.3); inn("#labTub", T.gallons + 0.3); inn("#labTub2", T.gallons + 0.8);
      for (let t = T.gallons; t < T.marathon + 4; t += 2.0) tl.fromTo("#tubw", { scaleY: 0 }, { scaleY: 1, duration: 1.8, ease: "power1.in", immediateRender: false }, t);
      hide("#bh", T.fish - 0.4); pop("#pfish", T.fish); pop("#pbrain", T.twenty);
      inn("#tele", T.syrup); tl.fromTo("#tele-wave", { x: 0 }, { x: -2060, duration: T.marathon + 5 - T.syrup, ease: "power2.in" }, T.syrup);
    """
    rows = [("AIR", "210 mL/L", 520, SAFE), ("WATER", "~6 mL/L · 30× LESS", 18, DANGER)]
    js = js.replace("__BARS__", bars_js("cb", rows, [T["thirty"] + 0.2, T["thirty"] + 1.0]))
    sc.fx(T["five"], "pill"); sc.fx(T["stairs"], "heart_fast", 0.6); sc.fx(T["why"] + 0.5, "zoom")
    sc.fx(T["liter"] + 0.2, "click"); sc.fx(T["sea"] + 0.3, "click"); sc.fx(T["thirty"], "pill"); sc.fx(T["thirty"] + 1.0, "thud", 0.5)
    sc.fx(T["denser"], "pill"); for_ = [T["syrup"] + k * 1.2 for k in range(4)]
    for t in for_:
        sc.fx(t, "bubbles", 0.6)
    sc.fx(T["gallons"], "water_rush", 0.7); sc.fx(T["bathtub"], "splash", 0.6); sc.fx(T["fish"], "click"); sc.fx(T["twenty"], "pill")
    for k in range(6):
        sc.fx(T["marathon"] + k * 0.45, "heartbeat", 0.45)
    sc.write(paper, bp, hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 3 · Trap 2: cold
def s3():
    sc = Scene(3); c = sc.c
    sc.cue(super_="superhuman gills", shiver="shivering", seventy="sunny", wait="wait", why="because water steals",
           land="on land", blanket="invisible blanket", under="underwater dense", furnace="onehundredwatt",
           lose="you lose heat", hour1="after one hour", numb="fingers go numb", hour2="after two hours", below="below ninetyfive",
           mild="mild hypothermia", slow="thoughts slow", stiff="muscles stiffen", arctic="icy arctic", beach="summer beach")
    T = sc.T
    hs, hx = 1.45, 1020
    hy = host_y(950, hs)
    cx, cy = hx + 120 * hs, hy + 190 * hs
    arrows = "".join(f'<svg class="wa" id="wa{i}" style="position:absolute;left:{x}px;top:{y}px;width:120px;height:40px;overflow:visible;opacity:0" viewBox="0 0 120 40">'
                     f'<path d="M{0 if d > 0 else 120} 20 H{100 if d > 0 else 20} M{88 if d > 0 else 32} 8 L{104 if d > 0 else 16} 20 L{88 if d > 0 else 32} 32" fill="none" stroke="{COOL}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
                     for i, (x, y, d) in enumerate([(cx - 330, cy - 120, 1), (cx - 330, cy + 40, 1), (cx - 330, cy + 200, 1), (cx + 210, cy - 120, -1), (cx + 210, cy + 40, -1), (cx + 210, cy + 200, -1)]))
    heat = "".join(f'<svg id="hw{i}" style="position:absolute;left:{cx + (-150 if i % 2 else 110)}px;top:{cy - 120 + i * 50}px;width:40px;height:90px;overflow:visible;opacity:0" viewBox="0 0 40 90">'
                   f'<path d="M20 85 Q4 68 20 50 Q36 32 20 14 Q8 4 20 0" fill="none" stroke="{DANGER}" stroke-width="5" stroke-linecap="round"/></svg>' for i in range(6))
    bp = drift("dp") + f"""
      <div id="halo" style="position:absolute;left:{hx - 40}px;top:{hy - 20}px;width:{240 * hs + 80}px;height:{380 * hs + 40}px;border-radius:50%;border:4px dashed {ENERGY};opacity:0"></div>
      {hoodie_svg("you3", hx, hy, hs, world="blueprint")}
      {arrows}{heat}
      <div class="hd hide" id="h3" style="left:130px;top:170px;font-size:76px;color:{LINE}">WATER STEALS HEAT</div>
      {pill("p25", 124, 270, "25× FASTER THAN AIR", COOL, INK, size=48)}
      <div class="lab hide" id="lblank" style="left:{hx - 60}px;top:{hy - 70}px;color:{ENERGY}">WARM AIR LAYER</div>
      <div class="lab hide" id="lw" style="left:{hx + 380}px;top:{hy + 200}px;color:{ENERGY};font-size:40px">≈100 W</div>
      <div class="card" id="ct" style="left:130px;top:380px;width:520px;height:230px;background:#13203A;border-color:{LINE};opacity:0"></div>
      <div class="lab" id="ctl" style="left:170px;top:400px;color:{SLATE};opacity:0">CORE TEMP</div>
      <div class="big" id="core" style="left:166px;top:450px;font-size:120px;color:{SAFE};opacity:0">98.6°F</div>
      {pill("m1", 130, 640, "1 HR · FINGERS NUMB", SLATE, size=38)}
      {pill("m2", 130, 716, "2 HRS · BELOW 95°F", DANGER, size=38)}
      {bars("cb", 130, 830, [("AIR HEAT LOSS", "1×", 30, SLATE), ("WATER HEAT LOSS", "25× FASTER", 380, COOL)], "HEAT LOSS", label_w=360, font=30)}
"""
    hud = (hud_html("TRAP 2 / 4", "OXYGEN: 3%", DANGER) + status("st-temp", "TEMP: 95°F → 89°F", DANGER) +
           src("Water conducts heat ≈ 25× faster than air · hypothermia < 95°F (35 °C) · timings illustrative", "s3"))
    js = """
      startMode("#" + SID + "-b", true); hudTo(0, "#F1F5F9");
      clock([[0, 300], [T.shiver, 1800, 2.0], [T.hour1, 3600, 1.0], [T.hour2, 7200, 1.2]]);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.06 });
      B.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.03, x: 20 }, T.beach - 1.0, "sine.inOut");
      driftAnim("dp", 18, 0, __DUR__);
      const Y = rig("you3"); Y.face(0, "confident");
      Y.face(T.shiver, "sweating").sweat(T.shiver, T.why);
      for (let t = T.shiver; t < T.wait - 0.2; t += 0.6) Y.shake(t, 0.5, 1.6);
      Y.face(T.wait, "curious");
      inn("#h3", T.why); pop("#p25", T.why + 1.4);
      tl.fromTo("#halo", { opacity: 0 }, { opacity: 0.9, duration: 0.4, immediateRender: false }, T.land); inn("#lblank", T.blanket);
      tl.fromTo("#halo", { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 0.85, duration: 0.6, immediateRender: false }, T.under);
      hide("#lblank", T.under, 0.3);
      for (let i = 0; i < 6; i++) { const d = i < 3 ? 1 : -1;
        for (let t = T.under + i * 0.15; t < T.beach + 3; t += 1.4) tl.fromTo("#wa" + i, { opacity: 0, x: -40 * d }, { opacity: 1, x: 20 * d, duration: 0.7, ease: "power2.out", immediateRender: false }, t); }
      for (let i = 0; i < 6; i++) for (let t = T.under + 0.3 + i * 0.2; t < T.beach + 3; t += 1.4)
        tl.fromTo("#hw" + i, { opacity: 1, x: 0, y: 0 }, { opacity: 0, x: (i % 2 ? -140 : 140), y: -60, duration: 1.2, ease: "power1.out", immediateRender: false }, t);
      pop("#lw", T.furnace);
      tl.fromTo("#ct", { opacity: 0, rotationX: 25 }, { opacity: 1, rotationX: 0, duration: 0.5 }, T.furnace + 0.6); show("#ctl", T.furnace + 0.7); show("#core", T.furnace + 0.8);
      const cv = val(98.6, (v) => document.getElementById("core").textContent = v.toFixed(1) + "°F");
      cv.to(T.hour1, 97.0, 1.5).to(T.below, 95.0, 1.2).to(T.slow, 92.0, 2.0).to(T.arctic, 89.0, 2.5);
      tl.fromTo("#core", { color: "#10B981" }, { color: "#38BDF8", duration: 0.5, immediateRender: false }, T.hour1);
      tl.fromTo("#core", { color: "#38BDF8" }, { color: "#EF4444", duration: 0.3, immediateRender: false }, T.below);
      pop("#m1", T.numb); pop("#m2", T.below); swap("#hud-status", "#st-temp", T.mild);
      Y.face(T.hour1, "sweating"); for (let t = T.hour2; t < T.beach + 3; t += 0.55) Y.shake(t, 0.45, 2.2);
      Y.pose(T.numb, { aA: [30, -60], aB: [-30, 60], lean: 2 }, 0.5);
      Y.pose(T.stiff, { aA: [14, -20], aB: [-14, 20], lA: [4, 0], lB: [-4, 0] }, 0.8);
      __BARS__
    """
    rows = [("AIR HEAT LOSS", "1×", 30, SLATE), ("WATER HEAT LOSS", "25× FASTER", 380, COOL)]
    js = js.replace("__BARS__", bars_js("cb", rows, [T["lose"], T["lose"] + 0.8]))
    sc.fx(T["shiver"], "chatter"); sc.fx(T["wait"], "click"); sc.fx(T["why"] + 0.3, "water_rush", 0.7); sc.fx(T["why"] + 1.4, "pill")
    sc.fx(T["land"], "click"); sc.fx(T["under"], "splash", 0.6); sc.fx(T["furnace"], "click"); sc.fx(T["lose"], "click"); sc.fx(T["lose"] + 0.8, "thud", 0.45)
    sc.fx(T["numb"], "pill"); sc.fx(T["below"], "alarm", 0.6); sc.fx(T["mild"], "thud", 0.5)
    for k in range(4):
        sc.fx(T["hour2"] + 0.4 + k * 1.6, "heartbeat", 0.45)
    sc.fx(T["hour2"] + 0.6, "chatter", 0.8)
    sc.write("", bp, hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 4 · Trap 3: pressure + blind eyes
def s4():
    sc = Scene(4); c = sc.c
    sc.cue(wetsuit="thick wetsuit", surface="at the surface", every33="every thirtythree", ft100="one hundred feet down",
           eardrum="your eardrums", sinus="your sinuses", nitrogen="dissolved nitrogen", narc="divers call this",
           martini="three strong", judge="your judgment", deeper="swim deeper", look="look around", barely="barely see",
           curved="human eyes", cornea="optical density", mask="without a dive mask", soup="blurry soup")
    T = sc.T
    hs, hx = 1.35, 560
    hy = host_y(960, hs)
    hcx = hx + 120 * hs
    inarrows = "".join(f'<svg class="pa" id="pa{i}" style="position:absolute;left:{x}px;top:{y}px;width:70px;height:70px;overflow:visible;opacity:0;transform:rotate({r}deg)" viewBox="0 0 70 70">'
                       f'<path d="M5 35 H52 M40 22 L58 35 L40 48" fill="none" stroke="{DANGER}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
                       for i, (x, y, r) in enumerate([(hcx - 210, hy + 40, 0), (hcx + 150, hy + 40, 180), (hcx - 220, hy + 230, 0),
                                                       (hcx + 160, hy + 230, 180), (hcx - 35, hy - 120, 90), (hcx - 200, hy + 380, -20), (hcx + 140, hy + 380, 200)]))
    lungs = (f'<svg id="lungs" style="position:absolute;left:{hcx - 70}px;top:{hy + 150 * hs - 10}px;width:140px;height:120px;overflow:visible" viewBox="0 0 140 120">'
             f'<path d="M64 10 Q20 6 14 60 Q10 110 60 108 Z M76 10 Q120 6 126 60 Q130 110 80 108 Z" fill="rgba(239,68,68,0.18)" stroke="{DANGER}" stroke-width="4"/></svg>')
    # split lens: air vs water focus
    def eye(x, y, label, focus_dx, col, eid):
        return (f'<svg id="{eid}" style="position:absolute;left:{x}px;top:{y}px;width:360px;height:220px;overflow:visible;opacity:0" viewBox="0 0 360 220">'
                f'<circle cx="230" cy="110" r="90" fill="none" stroke="{LINE}" stroke-width="3"/>'
                f'<path d="M150 50 Q128 110 150 170" fill="none" stroke="{LINE}" stroke-width="3"/>'
                f'<path d="M0 70 L150 70 L{316 + focus_dx} 110 M0 150 L150 150 L{316 + focus_dx} 110" fill="none" stroke="{ENERGY}" stroke-width="3"/>'
                f'<circle cx="{316 + focus_dx}" cy="110" r="{8 if focus_dx == 0 else 18}" fill="{col}" opacity="{1 if focus_dx == 0 else 0.6}"/>'
                f'<path d="M300 40 Q330 110 300 180" fill="none" stroke="{SAFE if focus_dx == 0 else DANGER}" stroke-width="5"/></svg>'
                f'<div class="lab hide" id="{eid}l" style="left:{x}px;top:{y + 226}px;color:{col}">{label}</div>')
    bp = drift("dp", area=(320, 220, 1000, 980)) + f"""
      {depth_ruler("dr", 140, 300, 900, [(0, "0 FT · 1 ATM"), (0.33, "33 FT · 2 ATM"), (0.66, "66 FT · 3 ATM"), (1.0, "100 FT · 4 ATM")])}
      {hoodie_svg("you4", hx, hy, hs, world="blueprint")}
      {lungs}{inarrows}
      {leader("k1", [(hcx + 55, hy + 70), (1020, 300), (1060, 300)], "1. EARDRUMS", 1070, 276)}
      {leader("k2", [(hcx + 20, hy + 40), (1020, 400), (1060, 400)], "2. SINUSES", 1070, 376)}
      {leader("k3", [(hcx + 40, hy + 220), (1020, 520), (1060, 520)], "3. LUNGS", 1070, 496)}
      {pill("pn", 1060, 620, "NITROGEN NARCOSIS", ENERGY, INK, size=44)}
      <div class="lab hide" id="pnm" style="left:1066px;top:700px;color:{LINE};font-size:34px">≈ 3 strong martinis at 100 ft</div>
      {eye(1030, 260, "IN AIR: SHARP FOCUS", 0, SAFE, "eyeA")}
      {eye(1030, 600, "UNDERWATER: FOCUS LOST", 90, DANGER, "eyeW")}
      {pill("psoup", 1440, 880, "BLURRY SOUP", DANGER, size=44)}
"""
    hud = (hud_html("TRAP 3 / 4", "TEMP: 95°F → 89°F", DANGER) + status("st-p", "PRESSURE: 4 ATM", DANGER) +
           src("+1 atm per 33 ft (10 m) seawater · cornea n ≈ 1.376 vs water 1.333 · 'martini rule' = diver's rule of thumb", "s4"))
    js = """
      startMode("#" + SID + "-b", true); hudTo(0, "#F1F5F9");
      clock([[0, 7200], [T.wetsuit, 7500, 2.0], [T.ft100, 7800, 1.5]]);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.06 });
      B.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.03 }, T.look - 1.0, "sine.inOut").to(T.look, { x: 40, s: 1.0 }, 1.2, "power2.inOut")
       .to(T.look + 1.2, { s: 1.03 }, T.soup - T.look, "sine.inOut");
      driftAnim("dp", 18, 0, __DUR__);
      const Y = rig("you4"); Y.face(0, "confident").pose(0, { aA: [30, -20], aB: [-30, 20] }, 0.001, "none");
      // descend: the ruler marker and a slow sink
      const mk = val(0, (v) => document.getElementById("drm").style.transform = "translateY(" + (v * 600).toFixed(1) + "px)");
      [0, 1, 2, 3].forEach((i) => inn("#dr" + i, [T.surface, T.every33, T.every33 + 1.5, T.ft100][i]));
      mk.to(T.every33, 0.33, 1.2).to(T.every33 + 1.5, 0.66, 1.2).to(T.ft100, 1.0, 1.5);
      Y.pose(T.surface, { y: 0 }, 0.01).pose(T.every33, { y: 30 }, 4, "sine.inOut");
      for (let i = 0; i < 7; i++) for (let t = T.ft100 + i * 0.1; t < T.narc; t += 1.0)
        tl.fromTo("#pa" + i, { opacity: 0, x: 0 }, { opacity: 1, x: 12, duration: 0.5, ease: "power2.in", immediateRender: false }, t);
      tl.fromTo("#lungs", { scale: 1 }, { scale: 0.72, duration: 2.0, ease: "power2.inOut", transformOrigin: "50% 50%" }, T.ft100);
      swap("#hud-status", "#st-p", T.ft100); Y.face(T.ft100, "shocked");
      cal("k1", T.eardrum); cal("k2", T.sinus); cal("k3", T.nitrogen);
      Y.face(T.narc, "dizzy"); pop("#pn", T.narc); inn("#pnm", T.martini);
      for (let t = T.judge; t < T.look; t += 0.8) Y.pose(t, { lean: (Math.round(t * 10) % 2) ? 6 : -6 }, 0.8, "sine.inOut");
      hide("#k1, #k2, #k3, #k1-ln, #k2-ln, #k3-ln, #k1-dot, #k2-dot, #k3-dot, #pn, #pnm", T.look - 0.4, 0.3);
      Y.pose(T.look, { lean: 0 }, 0.4).face(T.look, "curious");
      tl.fromTo("#eyeA", { opacity: 0 }, { opacity: 1, duration: 0.4 }, T.curved); inn("#eyeAl", T.curved + 0.3);
      tl.fromTo("#eyeW", { opacity: 0 }, { opacity: 1, duration: 0.4 }, T.cornea); inn("#eyeWl", T.cornea + 0.3);
      pop("#psoup", T.soup);
      tl.fromTo("#you4-svg", { filter: "blur(0px)" }, { filter: "blur(6px)", duration: 1.0, immediateRender: false }, T.soup);
    """
    sc.fx(T["wetsuit"], "click"); sc.fx(T["every33"], "bubbles", 0.6); sc.fx(T["ft100"], "rumble"); sc.fx(T["ft100"] + 0.1, "thud", 0.5)
    sc.fx(T["eardrum"], "click"); sc.fx(T["eardrum"] + 0.8, "bump", 0.5); sc.fx(T["sinus"], "click"); sc.fx(T["nitrogen"], "click")
    sc.fx(T["narc"], "dizzy", 0.8); sc.fx(T["curved"], "click"); sc.fx(T["cornea"], "click"); sc.fx(T["soup"], "pill")
    sc.write("", bp, hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 5 · Trap 4: skin + salt
def s5():
    sc = Scene(5); c = sc.c
    sc.cue(suppose="suppose you stay", skin="your own skin", wrinkly="fingers get wrinkly", harmless="thats harmless",
           h24="after twentyfour", maceration="maceration", swells="your skin swells", scrapes="simple scrapes",
           irony="cruelest irony", thirst="dying of thirst", salt="three and a half", drink="drink it", surrounded="surrounded by billions")
    T = sc.T
    s = 1.4
    hx, hy = 900, host_y(940, s)
    paper = seabed("sb", 990) + f"""
      {water(top=-400, h=2200)}
      {hoodie_svg("you", hx, hy, s)}
      {mask_svg("msk", hx, hy, s, hide=False)}
      <div class="big hide" id="t24" style="left:130px;top:230px;font-size:120px">24–72 HRS</div>
      {pill("p-wr", 124, 380, "PRUNE FINGERS → SKIN BREAKDOWN", DANGER, size=40)}
"""
    cells = ""
    for r in range(4):
        for k in range(7):
            x, y = 560 + k * 120 + (r % 2) * 60, 360 + r * 70
            cells += f'<div class="cell" id="cl{r}_{k}" style="position:absolute;left:{x}px;top:{y}px;width:110px;height:60px;border-radius:12px;border:3px solid {LINE};background:rgba(241,245,249,0.06)"></div>'
    cracks = "".join(f'<svg class="crk" style="position:absolute;left:{x}px;top:350px;width:40px;height:300px;overflow:visible" viewBox="0 0 40 300">'
                     f'<path d="M20 0 L8 60 L30 120 L10 180 L28 240 L16 300" fill="none" stroke="{DANGER}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1"/></svg>'
                     for x in (700, 980, 1240))
    bp = f"""
      <div class="hd hide" id="bh5" style="left:130px;top:170px;font-size:76px;color:{LINE}">YOUR SKIN BARRIER</div>
      {cells}{cracks}
      <div class="lab" style="left:560px;top:670px;color:{SLATE};font-size:28px">outer skin layer (stratum corneum) · cross-section</div>
      {leader("k1", [(620, 380), (500, 300), (470, 300)], "1. SWELL", 300, 276)}
      {leader("k2", [(990, 450), (1500, 330), (1540, 330)], "2. CRACK", 1550, 306)}
      {leader("k3", [(1250, 540), (1500, 560), (1540, 560)], "3. SALT BURN", 1550, 536)}
      {pill("pthirst", 124, 740, "DYING OF THIRST", DANGER, size=48)}
      {bars("cb", 130, 830, [("YOUR BLOOD", "0.9% SALT", 140, SLATE), ("SEAWATER", "3.5% SALT · ~4×", 540, DANGER)], "SALT CONTENT", label_w=300)}
"""
    hud = (hud_html("TRAP 4 / 4", "PRESSURE: 4 ATM", DANGER) + status("st-skin", "SKIN: FAILING", DANGER) +
           src("Skin maceration in prolonged immersion · plasma ≈ 0.9% salt · seawater ≈ 3.5% · timings illustrative", "s5"))
    js = """
      startMode("#" + SID + "-b", false); hudTo(0, "#181A1F");
      clock([[0, 7800], [T.suppose, 86400, 2.5]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.04 }); A.to(0, { s: 1.0 }, 1.0, "power2.out").to(1.0, { s: 1.05, x: 40, y: 30 }, T.h24 + 2, "sine.inOut");
      seaLife("sb", 0, T.swells + 2);
      const Y = rig("you"); Y.face(0, "curious");
      Y.pose(T.skin, { aA: [-40, -110], aB: [40, 110], cross: true, lean: 4 }, 0.6);       // stares at his hands
      Y.face(T.wrinkly, "shocked"); pop("#t24", T.h24); pop("#p-wr", T.maceration);
      swap("#hud-status", "#st-skin", T.swells); Y.face(T.swells, "sweating").sweat(T.swells, T.scrapes + 3);
      iris("#" + SID + "-b", T.swells + 1.0, 0.6, 960, 540); hudTo(T.swells + 1.3, "#F1F5F9");
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.12 }); B.to(T.swells + 1.0, { s: 1.0 }, 1.4, "power3.out").to(T.swells + 2.4, { s: 1.03 }, T.surrounded - T.swells, "sine.inOut");
      inn("#bh5", T.swells + 1.4);
      tl.fromTo(".cell", { scale: 1 }, { scale: 1.12, duration: 1.4, ease: "power2.inOut", stagger: 0.03, immediateRender: false }, T.swells + 1.6);
      tl.fromTo(".cell", { background: "rgba(241,245,249,0.06)" }, { background: "rgba(56,189,248,0.18)", duration: 1.2, immediateRender: false }, T.swells + 1.6);
      cal("k1", T.swells + 1.8);
      tl.fromTo(".crk path", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.5, stagger: 0.2, ease: "power2.out" }, T.scrapes);
      cal("k2", T.scrapes + 0.3); cal("k3", T.scrapes + 1.6);
      pop("#pthirst", T.thirst);
      __BARS__
    """
    rows = [("YOUR BLOOD", "0.9% SALT", 140, SLATE), ("SEAWATER", "3.5% SALT · ~4×", 540, DANGER)]
    js = js.replace("__BARS__", bars_js("cb", rows, [T["salt"] - 0.6, T["salt"] + 0.4]))
    sc.fx(T["suppose"], "bubbles", 0.6); sc.fx(T["wrinkly"], "click"); sc.fx(T["h24"], "pill"); sc.fx(T["maceration"], "pill")
    sc.fx(T["swells"], "alarm", 0.5); sc.fx(T["swells"] + 1.5, "zoom", 0.6); sc.fx(T["scrapes"], "tear"); sc.fx(T["scrapes"] + 0.6, "tear", 0.7)
    sc.fx(T["scrapes"] + 1.6, "click"); sc.fx(T["thirst"], "thud", 0.5); sc.fx(T["salt"] - 0.6, "click"); sc.fx(T["salt"] + 0.4, "alarm", 0.6)
    sc.fx(T["surrounded"], "water_rush", 0.6)
    sc.write(paper, bp, hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 6 · Scorecard
def s6():
    sc = Scene(6); c = sc.c
    sc.cue(pause="lets pause", gills="give a regular", marathon="marathonlevel", hypo="hypothermia in", blurry="blurry vision",
           crushing="crushing pressure", skin="failing skin", realistic="realistic survival", upgrade="upgrade your whole",
           walls="two bizarre physics")
    T = sc.T
    hx = 1330
    rows = [("Oxygen:", "30× less"), ("Heat loss:", "25× faster"), ("Vision:", "blurry"), ("Pressure:", "4 atm at 100 ft"), ("Skin:", "fails by day 2")]
    paper = f"""
      <div class="card" id="sc6" style="left:150px;top:150px;width:1000px;height:800px;opacity:0"></div>
      <svg id="hg" class="hide" viewBox="0 0 80 110" style="position:absolute;left:196px;top:196px;width:100px;height:138px">
        <path d="M10 6 H70 M10 104 H70 M16 8 Q16 40 40 55 Q64 40 64 8 M16 102 Q16 70 40 55 Q64 70 64 102" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
        <path d="M26 96 Q40 70 54 96 Z" fill="{HOODIE}"/></svg>
      <div class="ct hide" id="sh" style="left:320px;top:206px;font-size:54px;font-weight:900">SURVIVAL SO FAR:</div>
      {pill("s3h", 314, 286, "~3 HOURS", DANGER, size=78)}
      {"".join(f'<div class="ct hide" id="r{i}" style="left:210px;top:{440 + i * 82}px;font-size:44px">{a} <span style="color:{DANGER}">{b}</span></div>' for i, (a, b) in enumerate(rows))}
      <div class="card hide" id="sc6b" style="left:150px;top:150px;width:1000px;height:800px"></div>
      {"".join(f'<div class="ct hide" id="m{i}" style="left:220px;top:{280 + i * 118}px;font-size:64px;font-weight:900"><span style="color:{SAFE}">✓</span> {t}</div>' for i, t in enumerate(["THICK BLUBBER", "GIANT SUPER-GILLS", "WATERPROOF SKIN"]))}
      {pill("up", 220, 660, "FULL UPGRADE: ON", ENERGY, INK, size=52)}
      {pill("walls", 220, 780, "2 MORE WALLS", DANGER, size=60)}
      {hoodie_svg("you", hx, HOST_Y, HOST_S)}
"""
    hud = (hud_html("SCORECARD", "SURVIVAL: ~3 HRS", DANGER) + f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", false);
      clock([[0, 10800]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.06 }); A.to(0, { s: 1.0 }, 0.8, "power3.out").to(0.8, { s: 1.04, x: -20 }, T.walls + 3, "sine.inOut");
      const Y = rig("you"); Y.face(0, "sweating").sweat(0.3, T.upgrade);
      tl.fromTo("#sc6", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)" }, 0.1);
      tl.fromTo("#hg", { opacity: 0, y: -80 }, { opacity: 1, y: 0, duration: 0.55, ease: "bounce.out" }, T.pause);
      for (let t = T.pause + 1.5; t < T.upgrade; t += 2.4) tl.fromTo("#hg", { rotation: 0 }, { rotation: 180, duration: 0.6, ease: "power2.inOut", transformOrigin: "50% 50%", immediateRender: false }, t);
      inn("#sh", T.pause + 0.5);
      [T.marathon, T.hypo, T.blurry, T.crushing, T.skin].forEach((t, i) => pop("#r" + i, t));
      pop("#s3h", T.realistic);
      tl.fromTo("#sc6", { rotationY: 0 }, { rotationY: 90, duration: 0.25, ease: "power2.in", immediateRender: false }, T.upgrade);
      hide("#sc6, #hg, #sh, #s3h, #r0, #r1, #r2, #r3, #r4", T.upgrade + 0.25, 0.01);
      tl.fromTo("#sc6b", { opacity: 0, rotationY: -90 }, { opacity: 1, rotationY: 0, duration: 0.3, ease: "power2.out" }, T.upgrade + 0.25);
      ["m0", "m1", "m2"].forEach((id, i) => pop("#" + id, T.upgrade + 0.6 + i * 0.7));
      pop("#up", T.upgrade + 2.6); Y.face(T.upgrade, "confident").pose(T.upgrade + 0.4, { aA: [150, -20], aB: [-150, 20] }, 0.35, "back.out(2)");
      pop("#walls", T.walls); Y.face(T.walls, "shocked").pose(T.walls, { aA: [18, -8], aB: [-18, 8] }, 0.3).shake(T.walls + 0.2, 0.8, 2);
    """
    sc.fx(0.1, "whoosh", 0.6); sc.fx(T["pause"] + 0.3, "pill")
    for k in ("marathon", "hypo", "blurry", "crushing", "skin"):
        sc.fx(T[k], "click")
    sc.fx(T["realistic"], "pill"); sc.fx(T["upgrade"], "whoosh"); sc.fx(T["upgrade"] + 2.6, "click"); sc.fx(T["walls"], "impact", 0.8)
    sc.write(paper, "", hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 7 · Darkness + broken sound
def s7():
    sc = Scene(7); c = sc.c
    sc.cue(swim="swim past", red="red light", twilight="twilight zone", midnight="eternal midnight", ears="rely on your ears",
           broken="completely broken", air="in air sound", left="from your left", delay="tiny delay", faster="more than four times",
           both="both of your ears", skull="skull bones", result="the result", center="center of your head",
           predator="giant predator", behind="behind you")
    T = sc.T
    hcx, hcy = 1150, 560
    bp = drift("dp", n=22, area=(320, 300, 1800, 1000)) + f"""
      <div id="dark7" style="position:absolute;left:-400px;top:-300px;width:2800px;height:1700px;background:#020617;opacity:0"></div>
      <div id="band" style="position:absolute;left:140px;top:380px;width:40px;height:560px;border-radius:20px;
           background:linear-gradient(180deg,#38BDF8 0%,#1E3A8A 30%,#0B1430 60%,#000000 100%)"></div>
      {depth_ruler("dr", 180, 380, 940, [(0.05, "30 FT · NO RED"), (0.45, "650 FT · TWILIGHT"), (1.0, "3,300 FT · PITCH BLACK")])}
      <svg id="headtop" style="position:absolute;left:{hcx - 160}px;top:{hcy - 160}px;width:320px;height:320px;overflow:visible;opacity:0" viewBox="0 0 320 320">
        <circle cx="160" cy="160" r="120" fill="rgba(241,245,249,0.05)" stroke="{LINE}" stroke-width="4"/>
        <ellipse cx="36" cy="160" rx="16" ry="34" fill="none" stroke="{ENERGY}" stroke-width="4"/>
        <ellipse cx="284" cy="160" rx="16" ry="34" fill="none" stroke="{ENERGY}" stroke-width="4"/>
        <path d="M140 46 L160 20 L180 46" fill="none" stroke="{LINE}" stroke-width="4" stroke-linejoin="round"/>
        <circle id="skullv" cx="160" cy="160" r="60" fill="none" stroke="{DANGER}" stroke-width="3" opacity="0"/></svg>
      <div class="lab hide" id="lL" style="left:{hcx - 250}px;top:{hcy + 140}px;color:{ENERGY}">LEFT EAR</div>
      <div class="lab hide" id="lR" style="left:{hcx + 120}px;top:{hcy + 140}px;color:{ENERGY}">RIGHT EAR</div>
      {"".join(f'<div class="ring" id="rg{i}" style="position:absolute;left:{560 - 60}px;top:{hcy - 60}px;width:120px;height:120px;border-radius:50%;border:4px solid {COOL};opacity:0"></div>' for i in range(4))}
      <div id="src7" style="position:absolute;left:540px;top:{hcy - 20}px;width:40px;height:40px;border-radius:50%;background:{COOL};opacity:0"></div>
      {pill("pdt", 760, 820, "Δt: BRAIN FINDS THE DIRECTION", SAFE, INK, size=34)}
      {pill("pzero", 760, 820, "Δt ≈ 0: DIRECTION LOST", DANGER, size=34)}
      {"".join(f'<div class="hide qm" id="qm{i}" style="position:absolute;left:{hcx + 190 * math.cos(a_) - 20:.0f}px;top:{hcy + 190 * math.sin(a_) - 40:.0f}px;font-size:72px;font-weight:900;color:{DANGER}">?</div>' for i, a_ in enumerate([k * math.pi / 3 + 0.4 for k in range(6)]))}
      <svg id="fin" style="position:absolute;left:1500px;top:820px;width:200px;height:90px;overflow:visible;opacity:0" viewBox="0 0 200 90">
        <path d="M10 80 Q60 76 90 10 Q110 50 190 80 Z" fill="none" stroke="{SLATE}" stroke-width="4" stroke-linejoin="round"/></svg>
      {bars("cb", 130, 150, [("AIR", "760 MPH", 110, SLATE), ("WATER", "3,300 MPH · 4.3×", 400, COOL)], "SPEED OF SOUND", wmax=400, label_w=150, font=30, h=48, gap=66)}
"""
    hud = (hud_html("DEEP OCEAN", "SKIN: FAILING", DANGER) + status("st-dir", "DIRECTION: LOST", DANGER) +
           src("Sunlit zone ≈ 200 m (650 ft) · sound: air ≈ 343 m/s (767 mph), seawater ≈ 1,500 m/s (3,355 mph)", "s7"))
    js = """
      startMode("#" + SID + "-b", true); hudTo(0, "#F1F5F9");
      clock([[0, 10800]]);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.04 });
      B.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.03, x: 10 }, T.behind + 3, "sine.inOut");
      driftAnim("dp", 22, 0, __DUR__);
      const mk = val(0, (v) => document.getElementById("drm").style.transform = "translateY(" + (v * 560).toFixed(1) + "px)");
      [0, 1, 2].forEach((i) => inn("#dr" + i, [T.red, T.twilight, T.midnight][i]));
      mk.to(T.swim, 0.3, 1.5).to(T.red, 0.05, 0.6).to(T.twilight, 0.45, 1.4).to(T.midnight, 1.0, 1.6);
      tl.fromTo("#dark7", { opacity: 0 }, { opacity: 0.55, duration: T.midnight - T.swim + 1.5, ease: "power1.in", immediateRender: false }, T.swim);
      tl.fromTo("#headtop", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)", immediateRender: false }, T.ears);
      inn("#lL", T.ears + 0.4); inn("#lR", T.ears + 0.6);
      // in air: rings from the left reach the left ear first
      show("#src7", T.left, 0.2);
      [0, 1, 2, 3].forEach((i) => { for (let t = T.left + i * 0.3; t < T.faster - 0.4; t += 1.6)
        tl.fromTo("#rg" + i, { opacity: 0.9, scale: 0.3 }, { opacity: 0, scale: 7, duration: 1.5, ease: "none", immediateRender: false }, t); });
      pop("#pdt", T.delay);
      // in water: 4.3x faster, both ears at once, the skull rings too
      [0, 1, 2, 3].forEach((i) => { for (let t = T.faster + i * 0.12; t < T.behind + 3; t += 0.5)
        tl.fromTo("#rg" + i, { opacity: 0.9, scale: 0.3 }, { opacity: 0, scale: 9, duration: 0.45, ease: "none", immediateRender: false }, t); });
      swap("#pdt", "#pzero", T.both);
      for (let t = T.skull; t < T.behind + 3; t += 0.5) tl.fromTo("#skullv", { opacity: 0.9, attr: { r: 20 } }, { opacity: 0, attr: { r: 110 }, duration: 0.45, ease: "none", immediateRender: false }, t);
      swap("#hud-status", "#st-dir", T.center);
      tl.fromTo(".qm", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, stagger: 0.12, ease: "back.out(2.5)", immediateRender: false }, T.center + 0.3);
      for (let t = T.center + 1.4; t < T.behind + 3; t += 1.2) tl.fromTo(".qm", { y: 0 }, { y: -10, duration: 0.6, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
      tl.fromTo("#fin", { opacity: 0, x: 0 }, { opacity: 0.9, x: -260, duration: 4, ease: "sine.inOut", immediateRender: false }, T.predator);
      __BARS__
    """
    rows = [("AIR", "760 MPH", 110, SLATE), ("WATER", "3,300 MPH · 4.3×", 400, COOL)]
    js = js.replace("__BARS__", bars_js("cb", rows, [T["air"], T["faster"]]))
    sc.bed(T["swim"], "deep_hum", 0.6); sc.fx(T["red"], "click"); sc.fx(T["twilight"], "click"); sc.fx(T["midnight"], "thud", 0.5)
    sc.bed(T["midnight"] + 0.5, "under_hum", 0.6); sc.fx(T["ears"], "pill"); sc.fx(T["left"], "click"); sc.fx(T["delay"], "pill")
    sc.fx(T["faster"], "whoosh", 0.6); sc.fx(T["both"], "alarm", 0.5); sc.fx(T["skull"], "rumble", 0.6); sc.fx(T["center"], "thud", 0.5)
    for k in range(5):
        sc.fx(T["predator"] + k * 0.5, "heartbeat", 0.5)
    sc.write("", bp, hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 8 · How nature solved it
def s8():
    sc = Scene(8); c = sc.c
    sc.cue(how="so how do", twist="biggest plot twist", never="never evolved gills", fifty="fifty million", math="physics math",
           air30="air has thirty", lungs="whales kept their", cuvier="beaked whale", miles="nearly two miles", hours="over three hours",
           blubber="insulating blubber", sonar="invented biological", nature="nature didnt pick", better="better lungs")
    T = sc.T
    s = 1.35
    hx, hy = 120, host_y(SURF + 300, s)
    whale = (f'<svg id="whale" viewBox="0 0 220 90" style="position:absolute;left:1180px;top:330px;width:220px;height:90px;overflow:visible">'
             f'<path d="M10 50 Q40 14 110 18 Q170 20 196 44 L214 30 L208 52 L216 70 L196 58 Q160 82 100 78 Q40 76 10 50 Z" fill="rgba(241,245,249,0.08)" stroke="{LINE}" stroke-width="4" stroke-linejoin="round"/>'
             f'<circle cx="56" cy="44" r="4" fill="{LINE}"/></svg>')
    paper = seabed("sb", 1040) + f"""
      {water(top=SURF, h=1800)}
      {hoodie_svg("you", hx, hy, s)}
      {mask_svg("msk", hx, hy, s)}
      <div class="tele" id="mini" style="left:1080px;top:200px;width:740px;height:680px;opacity:0;border-radius:18px"></div>
      <div class="lab" id="minit" style="left:1110px;top:220px;color:{LINE};opacity:0">CUVIER'S BEAKED WHALE</div>
      <div style="position:absolute;left:1760px;top:270px;width:12px;height:560px;border-radius:6px;background:linear-gradient(180deg,#38BDF8,#0B1430);opacity:0" id="dbar"></div>
      <div class="lab" id="dbl" style="left:1560px;top:820px;color:{LINE};opacity:0">≈2 MILES DEEP</div>
      {whale}
      {"".join(f'<div class="ring" id="ec{i}" style="position:absolute;left:1140px;top:330px;width:90px;height:90px;border-radius:50%;border:3px solid {ENERGY};opacity:0"></div>' for i in range(3))}
      {pill("w1", 1110, 650, "3+ HOURS · 1 BREATH", SAFE, INK, size=38)}
      {pill("w2", 1110, 730, "BLUBBER SHIELD", SLATE, size=38)}
      {pill("w3", 1110, 810, "ECHOLOCATION", ENERGY, INK, size=38)}
      {pill("p50", 500, 170, "≈50 MILLION YEARS AGO", SLATE, size=36)}
      {pill("pair", 500, 246, "AIR: 30× O₂ · 800× LIGHTER", COOL, INK, size=36)}
      <div class="hd hide" id="h8" style="left:470px;top:730px;font-size:68px">NATURE PICKED</div>
      {pill("h8p", 464, 816, "BETTER LUNGS", SAFE, INK, size=60)}
"""
    hud = (hud_html("THE FIX", "DIRECTION: LOST", DANGER) + status("st-ok", "STATUS: SOLVED", SAFE) +
           src("Cuvier's beaked whale: 2,992 m, 222 min (Schorr 2014; Quick 2020) · whales returned to the sea ≈50 Mya", "s8"))
    js = """
      startMode("#" + SID + "-b", false); hudTo(0, "#181A1F");
      clock([[0, 10800]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.04 }); A.to(0, { s: 1.0 }, 1.0, "power2.out").to(1.0, { s: 1.03, x: 10 }, T.better + 3, "sine.inOut");
      seaLife("sb", 0, __DUR__);
      const Y = rig("you"); Y.face(0, "curious");
      // he surfaces: up through the water to the top
      Y.pose(0, { y: 120, aA: [60, -40], aB: [-60, 40] }, 0.001, "none").pose(0.3, { y: -180 }, 2.4, "power2.out");
      for (let t = 2.8; t < T.better + 3; t += 1.6) { Y.pose(t, { lA: [14, 30], lB: [-6, 10], aA: [50, -30], aB: [-30, 20] }, 0.8, "sine.inOut");
        Y.pose(t + 0.8, { lA: [-6, 10], lB: [14, 30], aA: [30, -20], aB: [-50, 30] }, 0.8, "sine.inOut"); }
      tl.fromTo("#msk", { y: 120 }, { y: -180, duration: 2.4, ease: "power2.out" }, 0.3); pop("#msk", T.twist, 0.6);
      Y.face(T.twist, "confident");
      pop("#p50", T.fifty); pop("#pair", T.air30);
      tl.fromTo(["#mini", "#minit", "#dbar", "#dbl"], { opacity: 0 }, { opacity: 1, duration: 0.5, stagger: 0.1, immediateRender: false }, T.cuvier - 0.6);
      tl.fromTo("#whale", { x: 0, y: 0, rotation: 0 }, { x: 330, y: 250, rotation: 34, duration: T.hours - T.cuvier + 1.5, ease: "power1.inOut", immediateRender: false }, T.cuvier);
      tl.fromTo("#whale", { x: 330, y: 250, rotation: 34 }, { x: 0, y: 0, rotation: 0, duration: 2.5, ease: "power1.inOut", immediateRender: false }, T.blubber);
      pop("#w1", T.hours); pop("#w2", T.blubber); pop("#w3", T.sonar);
      [0, 1, 2].forEach((i) => { for (let t = T.sonar + i * 0.3; t < T.better + 3; t += 1.2)
        tl.fromTo("#ec" + i, { opacity: 0.9, scale: 0.5 }, { opacity: 0, scale: 3, duration: 1.0, ease: "none", immediateRender: false }, t); });
      swap("#hud-status", "#st-ok", T.lungs);
      Y.pose(T.better, { aB: [-160, 10] }, 0.4, "back.out(2)");                // thumbs up
      inn("#h8", T.nature); pop("#h8p", T.better);
    """
    sc.fx(0.4, "sea_splash"); sc.fx(1.6, "breath", 0.8); sc.fx(T["twist"], "pill"); sc.fx(T["fifty"], "click"); sc.fx(T["air30"], "click")
    sc.fx(T["lungs"], "pill"); sc.fx(T["cuvier"] - 0.6, "zoom", 0.5); sc.fx(T["cuvier"], "bubbles", 0.6); sc.fx(T["hours"], "pill")
    sc.fx(T["blubber"], "pill")
    for k in range(4):
        sc.fx(T["sonar"] + k * 0.3, "click", 0.7)
    sc.fx(T["better"], "pill")
    sc.write(paper, "", hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


# ================================================================== 9 · Verdict
def s9():
    sc = Scene(9); c = sc.c
    sc.cue(offers="if someone offers", three="three freezing", conquer="conquer the ocean", skip="skip the", whale="whale lungs")
    T = sc.T
    hx = 1430
    paper = f"""
      <div class="card" id="c9" style="left:130px;top:300px;width:1180px;height:330px;opacity:0"></div>
      <div class="ct hide" id="c9a" style="left:190px;top:350px;font-size:44px;font-weight:900">HUMAN WITH GILLS</div>
      {pill("c9ap", 190, 420, "~3 HOURS", DANGER, size=60)}
      <div class="ct hide" id="c9as" style="left:190px;top:530px;font-size:30px;color:{SLATE}">exhausted → freezing → blind</div>
      <div style="position:absolute;left:720px;top:340px;width:4px;height:250px;background:{TAN}"></div>
      <div class="ct hide" id="c9b" style="left:770px;top:350px;font-size:44px;font-weight:900">WHALE STRATEGY</div>
      {pill("c9bp", 770, 420, "3 HRS / 1 BREATH", SAFE, INK, size=60)}
      <div class="ct hide" id="c9bs" style="left:770px;top:530px;font-size:30px;color:{SLATE}">lungs + blubber + sonar</div>
      {hoodie_svg("you", hx, HOST_Y, HOST_S)}
      {mask_svg("msk", hx, HOST_Y, HOST_S, hide=False)}
      {bubble_html("bb", 4, hx + 156 * HOST_S, HOST_Y - 20)}
"""
    hud = (hud_html("VERDICT", "STATUS: SOLVED", SAFE) + f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", false);
      clock([[0, 10800]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.06 }); A.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.03, x: -10 }, __DUR__ - 1.0, "sine.inOut");
      tl.fromTo("#c9", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)" }, 0.1);
      const Y = rig("you"); Y.face(0, "confident");
      inn("#c9a", T.offers); pop("#c9ap", T.three); inn("#c9as", T.three + 0.8);
      inn("#c9b", T.conquer); pop("#c9bp", T.whale - 0.4); inn("#c9bs", T.whale + 0.3);
      bubbles("bb", 4, T.skip, __DUR__, 70);
      Y.pose(T.whale + 0.8, { lean: 4 }, 0.3, "sine.inOut").pose(T.whale + 1.1, { lean: 0 }, 0.3, "sine.inOut").pose(T.whale + 1.4, { lean: 3 }, 0.3, "sine.inOut").pose(T.whale + 1.7, { lean: 0 }, 0.3, "sine.inOut");
    """.replace("__DUR__", str(sc.dur))
    sc.fx(0.1, "whoosh", 0.6); sc.fx(T["three"], "pill"); sc.fx(T["whale"] - 0.4, "pill"); sc.fx(T["skip"] + 0.2, "snorkel", 0.8)
    sc.fx(sc.dur - 2.2, "end_swoosh", 0.6)
    sc.write(paper, "", hud, CLOCK_JS + js.replace("__DUR__", str(sc.dur)))
    return sc


def main():
    os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9):
        f()
    copy_foley(HERE)
    audio = (f'      <audio id="vo" class="clip" src="assets/vo.wav" data-start="0" data-duration="{VO["duration"]}" '
             f'data-track-index="3" data-volume="1"></audio>\n' + foley_tags(FX))
    hosts = [(f"s{n}", starts[n - 1], round(ends[n - 1] - starts[n - 1], 3)) for n in range(1, 10)]
    open(os.path.join(HERE, "index.html"), "w").write(dual_root_doc(total, hosts, audio))
    print(f"9 scenes, {total}s ({total / 60:.2f} min), {len(FX)} foley cues")


if __name__ == "__main__":
    main()
