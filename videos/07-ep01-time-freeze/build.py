#!/usr/bin/env python3
"""Episode 1 - What If Time Froze for Everyone Except You?  (dual-theme channel)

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


# ================================================================== 1 · The stopwatch
def s1():
    sc = Scene(1); c = sc.c
    sc.cue(watch="stopwatch", button="one red button", press="you press it", clock="clock on the wall",
           bird="a bird outside", coffee="the coffee spilling", floor="above the floor", everyone="everyone on earth",
           except_you="everyone except you", best="best superpower", sleep="sleep for ten", car="sports car",
           todo="todo list", problem="except there is a problem", bedroom="your bedroom", ruins="ruins your day",
           three=("three seconds",), lets=("press the button",), body="happens to your body")
    T = sc.T
    hx = 940
    pose_hold = (-62, -58)                       # arm B raised, stopwatch in front of the chest
    wx, wy = wrist("B", *pose_hold, hx, HOST_Y, HOST_S)
    paper = room() + f"""
      {hoodie_svg("you", hx, HOST_Y, HOST_S)}
      {stopwatch_svg("sw", round(wx - 46), round(wy - 70), 92)}
      {mug_svg("mug", 1262, 584, 62)}
      <svg id="spill" class="hide" viewBox="0 0 200 160" style="position:absolute;left:1210px;top:660px;width:200px;height:160px;overflow:visible">
        <path d="M60 10 Q30 40 40 80 Q46 112 30 130 Q70 150 110 136 Q150 150 170 128 Q140 112 120 84 Q104 50 120 16 Q90 0 60 10 Z" fill="{COFFEE}" opacity="0.92"/>
        <circle cx="150" cy="40" r="9" fill="{COFFEE}"/><circle cx="20" cy="56" r="7" fill="{COFFEE}"/><circle cx="176" cy="88" r="6" fill="{COFFEE}"/></svg>
      <div class="lab hide" id="l-clock" style="left:150px;top:440px;color:{INK}">CLOCK: <span style="color:{DANGER}">STOPPED</span></div>
      <div class="lab hide" id="l-bird" style="left:545px;top:490px;color:{INK}">BIRD: <span style="color:{DANGER}">MID-AIR</span></div>
      <div class="lab hide" id="l-coffee" style="left:1150px;top:900px;color:{INK}">COFFEE: <span style="color:{DANGER}">2 IN ABOVE FLOOR</span></div>
      {pill("p-every", 110, 580, "EVERYONE ON EARTH: FROZEN", INK, size=54)}
      {pill("p-you", 110, 680, "EXCEPT YOU", HOODIE, size=54)}
      <div class="card hide" id="todo" style="left:110px;top:420px;width:560px;height:330px"></div>
      <div class="ct hide" id="todo-h" style="left:150px;top:448px;font-size:30px;color:{SLATE}">FROZEN-TIME TO-DO</div>
      {"".join(f'<div class="ct hide" id="todo{i}" style="left:150px;top:{510 + i * 70}px"><span id="tk{i}" style="color:{SAFE}">✓</span> {t}</div>' for i, t in enumerate(["Sleep 10 hours", "Borrow a sports car", "Finish the to-do list"]))}
      {"".join(f'<div class="hide" id="strike{i}" style="position:absolute;left:146px;top:{532 + i * 70}px;width:470px;height:6px;background:{DANGER};border-radius:3px"></div>' for i in range(3))}
      <div class="hd hide" id="h1" style="left:110px;top:780px;font-size:104px">PHYSICS RUINS IT</div>
      {pill("h1p", 104, 900, "IN 3 SECONDS", DANGER, size=76)}
"""
    hud = (hud_html("PRESS ▶", "TIME: RUNNING", SLATE) + status("st-frozen", "TIME: FROZEN", SAFE) +
           status("st-phys", "PHYSICS: DISAGREES", DANGER) + f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')
    js = r"""
      startMode("#" + SID + "-b", false);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1 });
      const swx = __SWX__, swy = __SWY__;
      A.to(0, { s: 1.03, x: 20 }, T.button - 0.2, "sine.inOut")
       .to(T.button, { x: swx - 960, y: swy - 540, s: 1.9 }, 0.9, "power2.inOut")
       .to(T.press + 0.25, { x: 0, y: 0, s: 1 }, 0.8, "power2.inOut")
       .to(T.clock, { x: 280 - 960, y: 310 - 540, s: 1.45 }, 0.9, "power2.inOut")
       .to(T.bird, { x: 690 - 960, y: 320 - 540, s: 1.45 }, 0.9, "power2.inOut")
       .to(T.coffee, { x: 1300 - 960, y: 760 - 540, s: 1.45 }, 0.9, "power2.inOut")
       .to(T.everyone, { x: 0, y: 0, s: 1 }, 0.9, "power2.inOut")
       .to(T.everyone + 0.9, { s: 1.04, x: 30 }, T.lets - T.everyone - 0.9, "sine.inOut")
       .to(T.lets, { x: 1130 - 960, y: 410 - 540, s: 2.4 }, T.body - T.lets + 1.2, "power2.inOut");
      // HUD: the stopwatch runs, then locks at 00:00.00 on the press
      hudWatch([[0, 7.3], [0, 7.3 + T.press, T.press], [T.press, 0, 0.001]]);
      swap("#hud-status", "#st-frozen", T.press); swap("#st-frozen", "#st-phys", T.problem);
      // before the press: clock ticks, the bird flaps across the window, the mug tips off the desk
      for (let k = 0; k < Math.floor(T.press); k++)
        tl.fromTo("#sec", { rotation: k * 6, svgOrigin: "110 110" }, { rotation: (k + 1) * 6, svgOrigin: "110 110", duration: 0.12, ease: "back.out(3)", immediateRender: k === 0 }, k + 0.88);
      tl.fromTo("#bird", { x: 545, y: 360 }, { x: 790, y: 250, duration: T.press, ease: "none" }, 0);
      for (let k = 0; k * 0.24 < T.press; k++)
        tl.fromTo("#bird-w", { attr: { d: k % 2 ? "M2 4 Q16 24 30 18 Q44 24 58 4" : "M2 20 Q16 2 30 18 Q44 2 58 20" } },
          { attr: { d: k % 2 ? "M2 20 Q16 2 30 18 Q44 2 58 20" : "M2 4 Q16 24 30 18 Q44 24 58 4" }, duration: 0.24, ease: "sine.inOut", immediateRender: k === 0 }, k * 0.24);
      tl.fromTo("#mug", { rotation: 0, x: 0, y: 0, transformOrigin: "50% 100%" }, { rotation: 75, x: -26, y: 6, duration: 0.5, ease: "power2.in" }, T.press - 1.25);
      tl.fromTo("#mug", { y: 6 }, { y: 190, x: -50, rotation: 140, duration: 0.75, ease: "power2.in", immediateRender: false }, T.press - 0.75);
      show("#spill", T.press - 0.35, 0.3);
      tl.fromTo("#spill", { y: -60, scaleY: 0.6, transformOrigin: "50% 0%" }, { y: 0, scaleY: 1, duration: 0.35, ease: "power2.in" }, T.press - 0.35);
      // the host: excited, presses, celebrates, then realises
      const Y = rig("you");
      Y.face(0, "confident").pose(0, { aB: [-62, -58], cross: true }, 0.001, "none");
      Y.pose(T.press - 0.15, { aA: [40, -70], cross: true }, 0.15, "power2.in").pose(T.press + 0.1, { aA: [18, -8] }, 0.3);
      tl.fromTo("#sw", { scale: 1 }, { scale: 0.92, duration: 0.08, yoyo: true, repeat: 1, transformOrigin: "50% 50%" }, T.press);
      tl.fromTo("#sw-hand", { rotation: 0, svgOrigin: "60 82" }, { rotation: 300, svgOrigin: "60 82", duration: T.press, ease: "none" }, 0);
      pop("#l-clock", T.clock + 0.4); pop("#l-bird", T.bird + 0.4); pop("#l-coffee", T.floor - 0.4);
      pop("#p-every", T.everyone); hide("#l-clock, #l-bird, #l-coffee", T.everyone, 0.3); pop("#p-you", T.except_you + 0.3);
      Y.face(T.best, "confident").pose(T.best, { aA: [150, -20], lean: -3 }, 0.35, "back.out(2)").pose(T.best + 1.4, { aA: [18, -8], lean: 0 }, 0.4);
      hide("#p-every", T.sleep - 0.4); hide("#p-you", T.sleep - 0.4);
      pop("#todo", T.sleep - 0.3, 0.85); show("#todo-h", T.sleep - 0.1); pop("#todo0", T.sleep); pop("#todo1", T.car); pop("#todo2", T.todo);
      [0, 1, 2].forEach((i) => { tl.fromTo("#strike" + i, { opacity: 0, scaleX: 0, transformOrigin: "0% 50%" }, { opacity: 1, scaleX: 1, duration: 0.25, ease: "power2.out" }, T.problem + 0.2 + i * 0.15);
        tl.fromTo("#tk" + i, { color: "#10B981" }, { color: "#EF4444", duration: 0.15, immediateRender: false }, T.problem + 0.2 + i * 0.15); });
      Y.face(T.problem, "curious").face(T.bedroom, "sweating").sweat(T.bedroom, T.lets);
      Y.pose(T.bedroom, { aA: [8, -4], lean: 2 }, 0.5);
      hide("#todo, #todo-h, #todo0, #todo1, #todo2, #strike0, #strike1, #strike2", T.ruins - 0.6, 0.3);
      inn("#h1", T.ruins); pop("#h1p", T.three);
      hide("#h1, #h1p", T.lets - 0.2, 0.3);
      Y.face(T.lets, "shocked");
    """.replace("__SWX__", str(round(wx))).replace("__SWY__", str(round(wy - 40)))
    sc.bed(0, "clock_tick", 0.45); sc.bed(0, "room", 0.5)
    sc.fx(T["press"], "watch_click"); sc.fx(T["press"] + 0.02, "air_whoosh", 0.35)
    sc.fx(T["clock"] + 0.4, "click", 0.5); sc.fx(T["bird"] + 0.4, "click", 0.5); sc.fx(T["floor"] - 0.4, "click", 0.5)
    sc.fx(T["everyone"], "pill"); sc.fx(T["except_you"] + 0.3, "pill")
    sc.fx(T["sleep"], "click"); sc.fx(T["car"], "click"); sc.fx(T["todo"], "click")
    sc.fx(T["problem"], "thud"); sc.fx(T["problem"] + 0.05, "alarm", 0.5); sc.fx(T["three"], "pill")
    sc.fx(T["lets"] + 0.3, "whoosh", 0.5)
    sc.write(paper, "", hud, js)
    return sc


# ================================================================== 2 · Instant blindness
EYE_X, EYE_Y = 1290, 640
LAMP = (520, 210)
DESK = (760, 720)


def s2():
    sc = Scene(2); c = sc.c
    sc.cue(zero="zero point zero one", black="pitch black", blind="completely utterly blind", why="heres why",
           see="you see light", photons="photons", speed="three hundred thousand", freeze="when you freeze time",
           stop="just stop moving", beam="every single beam", data="zero visual data", open_="your eyes are wide open",
           allblack=("all you see is black",))
    T = sc.T
    paper = room() + f"""
      {hoodie_svg("you", 940, HOST_Y, HOST_S)}
      <div class="black hide" id="dark"></div>
      <div class="hide" id="eyes" style="position:absolute;left:{940 + 104 * HOST_S - 34}px;top:{HOST_Y + 57 * HOST_S - 22}px;width:110px;height:44px">
        <div id="eyeL" style="position:absolute;left:0;top:0;width:30px;height:40px;border-radius:50%;background:#FFFFFF"></div>
        <div id="eyeR" style="position:absolute;left:62px;top:0;width:30px;height:40px;border-radius:50%;background:#FFFFFF"></div></div>
      <div class="big hide" id="t001" style="left:120px;top:250px;color:#FFFFFF">0.01 s</div>
      {pill("p-black", 128, 420, "PITCH BLACK", DANGER, size=48)}
"""
    beams = [("b1", f"M{LAMP[0]} {LAMP[1] + 40} L{DESK[0]} {DESK[1]}"), ("b2", f"M{DESK[0]} {DESK[1]} L{EYE_X - 120} {EYE_Y}"),
             ("b3", f"M{LAMP[0] + 20} {LAMP[1] + 40} L{EYE_X - 120} {EYE_Y - 30}")]
    dots = []
    for i in range(30):
        b = beams[i % 3][0]
        dots.append((f"ph{i}", b, round((i * 0.137) % 1, 3)))
    bp = f"""
      <svg style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible" data-layout-allow-overflow>
        <path d="M{LAMP[0] - 70} {LAMP[1] + 40} L{LAMP[0] - 40} {LAMP[1] - 30} H{LAMP[0] + 40} L{LAMP[0] + 70} {LAMP[1] + 40} Z" fill="none" stroke="{LINE}" stroke-width="3"/>
        <path d="M{LAMP[0]} {LAMP[1] - 30} V40" stroke="{LINE}" stroke-width="3"/>
        <path d="M420 {DESK[1] + 4} H1000" stroke="{LINE}" stroke-width="3"/><path d="M450 {DESK[1] + 4} V900 M970 {DESK[1] + 4} V900" stroke="{LINE}" stroke-width="3" opacity="0.4"/>
        {"".join(f'<path id="{b}" d="{d}" fill="none" stroke="{ENERGY}" stroke-width="2" stroke-dasharray="6 10" opacity="0.35"/>' for b, d in beams)}
        <circle cx="{EYE_X}" cy="{EYE_Y}" r="150" fill="rgba(241,245,249,0.04)" stroke="{LINE}" stroke-width="3"/>
        <path d="M{EYE_X - 128} {EYE_Y - 80} Q{EYE_X - 172} {EYE_Y} {EYE_X - 128} {EYE_Y + 80}" fill="none" stroke="{LINE}" stroke-width="3"/>
        <ellipse cx="{EYE_X - 112}" cy="{EYE_Y}" rx="18" ry="52" fill="none" stroke="{LINE}" stroke-width="3"/>
        <path id="retina" d="M{EYE_X + 70} {EYE_Y - 120} Q{EYE_X + 175} {EYE_Y} {EYE_X + 70} {EYE_Y + 120}" fill="none" stroke="{ENERGY}" stroke-width="6" stroke-linecap="round"/>
        <path d="M{EYE_X + 148} {EYE_Y + 20} C{EYE_X + 220} {EYE_Y + 40} {EYE_X + 260} {EYE_Y + 90} {EYE_X + 330} {EYE_Y + 100}" fill="none" stroke="{LINE}" stroke-width="3" opacity="0.6"/>
      </svg>
      {"".join(f'<div class="dot amber" id="{d}"></div>' for d, _, _ in dots)}
      {leader("c1", [(LAMP[0] + 60, LAMP[1] + 10), (720, 150), (780, 150)], "1. LIGHT SOURCE", 790, 126)}
      {leader("c2", [(EYE_X + 150, EYE_Y - 60), (1560, 420), (1600, 420)], "2. RETINA", 1610, 396)}
      {leader("c3", [(EYE_X + 300, EYE_Y + 98), (1650, 820), (1690, 820)], "3. TO BRAIN", 1500, 836)}
      <div class="lab hide" id="spd" style="left:470px;top:440px;color:{ENERGY};transform:rotate(-26deg)">300,000 KM/S</div>
      <div class="lab hide" id="frz" style="left:470px;top:440px;color:{DANGER};transform:rotate(-26deg)">0 KM/S · FROZEN</div>
      {pill("p-data", 1180, 860, "VISUAL DATA: 0", DANGER, size=40)}
      <div class="hd hide" id="bh" style="left:110px;top:200px;font-size:84px;color:{LINE}">YOU SEE</div>
      {pill("bp", 104, 300, "LIGHT, NOT OBJECTS", ENERGY, INK, size=52)}
      {telemetry("tele", 1490, 830, 340, 150, "PHOTONS / SEC")}
      <svg id="flat" class="hide" style="position:absolute;left:1492px;top:832px;width:336px;height:146px" viewBox="0 0 336 146">
        <path d="M0 89 H336" stroke="{DANGER}" stroke-width="3"/></svg>
"""
    hud = (hud_html("TRAP 1 / 4", "TIME: FROZEN", SAFE) + status("st-blind", "STATUS: BLIND", DANGER) +
           f'<div class="src" id="s2-src" style="left:auto;right:70px;text-align:right">Speed of light ≈ 300,000 km/s (SI definition) · Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", false);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.15 });
      A.to(0, { s: 1.0 }, 1.0, "power2.out").to(1.0, { s: 1.04 }, T.why - 1.0, "sine.inOut");
      hudWatch([[0, 0]]);
      const Y = rig("you"); Y.face(0, "shocked").face(T.zero + 0.4, "curious");
      show("#dark", T.zero + 0.2, 0.15); show("#eyes", T.zero + 0.2, 0.15);
      for (let k = 0; k < 4; k++) tl.fromTo("#eyeL, #eyeR", { scaleY: 1 }, { scaleY: 0.1, duration: 0.09, yoyo: true, repeat: 1, ease: "power1.inOut", immediateRender: false }, T.zero + 1.2 + k * 1.3);
      tl.fromTo("#t001", { opacity: 0 }, { opacity: 1, duration: 0.15 }, T.zero + 0.3); pop("#p-black", T.black);
      swap("#hud-status", "#st-blind", T.blind);
      hudTo(T.zero + 0.2, "#F1F5F9");
      hide("#t001, #p-black", T.why - 0.3);
      // X-Ray: how seeing works
      iris("#" + SID + "-b", T.why, 0.6, 960, 540);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.3 });
      B.to(T.why, { s: 1.0 }, 1.4, "power3.out").to(T.why + 1.4, { s: 1.05, x: 20 }, T.stop - T.why - 1.4, "sine.inOut")
       .to(T.beam, { x: -120, y: -40, s: 1.25 }, 2.2, "power2.inOut").to(T.data, { x: 200, y: 40, s: 1.15 }, 1.2, "power2.inOut");
      pop("#bh", T.see - 0.2, 0.9); pop("#bp", T.see + 0.5);
      __RIDES__
      inn("#tele", T.see); tl.fromTo("#tele-wave", { x: 0 }, { x: -1200, duration: T.stop - T.see, ease: "none" }, T.see);
      show("#flat", T.stop, 0.1); hide("#tele-wave", T.stop, 0.1);
      pop("#spd", T.speed); swap("#spd", "#frz", T.stop);
      const cal = (id, t) => { tl.fromTo("#" + id + "-dot", { opacity: 0 }, { opacity: 1, duration: 0.15 }, t);
        tl.fromTo("#" + id + "-ln", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t); inn("#" + id, t + 0.3); };
      cal("c1", T.photons); cal("c2", T.photons + 1.2); cal("c3", T.speed + 0.8);
      tl.fromTo("#retina", { stroke: "#F59E0B" }, { stroke: "#EF4444", duration: 0.3, immediateRender: false }, T.data);
      pop("#p-data", T.data);
      hudTo(T.why + 0.3, "#F1F5F9");
      irisClose("#" + SID + "-b", T.open_, 0.7, 960, 540);
    """
    rides = "\n".join(f'inn("#{d}", T.see - 0.2); rideLoop("{d}", "#{b}", T.see - 0.2, T.stop, 1.6, {ph});' for d, b, ph in dots)
    js = js.replace("__RIDES__", rides)
    sc.fx(T["zero"] + 0.2, "powerdown"); sc.fx(T["black"], "thud", 0.5); sc.fx(T["blind"], "alarm", 0.5)
    sc.fx(T["why"] + 0.55, "zoom"); sc.fx(T["see"] + 0.5, "pill")
    for k in ("photons",): sc.fx(T[k], "click", 0.6)
    sc.fx(T["photons"] + 1.2, "click", 0.6); sc.fx(T["speed"] + 0.8, "click", 0.6)
    sc.fx(T["stop"], "watch_click"); sc.fx(T["data"], "thud", 0.45); sc.fx(T["open_"] + 0.35, "whoosh", 0.5)
    sc.write(paper, bp, hud, js)
    return sc


# ================================================================== 3 · The creepy loophole
def s3():
    sc = Scene(3); c = sc.c
    sc.cue(wait="wait", cant="light cant fly", what_if="so what if", step="one slow step", scoop="scoop up",
           flash="a blurry", vanish="then it vanishes", still="stand still", walk="walk forward and", glass="frosted glass",
           gone="theyre gone", trail="trail of permanent", remember="and remember", trap="trap number two")
    T = sc.T
    hs, hy = 1.35, round(860 - 362 * 1.35)
    face_x0 = 300 + 140 * hs                      # face position (page x) at the start
    cols, rows = 26, 5
    field = []
    for i in range(cols):
        for j in range(rows):
            x = 520 + i * 52 + (j % 2) * 26
            y = hy + 30 * hs + j * 22
            field.append((f"f{i}_{j}", x, y))
    bp = f"""
      <svg style="position:absolute;left:0;top:0;width:1920px;height:1080px" data-layout-allow-overflow>
        <path id="ghost" d="M1300 640 H1760 M1330 640 V860 M1730 640 V860 M1520 640 V500 M1460 470 H1600" stroke="{LINE}" stroke-width="3" fill="none" opacity="0"/>
      </svg>
      {"".join(f'<div class="dot amber" id="{d}" style="transform:translate({x - 7}px,{y - 7}px);opacity:0.9"></div>' for d, x, y in field)}
      {hoodie_svg("you3", 300, hy, hs, world="blueprint")}
      <div id="cone" class="hide" style="position:absolute;left:{face_x0}px;top:{hy + 10}px;width:300px;height:160px;
           background:linear-gradient(90deg, rgba(245,158,11,0.35), rgba(245,158,11,0));clip-path:polygon(0 40%,100% 0,100% 100%,0 60%)"></div>
      <div id="trailbox" class="hide" style="position:absolute;left:520px;top:{hy + 10}px;width:10px;height:140px;border-top:3px dashed {DANGER};border-bottom:3px dashed {DANGER}"></div>
      <div class="lab hide" id="l-trail" style="left:540px;top:{hy + 170}px;color:{DANGER}">PERMANENT DARK TRAIL</div>
      <div class="hd hide" id="h3" style="left:110px;top:170px;font-size:84px;color:{LINE}">THE LOOPHOLE</div>
      {pill("p3a", 104, 270, "SCOOP THE LIGHT", ENERGY, INK, size=48)}
      {pill("p3b", 104, 350, "VISION: BLURRY TUNNEL", SLATE, size=40)}
      {pill("p3c", 104, 350, "STAND STILL = BLACK", DANGER, size=40)}
      {pill("p3d", 1250, 860, "LIKE FROSTED GLASS", SLATE, size=40)}
      {pill("p3e", 700, 880, "NEXT: TRAP 2", HOODIE, size=48)}
"""
    paper = f"""<div class="black" id="dark3" style="opacity:0.88"></div>
      {hoodie_svg("you", 940, HOST_Y, HOST_S)}"""
    hud = (hud_html("TRAP 1 / 4 · LOOPHOLE", "STATUS: BLIND", DANGER) +
           f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')
    # host face x over time: 2 slow steps then a walk; each dot fades when the face passes it
    js = """
      startMode("#" + SID + "-b", false);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.0 }); A.to(0, { s: 1.06 }, T.what_if, "sine.inOut");
      hudWatch([[0, 0]]); hudTo(0, "#F1F5F9");
      const Y0 = rig("you"); Y0.face(0, "curious");
      iris("#" + SID + "-b", T.what_if - 0.2, 0.7, 960, 540);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.2 });
      B.to(T.what_if, { s: 1.0 }, 1.2, "power3.out").to(T.what_if + 1.2, { s: 1.04, x: 30 }, T.trap - T.what_if - 1.2, "sine.inOut");
      inn("#h3", T.wait); pop("#p3a", T.scoop);
      const Y = rig("you3"); Y.face(0, "curious");
      const legs = (t, d) => { Y.pose(t, { lA: [-20, 4], lB: [18, 14] }, d / 2, "sine.inOut").pose(t + d / 2, { lA: [6, 0], lB: [-6, 0] }, d / 2, "sine.inOut"); };
      const moves = __MOVES__;
      moves.forEach(([t, x, d]) => { Y.pose(t, { x: x }, d, "sine.inOut"); legs(t, d); });
      __FADES__
      show("#cone", T.scoop, 0.3); tl.fromTo("#cone", { x: 0 }, { x: __CONEX__, duration: T.trail - T.scoop, ease: "none" }, T.scoop);
      tl.fromTo("#ghost", { opacity: 0 }, { opacity: 0.7, duration: 0.15, immediateRender: false }, T.flash);
      tl.fromTo("#ghost", { opacity: 0.7 }, { opacity: 0, duration: 0.3, immediateRender: false }, T.vanish);
      tl.fromTo("#ghost", { opacity: 0 }, { opacity: 0.45, duration: 0.3, immediateRender: false }, T.walk + 0.3);
      tl.fromTo("#ghost", { opacity: 0.45 }, { opacity: 0, duration: 0.4, immediateRender: false }, T.gone);
      hide("#cone", T.still, 0.2); show("#cone", T.walk, 0.2);
      pop("#p3b", T.flash); swap("#p3b", "#p3c", T.still); pop("#p3d", T.glass);
      show("#trailbox", T.trail, 0.3); tl.fromTo("#trailbox", { width: 10 }, { width: __TRAILW__, duration: 0.8, ease: "power2.out" }, T.trail);
      pop("#l-trail", T.trail + 0.4);
      hide("#p3d", T.remember); pop("#p3e", T.trap);
    """
    moves = [(sc.T["step"], 90, 1.2), (sc.T["walk"], 360, 2.6), (sc.T["trail"] - 0.4, 560, 2.2)]
    xs = [0.0]
    for _, x, _ in moves:
        xs.append(x)
    fades = []
    face = lambda dx: face_x0 + dx + 30
    seg = [(0, 0, 0)]
    for t, x, d in moves:
        seg.append((t, x, d))
    prev_x = 0
    for t, x, d in moves:
        for did, fx_, fy in field:
            if face(prev_x) < fx_ <= face(x):
                frac = (fx_ - face(prev_x)) / (face(x) - face(prev_x))
                fades.append(f'tl.fromTo("#{did}", {{ opacity: 0.9 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, {round(t + frac * d, 3)});')
        prev_x = x
    js = (js.replace("__MOVES__", json.dumps([[round(t, 3), x, d] for t, x, d in moves])).replace("__FADES__", "\n".join(fades))
            .replace("__CONEX__", "560").replace("__TRAILW__", str(round(face(560) - 520 - 40))))
    sc.fx(T["wait"], "click"); sc.fx(T["what_if"] + 0.4, "zoom", 0.7)
    sc.fx(T["step"] + 0.6, "step1", 0.6); sc.fx(T["step"] + 1.2, "step2", 0.6)
    sc.fx(T["scoop"] + 0.3, "shimmer"); sc.fx(T["flash"], "shimmer", 0.7); sc.fx(T["vanish"], "click")
    sc.fx(T["walk"] + 0.65, "step3", 0.55); sc.fx(T["walk"] + 1.95, "step1", 0.55); sc.fx(T["glass"], "pill")
    sc.fx(T["trail"] + 0.15, "step2", 0.55); sc.fx(T["trail"] + 1.25, "step3", 0.55); sc.fx(T["trail"], "thud", 0.4)
    sc.fx(T["trap"], "pill")
    sc.write(paper, bp, hud, js)
    return sc


# ================================================================== 4 · Concrete air
def s4():
    sc = Scene(4); c = sc.c
    sc.cue(empty="empty space", wave="you wave your hand", fast="insanely fast", mph="eleven hundred", bounce="bounce off",
           hit="now hit the freeze", dead="stop dead", cant="they cant bounce", mold="custom-fitted", concrete="solid concrete",
           lift="try to lift", shout="try to shout", sound="sound is just", breath="take a breath", lungs="your lungs",
           budge="refuses to budge", surrounded=("you are surrounded",))
    T = sc.T
    import random
    rnd = random.Random(4)
    hs, hx = 1.25, 830
    hy = round(820 - 362 * hs)
    HOP = 0.6
    lat = []
    for j in range(11):
        for i in range(10):
            x, y = 520 + i * 92 + (j % 2) * 46, 150 + j * 74
            if 760 < x < 1180 and 230 < y < 820:      # leave a host-shaped hole (the mold)
                continue
            lat.append((x, y))
    N = len(lat)
    paths = []
    for k in range(N):
        pts = [(rnd.uniform(420, 1500), rnd.uniform(110, 960)) for _ in range(int(T["dead"] / HOP) + 2)]
        paths.append(pts)
    bp = f"""
      <svg id="latl" style="position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0" data-layout-allow-overflow>
        {"".join(f'<path d="M{x} {y} L{x + 92} {y}" stroke="{LINE}" stroke-width="1.5" opacity="0.5"/>' for x, y in lat if (x + 92, y) in lat)}
        {"".join(f'<path d="M{x} {y} L{x + 46} {y + 74}" stroke="{LINE}" stroke-width="1.5" opacity="0.5"/>' for x, y in lat if (x + 46, y + 74) in lat)}
      </svg>
      {"".join(f'<div class="dot" id="m{k}" style="background:{LINE if k % 3 else COOL};width:12px;height:12px"></div>' for k in range(N))}
      {hoodie_svg("you4", hx, hy, hs, world="blueprint")}
      <div class="hd hide" id="h4" style="left:130px;top:200px;font-size:76px;color:{LINE}">AIR SPEED</div>
      <div class="big" id="mph" style="left:130px;top:296px;font-size:110px;color:{COOL};opacity:0">1,100</div>
      <div class="lab hide" id="mphu" style="left:136px;top:416px;color:{LINE}">MPH</div>
      {pill("p-lock", 124, 470, "OXYGEN: LOCKED", DANGER, size=40)}
      {pill("p-conc", 1300, 860, "CONCRETE AIR", SLATE, size=48)}
"""
    paper = room() + f"""
      {hoodie_svg("you", 940, HOST_Y, HOST_S)}
      <div id="wall" class="hide" style="position:absolute;left:1330px;top:240px;width:26px;height:640px;border-left:4px dashed {SLATE};opacity:0.6"></div>
      <svg id="snd" class="hide" style="position:absolute;left:{940 + 140 * HOST_S}px;top:{HOST_Y + 50 * HOST_S}px;width:120px;height:120px;overflow:visible" viewBox="0 0 120 120">
        <path d="M10 40 Q22 60 10 80" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
        <path d="M26 30 Q44 60 26 90" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/></svg>
      <div class="lab hide" id="l-snd" style="left:1360px;top:{HOST_Y + 20}px;color:{DANGER}">SOUND: FROZEN AT 2 IN</div>
      <div class="hd hide" id="h4b" style="left:110px;top:780px;font-size:96px">CAN'T MOVE.</div>
      {pill("h4c", 104, 890, "CAN'T BREATHE.", DANGER, size=64)}
"""
    hud = (hud_html("TRAP 2 / 4", "STATUS: BLIND", DANGER) + status("st-o2", "OXYGEN: LOCKED", DANGER) +
           src("Air molecules at ~20 °C: ~1,000–1,100 mph average speed (kinetic theory) · Illustrative", "s4"))
    js = """
      startMode("#" + SID + "-b", true);
      hudWatch([[0, 0]]); hudTo(0, "#F1F5F9");
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.12 });
      B.to(0, { s: 1.0 }, 1.2, "power3.out").to(1.2, { s: 1.04, x: 20 }, T.dead - 1.2, "sine.inOut")
       .to(T.dead, { s: 1.08, x: 0 }, 0.4, "power3.out").to(T.mold, { s: 1.25, y: -20 }, T.lift - T.mold - 0.8, "sine.inOut");
      const Y4 = rig("you4"); Y4.face(0, "neutral");
      Y4.pose(T.wave, { aB: [-120, -30] }, 0.4).pose(T.wave + 0.5, { aB: [-90, -10] }, 0.3).pose(T.wave + 0.85, { aB: [-120, -30] }, 0.3).pose(T.wave + 1.3, { aB: [-20, 8] }, 0.4);
      inn("#h4", T.fast); tl.fromTo("#mph", { opacity: 0 }, { opacity: 1, duration: 0.2 }, T.mph); inn("#mphu", T.mph + 0.2);
      const n = val(1100, (v) => document.getElementById("mph").textContent = Math.round(v).toLocaleString("en-US"));
      n.to(T.dead, 0, 0.6, "power3.out");
      tl.fromTo("#mph", { color: "#38BDF8" }, { color: "#EF4444", duration: 0.3, immediateRender: false }, T.dead);
      __ZIP__
      tl.fromTo("#latl", { opacity: 0 }, { opacity: 1, duration: 0.6 }, T.dead + 0.3);
      swap("#hud-status", "#st-o2", T.dead + 0.2); Y4.face(T.cant, "curious").face(T.mold, "sweating"); hide("#h4, #mph, #mphu, #p-lock", T.mold - 0.3, 0.3); pop("#p-lock", T.cant); pop("#p-conc", T.concrete);
      // back to the room: pushing on an invisible wall
      irisClose("#" + SID + "-b", T.lift - 0.8, 0.7, 960, 540); hudTo(T.lift - 0.5, "#181A1F");
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.0 }); A.to(T.lift - 0.8, { s: 1.04, x: 0 }, T.surrounded - T.lift + 4, "sine.inOut");
      const Y = rig("you"); Y.face(0, "sweating").sweat(T.lift - 0.8, T.surrounded + 3);
      Y.pose(T.lift - 0.6, { aB: [-75, -10], aA: [20, -10], lean: 4 }, 0.4).shake(T.lift, 1.2, 1.5);
      show("#wall", T.lift, 0.4);
      Y.pose(T.shout, { aA: [55, -60], cross: true }, 0.3).shake(T.shout + 0.3, 1.0, 1.2);
      show("#snd", T.shout + 0.2, 0.2); tl.fromTo("#snd", { x: -20 }, { x: 0, duration: 0.25, ease: "power3.out" }, T.shout + 0.2); pop("#l-snd", T.sound);
      Y.face(T.breath, "shocked").pose(T.breath, { aA: [18, -8], lean: -3 }, 0.4).shake(T.lungs, 1.6, 1.0);
      inn("#h4b", T.budge + 0.4); pop("#h4c", T.surrounded + 0.6);
    """
    # dot k: hops between random points every 0.35 s until the freeze, then snaps to its lattice slot
    js_z = []
    for k, pts in enumerate(paths):
        steps = [(round(i * HOP, 3), pts[i]) for i in range(len(pts)) if i * HOP < T["dead"]]
        js_z.append(f'tl.fromTo("#m{k}", {{ x: {steps[0][1][0]:.0f}, y: {steps[0][1][1]:.0f} }}, {{ x: {steps[0][1][0]:.0f}, y: {steps[0][1][1]:.0f}, duration: 0.001 }}, 0);')
        for (ta, pa), (tb, pb) in zip(steps, steps[1:]):
            js_z.append(f'tl.fromTo("#m{k}", {{ x: {pa[0]:.0f}, y: {pa[1]:.0f} }}, {{ x: {pb[0]:.0f}, y: {pb[1]:.0f}, duration: {HOP}, ease: "none", immediateRender: false }}, {ta});')
        last = steps[-1]
        lx, ly = lat[k]
        js_z.append(f'tl.fromTo("#m{k}", {{ x: {last[1][0]:.0f}, y: {last[1][1]:.0f} }}, {{ x: {lx - 6}, y: {ly - 6}, duration: 0.45, ease: "power3.out", immediateRender: false }}, T.dead);')
    js = js.replace("__ZIP__", "\n".join(js_z))
    sc.fx(T["wave"] + 0.4, "air_whoosh", 0.5); sc.fx(T["mph"], "click"); sc.fx(T["dead"], "watch_click")
    sc.fx(T["dead"] + 0.4, "bump"); sc.fx(T["dead"] + 0.42, "thud", 0.6); sc.fx(T["cant"], "pill"); sc.fx(T["concrete"], "pill")
    sc.fx(T["lift"] - 0.6, "whoosh", 0.5); sc.fx(T["lift"] + 0.2, "bump", 0.5); sc.fx(T["shout"] + 0.2, "click", 0.5)
    sc.fx(T["breath"] + 0.35, "breath"); sc.fx(T["lungs"] + 0.5, "breath", 0.7)
    for k in range(6):
        sc.fx(T["breath"] + 0.2 + k * 0.85, "heartbeat", 0.5)
    sc.fx(T["budge"], "alarm", 0.5); sc.fx(T["surrounded"] + 0.6, "thud", 0.5)
    sc.write(paper, bp, hud, js)
    return sc


# ================================================================== 5 · Freezing cold, cooking alive
def s5():
    sc = Scene(5); c = sc.c
    sc.cue(blind="if being blind", what="what actually is", jiggle="how fast atoms", hot="fast jiggling", cold="slow jiggling",
           zero="and zero jiggling", absolute="thats absolute zero", c273="negative two hundred", f459="negative four hundred",
           coldest="the coldest", skin="the air touching", popsicle="human popsicle", opposite="except the opposite",
           cool="think about how", furnace="little furnace", watts="hundred watts", normally="normally moving air",
           frozen_t="in frozen time", thermos="perfect thermos", builds="your own body heat", climbs="your core temperature",
           t100="to one hundred", t102="one hundred and two", t105="one hundred and five", overheating="slowly overheating")
    T = sc.T
    hs, hx = 1.45, 1000
    hy = round(900 - 362 * hs)
    atoms = [("aH", 380, 560, DANGER, "HOT", 14), ("aC", 680, 560, COOL, "COLD", 4), ("aZ", 980, 560, LINE, "0 K", 0)]
    air = [(860, 420), (930, 640), (900, 860), (1480, 430), (1560, 640), (1500, 880), (1180, 300), (1620, 300),
           (800, 560), (1640, 780), (1020, 960), (1400, 980), (760, 760), (1700, 520)]
    AIR5 = "".join(f'<div class="air5" id="air{i}" style="position:absolute;left:{x - 13}px;top:{y - 13}px;width:26px;height:26px;'
                   f'border-radius:50%;border:3px solid {LINE};background:rgba(241,245,249,0.08);opacity:0.55"></div>' for i, (x, y) in enumerate(air))
    bp = f"""
      <div class="hd hide" id="h5" style="left:110px;top:160px;font-size:76px;color:{LINE}">TEMPERATURE =</div>
      {pill("p5", 104, 260, "HOW FAST ATOMS JIGGLE", ENERGY, INK, size=48)}
      {"".join(f'<div class="hide" id="{a}" style="position:absolute;left:{x - 40}px;top:{y - 40}px;width:80px;height:80px;border-radius:50%;border:4px solid {col};background:rgba(241,245,249,0.06)"></div><div class="lab hide" id="{a}l" style="left:{x - 60}px;top:{y + 60}px;width:120px;text-align:center;color:{col}">{lab}</div>' for a, x, y, col, lab, _ in atoms)}
      <div class="big hide" id="k0" style="left:110px;top:720px;font-size:120px;color:{COOL}">−273 °C</div>
      <div class="lab hide" id="k0f" style="left:116px;top:850px;color:{COOL};font-size:40px">−459 °F · ABSOLUTE ZERO</div>
      {AIR5}
      {hoodie_svg("you5", hx, hy, hs, world="blueprint")}
      <div id="glow5" style="position:absolute;left:{hx + 40 * hs}px;top:{hy + 60 * hs}px;width:{160 * hs}px;height:{200 * hs}px;border-radius:40%;opacity:0;
           background:radial-gradient(ellipse, rgba(239,68,68,0.65) 0%, rgba(239,68,68,0.2) 45%, rgba(239,68,68,0) 70%)"></div>
      <div id="ice5" style="position:absolute;left:{hx - 60}px;top:{hy - 20}px;width:{240 * hs + 120}px;height:{380 * hs + 40}px;border-radius:60px;border:4px dashed {COOL};opacity:0"></div>
      {"".join(f'<svg class="heat hide" id="hw{i}" style="position:absolute;left:{hx + (60 + i * 40) * hs}px;top:{hy + 170 * hs}px;width:30px;height:120px;overflow:visible" viewBox="0 0 30 120"><path d="M15 110 Q0 90 15 70 Q30 50 15 30 Q0 15 15 0" fill="none" stroke="{DANGER}" stroke-width="5" stroke-linecap="round"/></svg>' for i in range(3))}
      {pill("p-out", 1290, 300, "OUTSIDE: −459 °F (0 K)", COOL, INK, size=38)}
      {pill("p-in", 1290, 375, "INSIDE HOODIE: 105 °F+", DANGER, size=38)}
      <div class="lab hide" id="w100" style="left:{hx - 220}px;top:{hy + 120 * hs}px;color:{ENERGY};font-size:40px">≈100 W</div>
      {pill("p-thermos", 104, 260, "THE PERFECT THERMOS", SLATE, size=48)}
      <div class="cmp hide" id="cmpH" style="left:120px;top:760px;font-size:26px;color:{SLATE}">CORE TEMPERATURE</div>
      <div class="cmp hide" id="cmpN" style="left:120px;top:812px">NORMAL</div>
      <div class="cbar" id="cb0" style="left:400px;top:806px;width:300px;background:{SLATE}"></div>
      <div class="cmp hide" id="cv0" style="left:716px;top:812px;color:{SLATE}">98.6 °F</div>
      <div class="cmp hide" id="cmpT" style="left:120px;top:882px;color:{DANGER}">TRAPPED HEAT</div>
      <div class="cbar" id="cb1" style="left:400px;top:876px;width:420px;background:{DANGER};box-shadow:0 0 18px rgba(239,68,68,0.5)"></div>
      <div class="cmp hide" id="cv1" style="left:836px;top:882px;color:{DANGER}">98.6 °F</div>
      {telemetry("tele5", 1490, 830, 340, 150, "HEART RATE", color=DANGER)}
      <div class="lab hide" id="bpm" style="left:1700px;top:842px;color:{DANGER};font-size:26px">72 BPM</div>
"""
    hud = (hud_html("TRAP 3 / 4", "OXYGEN: LOCKED", DANGER) + status("st-hot", "TEMP: 105°F+", DANGER) +
           src("Absolute zero = 0 K = −273.15 °C = −459.67 °F (SI) · resting body heat ≈ 100 W · temperatures illustrative", "s5"))
    js = """
      startMode("#" + SID + "-b", true); hudWatch([[0, 0]]); hudTo(0, "#F1F5F9");
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.1 });
      B.to(0, { s: 1.0 }, 1.2, "power3.out").to(1.2, { s: 1.03, x: 20 }, T.skin - 1.2, "sine.inOut")
       .to(T.skin, { x: 0, y: 0, s: 1.06 }, 1.4, "power2.inOut").to(T.skin + 1.4, { s: 1.05 }, T.climbs - T.skin - 1.4, "sine.inOut")
       .to(T.climbs, { x: 0, y: 0, s: 1.04 }, 1.2, "power2.inOut");
      const Y = rig("you5"); Y.face(0, "neutral");
      // the air around YOU: gentle jiggling atoms from frame 0, frozen still when the air freezes at "the air touching"
      for (let i = 0; i < 14; i++) { const a = 3 + (i % 3) * 2, per = 0.22 + (i % 4) * 0.05, ph = (i * 0.137) % 0.4;
        for (let t = ph; t < T.skin - per * 2; t += per * 2)
          tl.fromTo("#air" + i, { x: -a, y: a * ((i % 2) ? 1 : -1) }, { x: a, y: -a * ((i % 2) ? 1 : -1), duration: per, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t); }
      tl.fromTo(".air5", { borderColor: "#F1F5F9" }, { borderColor: "#38BDF8", duration: 0.4, immediateRender: false }, T.skin);
      inn("#h5", T.what); pop("#p5", T.jiggle);
      [["aH", 14, 0.06, "hot"], ["aC", 4, 0.22, "cold"], ["aZ", 0, 0.3, "zero"]].forEach(([id, amp, per, k]) => {
        pop("#" + id, T[k]); inn("#" + id + "l", T[k] + 0.2);
        if (amp > 0) for (let t = T[k]; t < T.skin - 0.6; t += per * 2)
          tl.fromTo("#" + id, { x: -amp, y: amp / 2 }, { x: amp, y: -amp / 2, duration: per, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
      });
      pop("#k0", T.c273); inn("#k0f", T.f459);
      hide("#h5, #p5, #aH, #aC, #aZ, #aHl, #aCl, #aZl, #k0, #k0f", T.skin - 0.3, 0.3);
      tl.fromTo("#ice5", { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, T.skin);
      Y.face(T.popsicle, "shocked").shake(T.popsicle, 1.0, 1.5);
      pop("#p-out", T.skin + 0.6); Y.face(T.opposite, "curious");
      pop("#w100", T.watts);
      [0, 1, 2].forEach((i) => { show("#hw" + i, T.normally + i * 0.2, 0.2);
        for (let t = T.normally + i * 0.2; t < T.frozen_t - 1.0; t += 1.2) tl.fromTo("#hw" + i, { y: 0, x: 0, opacity: 1 }, { y: -90, x: 120 + i * 40, opacity: 0, duration: 1.2, ease: "power1.out", immediateRender: false }, t);
        tl.fromTo("#hw" + i, { opacity: 0, y: 0, x: 0 }, { opacity: 1, y: -20, x: 10, duration: 0.4, immediateRender: false }, T.frozen_t + 0.3);
      });
      pop("#p-thermos", T.thermos);
      tl.fromTo("#glow5", { opacity: 0 }, { opacity: 1, duration: (T.overheating - T.builds), ease: "power1.in", immediateRender: false }, T.builds);
      pop("#p-in", T.builds + 0.4); swap("#hud-status", "#st-hot", T.builds + 0.4); Y.face(T.builds + 0.4, "sweating").sweat(T.builds + 0.4, T.overheating + 3);
      ["#cmpH", "#cmpN", "#cmpT"].forEach((s, i) => inn(s, T.climbs - 0.4 + i * 0.1));
      grow("#cb0", 300).to(T.climbs, 300, 0.6, "power3.out"); inn("#cv0", T.climbs + 0.4);
      const cb = grow("#cb1", 420); cb.to(T.climbs + 0.2, 300, 0.6, "power3.out").to(T.t100, 330, 0.6).to(T.t102, 370, 0.6).to(T.t105, 420, 0.8, "power2.out");
      const cv = val(98.6, (v) => document.getElementById("cv1").textContent = (v >= 104.9 ? "105 °F+" : v.toFixed(1) + " °F"));
      inn("#cv1", T.climbs + 0.6); cv.to(T.t100, 100, 0.6).to(T.t102, 102, 0.6).to(T.t105, 105, 0.8);
      inn("#tele5", T.furnace); tl.fromTo("#tele5-wave", { x: 0 }, { x: -2060, duration: T.overheating + 4 - T.furnace, ease: "power1.in" }, T.furnace);
      inn("#bpm", T.furnace + 0.2);
      const bp = val(72, (v) => document.getElementById("bpm").textContent = Math.round(v) + " BPM");
      bp.to(T.builds, 96, 4, "power1.in").to(T.t102, 128, 2).to(T.t105, 148, 2);
    """
    sc.fx(T["what"], "click"); sc.fx(T["jiggle"], "pill"); sc.fx(T["hot"], "click"); sc.fx(T["cold"], "click")
    sc.fx(T["zero"], "click"); sc.fx(T["c273"], "ice"); sc.fx(T["skin"] + 0.05, "ice", 0.7); sc.fx(T["skin"] + 0.6, "pill")
    sc.fx(T["opposite"], "thud", 0.5); sc.fx(T["watts"], "click"); sc.fx(T["thermos"], "pill")
    sc.bed(T["builds"] - 0.3, "steam", 0.8); sc.bed(T["builds"], "heat_drone", 0.6); sc.fx(T["builds"] + 0.4, "pill")
    beats = [T["builds"] + 2 + i * 0.55 for i in range(int((T["overheating"] + 2 - T["builds"] - 2) / 0.55))]
    for i, t in enumerate(beats):
        sc.fx(t, "heartbeat", round(0.25 + 0.3 * i / max(1, len(beats)), 2))
    sc.fx(T["t105"], "alarm", 0.5)
    sc.write("", bp, hud, js)
    return sc


# ================================================================== 6 · Breather scorecard
def s6():
    sc = Scene(6); c = sc.c
    sc.cue(pause="lets pause", blind="blind in", suff="suffocating", over="overheating inside", maxs="maximum survival",
           chair="your chair", nofun="thats no fun", cheat="so lets cheat", bubble="movie-magic bubble", solved="problem solved",
           close="not even close", nuke="walking nuclear bomb")
    T = sc.T
    hx = 1300
    paper = f"""
      <div class="card" id="sc6" style="left:150px;top:170px;width:960px;height:760px;opacity:0"></div>
      <svg id="hg" class="hide" viewBox="0 0 80 110" style="position:absolute;left:196px;top:220px;width:100px;height:138px">
        <path d="M10 6 H70 M10 104 H70 M16 8 Q16 40 40 55 Q64 40 64 8 M16 102 Q16 70 40 55 Q64 70 64 102" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
        <path d="M26 96 Q40 70 54 96 Z" fill="{HOODIE}"/></svg>
      <div class="ct hide" id="sh" style="left:320px;top:228px;font-size:54px;font-weight:900">SURVIVAL SO FAR:</div>
      {pill("s2m", 314, 310, "~2 MINUTES", DANGER, size=78)}
      {"".join(f'<div class="ct hide" id="r{i}" style="left:210px;top:{470 + i * 92}px;font-size:46px">{a} <span style="color:{DANGER}">{b}</span></div>' for i, (a, b) in enumerate([("Blind:", "0.01 s"), ("Suffocating:", "~60 s"), ("Overheating:", "in a frozen room")]))}
      <div class="ct hide" id="r3" style="left:210px;top:780px;font-size:54px;font-weight:900">NO MAGIC → <span style="color:{DANGER}">TRAPPED</span></div>
      <div class="card hide" id="sc6b" style="left:150px;top:170px;width:960px;height:760px"></div>
      {"".join(f'<div class="ct hide" id="m{i}" style="left:220px;top:{280 + i * 118}px;font-size:66px;font-weight:900"><span style="color:{SAFE}">✓</span> {t}</div>' for i, t in enumerate(["SEE", "BREATHE", "WALK AROUND"]))}
      <div class="ct hide" id="nuke" style="left:220px;top:680px;font-size:60px;font-weight:900;color:{DANGER};line-height:1.1">= A WALKING<br>NUCLEAR BOMB</div>
      {pill("mm", 220, 790, "MOVIE MAGIC: ENABLED", ENERGY, INK, size=48)}
      {pill("wait", 220, 790, "WAIT…", DANGER, size=48)}
      {hoodie_svg("you", hx, HOST_Y, HOST_S)}
      <div id="bub" style="position:absolute;left:{hx - 40}px;top:{HOST_Y - 30}px;width:{240 * HOST_S + 80}px;height:{380 * HOST_S + 40}px;border-radius:50%;border:5px solid {ENERGY};opacity:0;background:rgba(245,158,11,0.06)"></div>
"""
    hud = (hud_html("SCORECARD", "TEMP: 105°F+", DANGER) + status("st-crit", "STATUS: CRITICAL", DANGER) +
           f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", false); hudWatch([[0, 0]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.08 }); A.to(0, { s: 1.0 }, 0.8, "power3.out").to(0.8, { s: 1.04, x: -20 }, T.nuke - 0.8, "sine.inOut");
      const Y = rig("you"); Y.face(0, "neutral");
      tl.fromTo("#sc6", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)" }, 0.1);
      tl.fromTo("#hg", { opacity: 0, y: -80 }, { opacity: 1, y: 0, duration: 0.55, ease: "bounce.out" }, T.pause);
      for (let t = T.pause + 1.5; t < T.cheat; t += 2.4) tl.fromTo("#hg", { rotation: 0 }, { rotation: 180, duration: 0.6, ease: "power2.inOut", transformOrigin: "50% 50%", immediateRender: false }, t);
      inn("#sh", T.pause + 0.5); pop("#r0", T.blind); pop("#r1", T.suff); pop("#r2", T.over); pop("#s2m", T.maxs);
      inn("#r3", T.chair); Y.face(T.chair, "sweating");
      Y.face(T.nofun, "curious");
      tl.fromTo("#sc6", { rotationY: 0 }, { rotationY: 90, duration: 0.25, ease: "power2.in", immediateRender: false }, T.cheat);
      hide("#sc6, #hg, #sh, #s2m, #r0, #r1, #r2, #r3", T.cheat + 0.25, 0.01);
      tl.fromTo("#sc6b", { opacity: 0, rotationY: -90 }, { opacity: 1, rotationY: 0, duration: 0.3, ease: "power2.out" }, T.cheat + 0.25);
      pop("#mm", T.cheat + 0.4);
      tl.fromTo("#bub", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)", immediateRender: false }, T.bubble);
      ["m0", "m1", "m2"].forEach((id, i) => pop("#" + id, T.bubble + 0.8 + i * 0.6));
      Y.face(T.solved, "confident").pose(T.solved, { aA: [150, -20], aB: [-150, 20] }, 0.35, "back.out(2)");
      swap("#mm", "#wait", T.close); Y.face(T.close, "shocked").pose(T.close, { aA: [18, -8], aB: [-18, 8] }, 0.3);
      tl.fromTo("#bub", { borderColor: "#F59E0B" }, { borderColor: "#EF4444", duration: 0.2, immediateRender: false }, T.close);
      pop("#nuke", T.nuke); Y.shake(T.nuke, 1.0, 2.5); swap("#hud-status", "#st-crit", T.nuke);
    """
    sc.fx(0.1, "whoosh", 0.6); sc.fx(T["pause"] + 0.3, "pill"); sc.fx(T["blind"], "click"); sc.fx(T["suff"], "click")
    sc.fx(T["over"], "click"); sc.fx(T["maxs"], "pill"); sc.fx(T["cheat"], "whoosh"); sc.fx(T["cheat"] + 0.4, "click")
    sc.fx(T["bubble"], "shimmer", 0.7); sc.fx(T["close"], "alarm", 0.6); sc.fx(T["nuke"], "impact")
    sc.write(paper, "", hud, js)
    return sc


# ================================================================== 7 · The accidental nuke
def s7():
    sc = Scene(7); c = sc.c
    sc.cue(school="basic speed", speed_eq="speed equals", one_m="walk one meter in", frozen_w="now walk one meter",
           tzero="time is zero", divide="divide by zero", infinite="infinite speed", soften="even if we soften",
           light="speed of light", brush="your hand brushes", slam="gets slammed", fuse="fuse together",
           step="every step you take", chain="chain of miniature", nothing="nothing explodes", genius="feel like a genius",
           snack="grab a snack", press="then you press", micro="the very first microsecond", flash="a blinding flash",
           vapor="vaporizing your house", survived="you survived the", play="pressing play")
    T = sc.T
    hs, hx = 1.35, 260
    hy = round(900 - 362 * hs)
    mol = (1020, 560)
    hold = (-95, -5)
    wx, wy = wrist("B", *hold, hx, hy, hs)
    sparks = "".join(f'<path class="spk" d="M{mol[0]} {mol[1]} L{mol[0] + 260 * math.cos(a):.0f} {mol[1] + 260 * math.sin(a):.0f}" stroke="{ENERGY}" stroke-width="4" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1"/>'
                     for a in [k * math.pi / 6 for k in range(12)])
    bp = f"""
      <div class="card" id="fc" style="left:260px;top:170px;width:1300px;height:230px;background:#13203A;border-color:{LINE};opacity:0"></div>
      <div class="hd" id="f1" style="left:260px;top:240px;width:1300px;text-align:center;font-size:88px;color:{LINE}">{words("SPEED = DISTANCE ÷ TIME")}</div>
      <div class="hd hide" id="f2" style="left:260px;top:222px;width:1300px;text-align:center;font-size:126px;color:{LINE}">1 m ÷ 1 s = <span style="color:{SAFE}">1 m/s</span></div>
      <div class="hd hide" id="f3" style="left:260px;top:222px;width:1300px;text-align:center;font-size:126px;color:{LINE}">1 m ÷ <span style="color:{DANGER}">0</span> = <span style="color:{DANGER}">∞</span></div>
      {pill("p99", 1000, 440, "> 99.99% OF LIGHT SPEED", DANGER, size=44)}
      {hoodie_svg("you7", hx, hy, hs, world="blueprint")}
      <svg style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible" data-layout-allow-overflow>
        <circle id="ring" cx="{mol[0]}" cy="{mol[1]}" r="300" fill="none" stroke="{DANGER}" stroke-width="3" stroke-dasharray="14 12" opacity="0"/>
        {sparks}
      </svg>
      <div id="crack" style="position:absolute;left:{mol[0] - 90}px;top:{mol[1] - 90}px;width:180px;height:180px;border-radius:50%;opacity:0;
           background:radial-gradient(circle, rgba(239,68,68,0.85) 0%, rgba(239,68,68,0.3) 45%, rgba(239,68,68,0) 70%)"></div>
      <div id="mol" style="position:absolute;left:{mol[0] - 44}px;top:{mol[1] - 24}px;width:88px;height:48px;opacity:0">
        <div style="position:absolute;left:0;top:0;width:48px;height:48px;border-radius:50%;border:4px solid {LINE};background:rgba(241,245,249,0.12)"></div>
        <div style="position:absolute;left:40px;top:0;width:48px;height:48px;border-radius:50%;border:4px solid {LINE};background:rgba(241,245,249,0.12)"></div></div>
      <div class="lab hide" id="n2" style="left:{mol[0] - 60}px;top:{mol[1] + 40}px;color:{LINE}">N₂</div>
      {leader("k1", [(mol[0] + 30, mol[1] - 20), (1300, 470), (1360, 470)], "1. IMPACT", 1375, 446)}
      {leader("k2", [(mol[0] + 120, mol[1] + 30), (1300, 620), (1360, 620)], "2. FUSION", 1375, 596)}
      {leader("k3", [(mol[0] + 260, mol[1] + 150), (1300, 770), (1360, 770)], "3. SHOCKWAVE (FROZEN)", 1375, 746)}
"""
    px = 1320
    paper = room() + f"""
      {hoodie_svg("you", px, HOST_Y, HOST_S)}
      <div class="lab hide" id="snack" style="left:{px - 160}px;top:{HOST_Y + 330}px;color:{INK};font-size:28px">🥪 SNACK</div>
      <div id="flash" style="position:absolute;inset:0;background:#FFFFFF;opacity:0"></div>
      {"".join(f'<div class="smk" id="smk{i}" style="position:absolute;left:{px + 300 + i * 50}px;top:{HOST_Y + 60}px;width:{70 + i * 12}px;height:{70 + i * 12}px;border-radius:50%;background:#94A3B8;opacity:0"></div>' for i in range(5))}
      <div class="hd" id="l7a" style="left:110px;top:730px;font-size:64px">{words("You survived the time freeze.")}</div>
      <div class="hd" id="l7b" style="left:110px;top:815px;font-size:64px">{words("You just didn’t survive pressing play.", colors={4: DANGER, 5: DANGER})}</div>
      {pill("p-unf", 104, 920, "SURVIVAL ON UNFREEZE: 0.0001 s", DANGER, size=36)}
"""
    hud = (hud_html("TRAP 4 / 4", "STATUS: CRITICAL", DANGER) + status("st-crit", "STATUS: CRITICAL", DANGER) +
           status("st-run", "TIME: RUNNING", DANGER) +
           f'<div class="tagi" style="right:70px;top:1020px">Thought experiment · Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", true); hudTo(0, "#F1F5F9");
      hudWatch([[0, 0], [T.press + 0.1, 0.0001, 0.05]]);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.06 });
      B.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.03 }, T.brush - 1.0, "sine.inOut")
       .to(T.brush, { x: __MX__ - 960 - 120, y: __MY__ - 540, s: 1.6 }, 1.4, "power2.inOut")
       .to(T.fuse + 0.5, { x: 100, y: 40, s: 1.15 }, 1.6, "power2.inOut");
      tl.fromTo("#fc", { opacity: 0, rotationX: 30 }, { opacity: 1, rotationX: 0, duration: 0.5, ease: "power3.out" }, T.school);
      sayLine("#f1", T.f1);
      hide("#f1", T.one_m - 0.15, 0.15); pop("#f2", T.one_m, 0.9); hide("#f2", T.frozen_w - 0.15, 0.15); pop("#f3", T.tzero, 0.9);
      tl.fromTo("#f3", { scale: 1 }, { scale: 1.08, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, T.infinite);
      pop("#p99", T.light);
      hide("#fc, #f3, #p99", T.brush - 0.3, 0.3);
      const Y = rig("you7"); Y.face(0, "curious");
      Y.pose(T.brush - 0.4, { aB: [-95, -5], x: 40 }, 0.9, "power2.inOut");
      show("#mol", T.brush - 0.6, 0.3); inn("#n2", T.brush);
      tl.fromTo("#crack", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1.2, duration: 0.3, ease: "power3.out", immediateRender: false }, T.slam);
      for (let t = T.slam + 0.5; t < T.press; t += 0.8) tl.fromTo("#crack", { scale: 1.0 }, { scale: 1.25, duration: 0.4, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
      tl.fromTo("#mol", { borderColor: "#F1F5F9" }, { x: 6, duration: 0.05, yoyo: true, repeat: 7, immediateRender: false }, T.slam);
      tl.fromTo(".spk", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.6, ease: "power2.out", stagger: 0.04 }, T.fuse);
      tl.fromTo("#ring", { opacity: 0, attr: { r: 60 } }, { opacity: 1, attr: { r: 300 }, duration: 0.5, ease: "power3.out", immediateRender: false }, T.chain);
      const cal = (id, t) => { tl.fromTo("#" + id + "-dot", { opacity: 0 }, { opacity: 1, duration: 0.15 }, t);
        tl.fromTo("#" + id + "-ln", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t); inn("#" + id, t + 0.3); };
      cal("k1", T.slam); cal("k2", T.fuse); cal("k3", T.nothing);
      // back to the room: snack, smile, press play
      irisClose("#" + SID + "-b", T.genius - 0.5, 0.7, 960, 540); hudTo(T.genius - 0.2, "#181A1F");
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.0 }); A.to(T.genius - 0.5, { s: 1.05, x: 20 }, T.press - T.genius, "sine.inOut")
        .to(T.press, { s: 1.15 }, 0.3, "power3.out").to(T.flash + 0.6, { s: 1.0, x: 0 }, 1.0, "power2.out");
      const P = rig("you"); P.face(0, "confident");
      P.pose(T.genius, { aA: [150, -20] }, 0.35, "back.out(2)").pose(T.snack, { aA: [30, -60] }, 0.4); pop("#snack", T.snack);
      P.pose(T.press - 0.2, { aB: [-70, -60] }, 0.25).pose(T.press, { aB: [-62, -40] }, 0.1);
      swap("#hud-status", "#st-run", T.press + 0.1);
      tl.fromTo("#flash", { opacity: 0, backgroundColor: "#FFFFFF" }, { opacity: 1, duration: 0.08, immediateRender: false }, T.micro);
      tl.fromTo("#flash", { backgroundColor: "#FFFFFF" }, { backgroundColor: "#EF4444", duration: 0.5, immediateRender: false }, T.micro + 0.15);
      tl.fromTo("#flash", { opacity: 1 }, { opacity: 0, duration: 0.9, ease: "power2.in", immediateRender: false }, T.vapor + 0.4);
      hide("#snack", T.micro, 0.05);
      P.face(T.vapor + 0.4, "dizzy").pose(T.vapor + 0.4, { aA: [40, -20], aB: [-40, 20], lean: -6 }, 0.3);
      for (let t = T.vapor + 1.4; t < T.play + 2.5; t += 0.7) P.pose(t, { lean: (Math.round((t - T.vapor) / 0.7) % 2) ? 5 : -5 }, 0.7, "sine.inOut");
      [0, 1, 2, 3, 4].forEach((i) => tl.fromTo("#smk" + i, { opacity: 0, y: 0, scale: 0.6 }, { opacity: 0.5, y: -70 - i * 20, scale: 1.3, duration: 3.0, ease: "power1.out", immediateRender: false }, T.vapor + 0.6 + i * 0.25));
      sayLine("#l7a", T.l7a); sayLine("#l7b", T.l7b); pop("#p-unf", T.play + 0.4);
    """.replace("__MX__", str(mol[0])).replace("__MY__", str(mol[1]))
    sc.T["f1"] = [sc.T["speed_eq"], sc.T["speed_eq"] + 0.25, c("distance"), c("divided"), c("by time")]
    sc.T["l7a"] = c.words_of("You survived the time freeze.")
    sc.T["l7b"] = c.words_of("You just didn't survive pressing play.")
    sc.fx(T["school"], "whoosh", 0.6); sc.fx(T["speed_eq"], "click"); sc.fx(T["one_m"], "click"); sc.fx(T["tzero"], "thud", 0.5)
    sc.fx(T["infinite"], "pill"); sc.fx(T["light"], "pill"); sc.fx(T["brush"], "whoosh", 0.5)
    sc.bed(T["slam"] - 0.1, "plasma"); sc.fx(T["slam"], "bump", 0.6); sc.fx(T["fuse"], "signal"); sc.fx(T["chain"], "thud", 0.5)
    sc.fx(T["nothing"] + 0.3, "click"); sc.fx(T["genius"] - 0.3, "zoom", 0.6); sc.fx(T["snack"], "pill")
    sc.fx(T["press"], "watch_click"); sc.fx(T["micro"], "boom"); sc.fx(T["vapor"] + 0.5, "dizzy")
    sc.fx(T["play"] + 0.4, "thud", 0.5)
    sc.write(paper, bp, hud, js)
    return sc


# ================================================================== 8 · The one that works
def s8():
    sc = Scene(8); c = sc.c
    sc.cue(impossible="completely impossible", zero_s="zerosecond", obeys="one version", slow="you slow it down",
           dilation="time dilation", second="one second for", hours="nearly three hours", photons="photons still",
           sunset="moody sunset", air="air molecules still", pool="swimming pool", heat="your body heat",
           crater="glowing crater", infinite="you dont get infinite", mug="catch a falling mug", test="ace a test",
           nap="peaceful nap")
    T = sc.T
    hx = 860
    paper = room() + f"""
      <div id="tint" style="position:absolute;inset:-200px;background:rgba(245,158,11,0.10);opacity:0"></div>
      {hoodie_svg("you", hx, HOST_Y, HOST_S)}
      {mug_svg("mug8", 1262, 584, 62)}
      <div class="card hide" id="dil" style="left:110px;top:230px;width:640px;height:240px"></div>
      <div class="ct hide" id="d1" style="left:150px;top:260px;font-size:40px">1 second for the world</div>
      <div class="ct hide" id="d2" style="left:150px;top:330px;font-size:64px;font-weight:900;color:{HOODIE}">≈ 2.8 hours for you</div>
      <div class="ct hide" id="d3" style="left:150px;top:420px;font-size:26px;color:{SLATE}">Our calculation: 1 s ÷ 0.0001 = 10,000 s</div>
      {"".join(f'<svg class="hide" id="wv{i}" style="position:absolute;left:{hx + 40 + i * 30}px;top:{HOST_Y + 540 + i * 12}px;width:300px;height:30px;overflow:visible" viewBox="0 0 300 30"><path d="M0 15 Q37 0 75 15 T150 15 T225 15 T300 15" fill="none" stroke="{COOL}" stroke-width="4" stroke-linecap="round"/></svg>' for i in range(2))}
      {"".join(f'<svg class="hide" id="hh{i}" style="position:absolute;left:{hx + 130 + i * 50}px;top:{HOST_Y + 140}px;width:30px;height:120px;overflow:visible" viewBox="0 0 30 120"><path d="M15 110 Q0 90 15 70 Q30 50 15 30 Q0 15 15 0" fill="none" stroke="{HOODIE}" stroke-width="5" stroke-linecap="round" opacity="0.7"/></svg>' for i in range(2))}
      {pill("p-crater", 1230, 240, "NO CRATER ✓", SAFE, INK, size=40)}
      {"".join(pill(f"use{i}", x, 880, t, SAFE, INK, size=36) for i, (x, t) in enumerate([(260, "CATCH A FALLING MUG"), (800, "ACE A TEST"), (1120, "TAKE A NAP")]))}
      <div class="tele hide" id="inset" style="left:1490px;top:620px;width:340px;height:190px">
        <div class="tl">LIGHT: STILL ARRIVING</div>
        <svg id="inw" style="position:absolute;left:0;top:40px;width:1400px;height:140px" viewBox="0 0 1400 140">
          <path d="{" ".join(("M" if i == 0 else "L") + f"{i} {70 + 36 * math.sin(i / 40):.1f}" for i in range(0, 1401, 8))}" fill="none" stroke="{DANGER}" stroke-width="3"/></svg></div>
"""
    hud = (hud_html("THE FIX", "TIME SPEED: 0.01%", ENERGY) + status("st-ok", "STATUS: SURVIVABLE", SAFE) +
           src("Time dilation (special & general relativity) is real; 99.99% slow-mo here is a thought experiment · Illustrative", "s8"))
    js = """
      startMode("#" + SID + "-b", false);
      hudWatch([[0, 0], [0.5, (T.nap + 3 - 0.5) * 0.0001, T.nap + 3 - 0.5]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.06 }); A.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.04, x: 20 }, T.mug - 1.0, "sine.inOut")
        .to(T.mug, { x: 60, y: 30, s: 1.08 }, 1.0, "power2.inOut").to(T.nap, { x: 0, y: 0, s: 1.0 }, 1.0, "power2.inOut");
      const Y = rig("you"); Y.face(0, "curious");
      tl.fromTo("#tint", { opacity: 0 }, { opacity: 1, duration: 1.5, immediateRender: false }, T.slow);
      swap("#hud-status", "#st-ok", T.slow + 0.6); Y.face(T.slow, "confident");
      pop("#dil", T.second - 0.3, 0.9); inn("#d1", T.second); pop("#d2", T.hours); inn("#d3", T.hours + 0.6);
      hide("#dil, #d1, #d2, #d3", T.photons - 0.3);
      inn("#inset", T.photons); tl.fromTo("#inw", { x: 0 }, { x: -1060, duration: T.nap + 3 - T.photons, ease: "none" }, T.photons);
      // wading: slow steps across the room, water lines at the shins
      Y.pose(T.air, { x: 220 }, T.heat - T.air, "sine.inOut");
      for (let t = T.air, k = 0; t < T.heat - 0.6; t += 1.2, k++)
        Y.pose(t, k % 2 ? { lA: [-16, 6], lB: [12, 18], lean: 6 } : { lA: [12, 18], lB: [-16, 6], lean: 6 }, 1.2, "sine.inOut");
      Y.pose(T.heat - 0.4, { lA: [2, 0], lB: [-2, 0], lean: 0 }, 0.4);
      [0, 1].forEach((i) => { show("#wv" + i, T.pool - 0.3, 0.3); tl.fromTo("#wv" + i, { x: 0 }, { x: 220, duration: T.heat - T.air, ease: "sine.inOut", immediateRender: false }, T.air);
        hide("#wv" + i, T.heat, 0.4);
        show("#hh" + i, T.heat + 0.1 + i * 0.3, 0.2);
        for (let t = T.heat + 0.1 + i * 0.3; t < T.crater; t += 1.1) tl.fromTo("#hh" + i, { y: 0, opacity: 0.9 }, { y: -110, opacity: 0, duration: 1.1, ease: "power1.out", immediateRender: false }, t); });
      pop("#p-crater", T.crater);
      // the mug falls in slow motion; YOU catch it
      tl.fromTo("#mug8", { rotation: 0, x: 0, y: 0, transformOrigin: "50% 100%" }, { rotation: 60, x: -20, y: 40, duration: T.mug - T.infinite, ease: "power1.in" }, T.infinite);
      tl.fromTo("#mug8", { rotation: 60, x: -20, y: 40 }, { rotation: 0, x: __MDX__, y: __MDY__, duration: 0.5, ease: "power2.out", immediateRender: false }, T.mug + 0.2);
      Y.pose(T.mug, { aB: [-55, -20] }, 0.5, "power2.out");
      pop("#use0", T.mug + 0.3); pop("#use1", T.test); pop("#use2", T.nap);
      Y.face(T.nap, "neutral");
    """
    mwx, mwy = wrist("B", -55, -20, hx + 220, HOST_Y, HOST_S)
    js = js.replace("__MDX__", str(round(mwx - 31 - 1262))).replace("__MDY__", str(round(mwy - 30 - 584)))
    sc.fx(T["impossible"], "click"); sc.fx(T["slow"], "rewind"); sc.fx(T["slow"] + 0.6, "pill"); sc.fx(T["hours"], "pill")
    sc.fx(T["photons"], "click"); sc.fx(T["pool"] - 0.2, "wade"); sc.fx(T["pool"] + 1.0, "wade", 0.7)
    sc.fx(T["crater"], "pill"); sc.fx(T["mug"] + 0.65, "clink"); sc.fx(T["mug"] + 0.3, "pill", 0.6)
    sc.fx(T["test"], "pill", 0.6); sc.fx(T["nap"], "glass_ring", 0.7)
    sc.write(paper, "", hud, js)
    return sc


# ================================================================== 9 · Final scorecard
def s9():
    sc = Scene(9); c = sc.c
    sc.cue(skip="skip the time freeze", true_="true frozen time", three="three seconds", slow="ninetynine point nine nine",
           enjoy="enjoy the coffee")
    T = sc.T
    hx = 1430
    paper = f"""
      <div class="card" id="c9" style="left:130px;top:300px;width:1180px;height:330px"></div>
      <div class="ct hide" id="c9a" style="left:190px;top:350px;font-size:44px;font-weight:900">TRUE TIME FREEZE</div>
      {pill("c9ap", 190, 420, "3 SECONDS", DANGER, size=60)}
      <div class="ct hide" id="c9as" style="left:190px;top:530px;font-size:30px;color:{SLATE}">blind → trapped → nuclear</div>
      <div style="position:absolute;left:720px;top:340px;width:4px;height:250px;background:{TAN}"></div>
      <div class="ct hide" id="c9b" style="left:770px;top:350px;font-size:44px;font-weight:900">99.99% SLOW-MO</div>
      {pill("c9bp", 770, 420, "SURVIVABLE", SAFE, INK, size=60)}
      <div class="ct hide" id="c9bs" style="left:770px;top:530px;font-size:30px;color:{SLATE}">and you keep the coffee</div>
      {hoodie_svg("you", hx, HOST_Y, HOST_S)}
"""
    hold = (-150, -45)
    wx, wy = wrist("B", -128, -40, hx, HOST_Y, HOST_S)
    paper += mug_svg("mug9", round(wx - 30), round(wy - 40), 60)
    hud = (hud_html("VERDICT", "TIME: RUNNING", SAFE) + f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')
    js = """
      startMode("#" + SID + "-b", false);
      hudWatch([[0, 0], [0, __DUR__, __DUR__]]);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.06 }); A.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.03, x: -10 }, __DUR__ - 1.0, "sine.inOut");
      tl.fromTo("#c9", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)" }, 0.1);
      const Y = rig("you"); Y.face(0, "confident").pose(0, { aB: [-128, -40], cross: true }, 0.001, "none");
      inn("#c9a", T.true_); pop("#c9ap", T.three); inn("#c9as", T.three + 0.6);
      inn("#c9b", T.slow); pop("#c9bp", T.enjoy - 0.6); inn("#c9bs", T.enjoy);
      // sip + nod
      tl.fromTo("#mug9", { rotation: 0, transformOrigin: "30% 80%" }, { rotation: -25, duration: 0.4, yoyo: true, repeat: 1, repeatDelay: 0.6, ease: "power2.inOut" }, T.enjoy + 0.3);
      Y.pose(T.enjoy + 1.9, { lean: 4 }, 0.3, "sine.inOut").pose(T.enjoy + 2.2, { lean: 0 }, 0.3, "sine.inOut").pose(T.enjoy + 2.5, { lean: 3 }, 0.3, "sine.inOut").pose(T.enjoy + 2.8, { lean: 0 }, 0.3, "sine.inOut");
    """.replace("__DUR__", str(sc.dur))
    sc.fx(0.1, "whoosh", 0.6); sc.fx(T["three"], "pill"); sc.fx(T["enjoy"] - 0.6, "pill"); sc.fx(T["enjoy"] + 0.6, "sip")
    sc.fx(sc.dur - 2.2, "end_swoosh", 0.6)
    sc.write(paper, "", hud, js)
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
