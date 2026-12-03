#!/usr/bin/env python3
"""Build Video #3 "Salesforce Has a Strange Problem" on the v2 look from Daniel's word timestamps.

python build.py  ->  compositions/s1..s8.html + index.html (voiceover + SFX clips)
Every cue is a word Daniel says (assets/vo_words.json); re-running re-syncs everything.
"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "hf"))
sys.path.insert(0, os.path.join(HERE, "..", "02-agents-cost"))
from v2 import (scene_doc, root_doc, sfx_tags, copy_sfx, flow_svg, DOC_CSS, DOC_JS,   # noqa: E402
                doc_card, badge, words_html, cam_plan)
from stickman import stickman_svg, STICKMAN_CSS, RIG_JS                                # noqa: E402
from build_lib import Cues                                                             # noqa: E402

VO = json.load(open(os.path.join(HERE, "assets/vo_words.json")))
WORDS, BEATS = VO["words"], VO["beats"]
NSC = len(BEATS)
LEAD, END_HOLD = 0.45, 5.0
starts = [0.0] + [round(b["start"] - LEAD, 3) for b in BEATS[1:]]
total = round(VO["duration"] + END_HOLD, 2)
ends = starts[1:] + [total]
SFX_EVENTS = []
SF, HS, FIN = "#00a1e0", "#ff7a59", "#f4f4f5"
GRN, RED, GRY, INKC = "#4cc38a", "#e5484d", "#77777b", "#ece8df"

EXTRA_CSS = """
.ptag { position: absolute; padding: 12px 22px; border-radius: 10px; background: #1a1b1e; border: 3px solid #3a3b3f;
        font-size: 34px; font-weight: 900; white-space: nowrap; transform-origin: 50% -46px; font-variant-numeric: tabular-nums; }
.ptag::before { content: ""; position: absolute; left: 50%; top: -46px; height: 43px; border-left: 3px solid #55565b; }
.ptag::after { content: ""; position: absolute; left: calc(50% - 8px); top: -56px; width: 13px; height: 13px; border-radius: 50%;
        border: 3px solid #77777b; }
.ptag small { display: block; font-size: 28px; font-weight: 600; color: #77777b; }
.dtag { position: absolute; padding: 4px 10px; border-radius: 6px; background: #1a1b1e; border: 2px solid #3a3b3f;
        font-size: 28px; font-weight: 800; white-space: nowrap; font-variant-numeric: tabular-nums; }
.desk { position: absolute; height: 16px; border-radius: 4px; background: #2a2b2e; }
.stamp { position: absolute; border: 5px solid #e5484d; color: #e5484d; font-size: 40px; font-weight: 900; padding: 6px 18px;
         border-radius: 8px; letter-spacing: 0.04em; white-space: nowrap; transform: rotate(-8deg); }
.strike { position: absolute; height: 5px; background: #e5484d; border-radius: 3px; transform-origin: 0 50%; }
.post { position: absolute; background: #17181b; border: 2px solid #2a2b2e; border-radius: 14px; padding: 26px 32px;
        box-shadow: 0 30px 60px rgba(0,0,0,0.45); }
.post .sub { font-size: 28px; color: #77777b; font-weight: 700; }
.post .ttl { font-size: 52px; font-weight: 900; margin-top: 10px; }
.chip { position: absolute; padding: 10px 22px; border-radius: 30px; border: 3px solid #3a3b3f; background: #1a1b1e;
        font-size: 30px; font-weight: 800; white-space: nowrap; }
.rcpt { position: absolute; width: 190px; border-radius: 6px 6px 0 0;
        background: repeating-linear-gradient(180deg, #ece8df 0 10px, #111214 10px 13px); clip-path: inset(100% 0 0 0); }
"""
CSS = STICKMAN_CSS + DOC_CSS + EXTRA_CSS
JS_BASE = RIG_JS + DOC_JS + r"""
// hanging price tag: swings in on its hook, then settles
const swing = (sel, t) => { inn(sel, t); tl.fromTo(sel, { rotation: -16 }, { rotation: 0, duration: 1.4, ease: "elastic.out(1, 0.35)", immediateRender: false }, t); };
// gentle idle sway (micro-motion) for tags already on screen
const sway = (sel, t0, t1) => { for (let t = t0; t < t1 - 1.2; t += 2.4) tl.fromTo(sel, { rotation: 0 }, { rotation: 2.5, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 1, immediateRender: false }, t); };
const strike = (sel, t) => tl.fromTo(sel, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power3.out" }, t);
const turn = (sel, t, a, b, d, ox, oy) => tl.fromTo(sel, { rotation: a, svgOrigin: ox + " " + oy }, { rotation: b, svgOrigin: ox + " " + oy, duration: d || 0.8, ease: "power2.inOut", immediateRender: false }, t);
const drop = (sel, t, dy) => tl.fromTo(sel, { y: 0, opacity: 1 }, { y: dy || 80, opacity: 0, duration: 0.45, ease: "power2.in", immediateRender: false }, t);
const pop = (sel, t) => { inn(sel, t); tl.fromTo(sel, { scale: 0.6 }, { scale: 1, duration: 0.45, ease: "back.out(2.5)", immediateRender: false }, t); };
"""


def H(hid, x, text, top=120, hide=True, size=76, w=1520):
    return (f'<h1 class="h{" hide" if hide else ""}" id="{hid}" style="left:{x + 200}px;top:{top}px;'
            f'font-size:{size}px;width:{w}px">{text}</h1>')


def SRC(sid_, x, text, top=1000):
    return f'<div class="tag hide" id="{sid_}" style="left:{x + 200}px;top:{top}px;width:1520px;font-size:28px">{text}</div>'


def fig(pid, x, y, scale, tie="host", label=None):
    return stickman_svg(pid, x, y, scale, label, tie=tie)


def ptag(tid, x, y, html, color="#3a3b3f", hide=True, extra=""):
    return f'<div class="ptag{" hide" if hide else ""}" id="{tid}" style="left:{x}px;top:{y}px;border-color:{color};{extra}">{html}</div>'


def chip(cid, x, y, text, color="#3a3b3f", extra=""):
    return f'<div class="chip hide" id="{cid}" style="left:{x}px;top:{y}px;border-color:{color};{extra}">{text}</div>'


def dial_svg(did, x, y, label, color, scale=1.0):
    """Analogue meter: needle #{did}-n rotates about (0,0); -70 = low, +70 = high."""
    w, h = round(320 * scale), round(230 * scale)
    ticks = "".join(f'<line x1="{round(130 * math.sin(math.radians(a)), 1)}" y1="{round(-130 * math.cos(math.radians(a)), 1)}" '
                    f'x2="{round(112 * math.sin(math.radians(a)), 1)}" y2="{round(-112 * math.cos(math.radians(a)), 1)}" '
                    f'stroke="#55565b" stroke-width="4" stroke-linecap="round"/>' for a in range(-70, 71, 20))
    return (f'<svg class="hide" id="{did}" viewBox="-160 -160 320 230" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:visible">'
            f'<path d="M-140 0 A140 140 0 0 1 140 0" fill="none" stroke="#3a3b3f" stroke-width="10" stroke-linecap="round"/>{ticks}'
            f'<line id="{did}-n" x1="0" y1="0" x2="0" y2="-118" stroke="{color}" stroke-width="8" stroke-linecap="round"/>'
            f'<circle r="14" fill="{color}"/>'
            f'<text y="58" text-anchor="middle" font-family="Inter" font-size="32" font-weight="800" fill="#ece8df">{label}</text></svg>')


DESKS = [(1010 + (i % 5) * 158, 300 + (i // 5) * 300) for i in range(10)]


def office(p, tags_hide=False, tag_txt="$195/mo"):
    """Ten desks with a small stickman each and a hanging price tag (two rows of five)."""
    out = ""
    for i, (x, y) in enumerate(DESKS):
        out += fig(f"{p}-w{i}", x, y, 0.42)
        out += f'<div class="desk" style="left:{x - 6}px;top:{y + 112}px;width:112px"></div>'
        out += (f'<div class="dtag{" hide" if tags_hide else ""}" id="{p}-t{i}" style="left:{x + 2}px;top:{y + 176}px">'
                f'{tag_txt}</div>')
    return out


class Scene:
    def __init__(self, n):
        self.n, self.sid = n, f"s{n}"
        self.t0, self.dur = starts[n - 1], round(ends[n - 1] - starts[n - 1], 3)
        self.c = Cues(WORDS, n, self.t0)

    def sfx(self, t, name):
        if 0 <= t < self.dur:
            SFX_EVENTS.append((round(self.t0 + t, 3), name))


def write(sc, world, js, stations, nst):
    cam = cam_plan(stations, sc.dur).replace("SID", json.dumps(sc.sid))
    if sc.n == 1:   # the first frame is the thumbnail: no entrance whip
        cam = cam.replace(f'const cam = camera("{sc.sid}", {{ x: -380, y: 0, s: 1 }});',
                          f'const cam = camera("{sc.sid}", {{ x: 0, y: 0, s: 1 }});')
    for t, _ in stations:
        sc.sfx(t + 0.05, "whoosh" if (int(t) % 2) else "whoosh2")
    if sc.n > 1:
        sc.sfx(0.0, "whoosh2")
    m = re.search(r"const T = (\{.*?\});\n", js)
    cues = json.loads(m.group(1)) if m else {}
    js = js.replace(m.group(0), "") if m else js
    if sc.n == NSC:   # last scene holds the closing line: no exit whip
        cam = "\n".join(cam.splitlines()[:-1])
    doc = scene_doc(sc.sid, CSS, world, JS_BASE + cam + "\n" + js, cues=cues, world_w=1920 * nst)
    open(os.path.join(HERE, f"compositions/{sc.sid}.html"), "w").write(doc)


# ====================================================================== 1 the empty chairs
def s1():
    sc = Scene(1); c = sc.c
    T = dict(team=c("customer support team"), charges=c("salesforce charges"), n195=c("ninety-five"),
             seat=c("that's called a seat"), tenseats=c("ten seats comes"), n1950=c("nineteen hundred"),
             agent=c("ai agent"), easy=c("easy tickets"), medium=c("medium ones"), most=c("most of them"),
             year=c("a year later"), nine=c("watched nine"), quiet=c("go quiet"), strange=c("very strange problem"),
             better=c("the better its product"), less=c("the less its customers pay"), so=c("so salesforce did"),
             shop=c("went shopping"), bought=c("what it bought"), bill=c("software bill"), job=c("for your job"))
    pk = "".join(f'<div class="packet hide" id="s1-k{i}" style="font-size:28px;padding:4px 10px">✓</div>' for i in range(9))
    bag = ('<svg class="hide" id="s1-bag" viewBox="0 0 160 170" style="position:absolute;left:2760px;top:420px;width:200px;height:212px">'
           '<path d="M45 55 V40 a35 35 0 0 1 70 0 V55" fill="none" stroke="#ece8df" stroke-width="8" stroke-linecap="round"/>'
           '<rect x="14" y="55" width="132" height="108" rx="12" fill="#1a1b1e" stroke="#00a1e0" stroke-width="6"/>'
           '<text x="80" y="128" text-anchor="middle" font-family="Inter" font-weight="900" font-size="54" fill="#4cc38a">$</text></svg>')
    world = f"""
      {H("s1-h", 0, "Its customers need fewer humans.", hide=False)}
      {office("s1")}
      <div class="lbl hide" id="s1-l195" style="left:200px;top:300px">Service Cloud · Core edition</div>
      <div class="big hide" id="s1-big" style="left:200px;top:345px">$195</div>
      <div class="lbl hide" id="s1-per" style="left:200px;top:525px">per user, per month = <b>one seat</b></div>
      <div class="tag hide" id="s1-calc" style="left:200px;top:580px">Our calculation: 10 × $195</div>
      <div class="tag hide" id="s1-left" style="left:200px;top:580px">One seat left: $195/mo · Illustrative</div>
      <div class="tag hide" id="s1-ill" style="left:1010px;top:900px">Illustrative scenario</div>
      {fig("s1-host", 330, 620, 0.85)}
      {pk}
      {SRC("s1-src", 0, "Source: salesforce.com, Service Cloud pricing: Core $195 per user/month, billed annually (Dec 2026)")}

      {H("s1-h2", 1920, "So Salesforce went shopping.")}
      {fig("s1-sf", 2400, 380, 1.05, SF, "Salesforce")}
      {bag}
      {chip("s1-c1", 3080, 420, "what it bought")}
      {chip("s1-c2", 3080, 520, "your company’s software bill")}
      {chip("s1-c3", 3080, 620, "your job", RED)}
      {fig("s1-host2", 3150, 690, 0.6)}
    """
    arcs = []
    for i in range(1, 10):
        x, y = DESKS[i]
        arcs.append((x + 50, y + 90))
    t_k = [T["easy"], T["easy"] + 0.3, T["easy"] + 0.6, T["medium"], T["medium"] + 0.3, T["medium"] + 0.6,
           T["most"], T["most"] + 0.25, T["most"] + 0.5]
    fades = [round(T["year"] + 0.5 + i * 0.32, 3) for i in range(9)]
    js = f"""
      const T = {json.dumps(T)};
      const A = {json.dumps(arcs)}, TK = {json.dumps(t_k)}, FD = {json.dumps(fades)};
      inn(["#s1-l195", "#s1-src"], T.charges); inn("#s1-big", T.n195 - 0.1);
      const bg = document.getElementById("s1-big");
      inn("#s1-per", T.seat);
      inn("#s1-calc", T.n1950 - 0.2);
      counter("#s1-big", (v) => "$" + Math.round(v).toLocaleString("en-US")).to(T.n195 - 0.1, 195, 0.01, "none")
        .to(T.n1950 - 0.1, 1950, 1.2, "power2.out");
      tl.fromTo("#s1-per", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, immediateRender: false }}, T.n1950 - 0.3);
      const W0 = rig("s1-w0");
      W0.prop(T.agent, "laptop").face(T.agent, "confident");
      glow("#s1-t0", T.agent, INK);
      for (let i = 0; i < 9; i++) {{
        const [tx, ty] = A[i];
        const P = packet("s1-k" + i, (u) => [1060 + (tx - 1060) * u, 390 + (ty - 390) * u - Math.sin(u * Math.PI) * 110], 40, 44);
        inn("#s1-k" + i, TK[i]); P.to(TK[i], 1, 0.7, "power1.inOut"); out("#s1-k" + i, TK[i] + 0.75);
      }}
      for (let i = 0; i < 9; i++) {{
        tl.fromTo("#s1-w" + (i + 1) + "-svg", {{ opacity: 1 }}, {{ opacity: 0.12, duration: 0.3, immediateRender: false }}, FD[i]);
        drop("#s1-t" + (i + 1), FD[i] + 0.1, 70);
      }}
      inn("#s1-ill", T.year); out("#s1-calc", T.quiet); inn("#s1-left", T.quiet + 0.6);
      tint("#s1-big", T.quiet, INK, RED);
      counter("#s1-big", (v) => "$" + Math.round(v).toLocaleString("en-US")).to(T.quiet, 1950, 0.01, "none").to(T.quiet + 0.05, 195, 1.0, "power2.inOut");
      const Hh = rig("s1-host");
      Hh.face(T.agent, "confident").pose(T.agent, {{ aB: [-100, -10] }}, 0.5)
        .face(T.quiet, "shocked").pose(T.quiet, {{ aA: [140, -30], aB: [-140, 30] }}, 0.25, "back.out(2)")
        .face(T.less, "confused").pose(T.less, {{ aA: [55, -95], aB: [-55, 95] }}, 0.5);
      // station B
      inn("#s1-h2", T.so + 0.3);
      const S = rig("s1-sf"); S.face(T.so + 0.6, "confident").pose(T.shop, {{ aB: [-80, 0] }}, 0.4);
      pop("#s1-bag", T.shop);
      inn("#s1-c1", T.bought); inn("#s1-c2", T.bill); inn("#s1-c3", T.job);
      rig("s1-host2").face(T.bill, "confused").face(T.job, "sweating").sweat(T.job, {sc.dur - 0.4});
    """
    sc.sfx(T["n195"], "click"); sc.sfx(T["n1950"], "click2"); sc.sfx(T["agent"], "pop")
    for t in t_k[::3]:
        sc.sfx(t + 0.7, "pop")
    for i, t in enumerate(fades):
        sc.sfx(t, "thud" if i == 8 else "click2")
    sc.sfx(T["shop"], "pop"); sc.sfx(T["bill"], "click"); sc.sfx(T["job"], "click2")
    write(sc, world, js, [(T["so"] - 0.3, 1)], 2)


# ====================================================================== 2 the seat machine
def s2():
    sc = Scene(2); c = sc.c
    T = dict(formula=c("one simple formula"), t25=c("twenty-five dollars"), t550=c("five hundred and fifty"),
             between=c("everything in between"), every=c("every person who logs in"), bill=c("every seat is a bill"),
             engine=c("hiring was the engine"), rep=c("adds a support rep"), seat1=c("salesforce adds a seat"),
             office=c("opens a new office"), fifty=c("salesforce adds fifty"), beautiful=c("beautiful"),
             grew=c("revenue grew"), you=c("for you it meant"), line=c("line in the budget"), hired=c("the day it hired you"),
             decades=c("for two decades"), itself=c("doing the work itself"))
    T["say"] = c.words_of("Price, times people.")
    K = 2.0
    rows = [("Starter Suite", 25, True), ("Pro Suite", 100, False), ("Core", 195, False), ("Advanced", 395, False), ("Max", 550, True)]
    rh = ""
    for i, (n, v, hi) in enumerate(rows):
        y = 470 + i * 100
        rh += (f'<div class="lbl hide s2-rl" style="left:200px;top:{y + 16}px;{"color:#ece8df" if hi else ""}">{n}</div>'
               f'<div class="bar" id="s2-r{i}" style="left:480px;top:{y}px;width:{round(v * K)}px;height:76px;background:{INKC if hi else "#3a3b3f"}"></div>'
               f'<div class="val hide" id="s2-v{i}" style="left:500px;top:{y + 14}px;font-size:44px;{"" if hi else "color:#77777b"}">${v}</div>')
    seats = "".join(f'<div class="dtag hide s2-seat" id="s2-s{i}" style="left:{3280 + (i % 3) * 120}px;top:{780 - (i // 3) * 54}px">+1 seat</div>' for i in range(12))
    world = f"""
      <div class="cap" id="s2-f" style="left:200px;top:130px;font-size:120px;font-weight:900;letter-spacing:-0.02em">{words_html("PRICE × PEOPLE", "w hide", {0: "green", 2: "green"})}</div>
      <div class="lbl hide" id="s2-lt" style="left:200px;top:400px">Service Cloud editions · list price per user, per month</div>
      {rh}
      {fig("s2-host", 1520, 560, 0.8)}
      {SRC("s2-src", 0, "Source: salesforce.com, Service Cloud pricing (list prices per user/month, billed annually, Dec 2026)")}

      {H("s2-h2", 1920, "Hiring was the engine")}
      <div class="node hide" id="s2-co" style="left:2120px;top:300px;width:340px;height:90px">Customer company</div>
      {fig("s2-rep", 2160, 470, 0.7, "host", "new support rep")}
      <div class="node hide" id="s2-off" style="left:2560px;top:500px;width:420px;height:200px;flex-direction:column">New office<br><span style="color:#77777b;font-size:28px">50 people</span></div>
      {flow_svg("s2", [("s2-fa", "M2330 560 C2700 360 3000 360 3260 520", GRN, None), ("s2-fb", "M2980 600 C3100 600 3160 620 3260 640", GRN, None)], w=5760)}
      {seats}
      <div class="cap hide" id="s2-cnt" style="left:3280px;top:300px">Salesforce seats: <span id="s2-n" class="green">10</span></div>
      <div class="tag hide" id="s2-ill" style="left:3280px;top:380px">Illustrative</div>
      <div class="cap hide" id="s2-grew" style="left:2120px;top:880px;width:1500px"><span class="green">Revenue grew as the customer grew</span> · nothing new to sell</div>

      {H("s2-h3", 3840, "A line in the budget")}
      <svg class="hide" id="s2-ch" viewBox="0 0 1000 420" style="position:absolute;left:4040px;top:330px;width:1000px;height:420px;overflow:visible">
        <line x1="0" y1="400" x2="1000" y2="400" stroke="#3a3b3f" stroke-width="3"/>
        <path id="s2-step" d="M0 340 H180 V300 H360 V260 H520 V200 H700 V150 H860 V90 H1000" fill="none" stroke="#e5484d" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
        <text x="0" y="450" font-family="Inter" font-size="28" fill="#77777b">software bill, by month · each step = one hire</text></svg>
      <div class="tag hide" id="s2-ill2" style="left:4040px;top:820px">Illustrative</div>
      {fig("s2-you", 5180, 400, 1.0, "host", "you")}
      <div class="packet hide" id="s2-yt" style="background:#ece8df;box-shadow:none;font-size:28px">+1 seat</div>
    """
    seat_t = [T["seat1"]] + [round(T["fifty"] + 0.12 * i, 3) for i in range(11)]
    js = f"""
      const T = {json.dumps(T)};
      inn("#s2-f .w", T.formula + 0.2, 0.15); say("#s2-f .w", T.say);
      inn(["#s2-lt", ".s2-rl", "#s2-src"], T.t25 - 0.4, 0.05);
      {"".join(f'inn("#s2-v{i}", T.t25 - 0.2); grow("#s2-r{i}", {round(v * K)}, "#s2-v{i}").to({"T.t25" if i == 0 else ("T.t550" if i == 4 else "T.between")} + {0 if i in (0, 4) else (i - 1) * 0.15}, {round(v * K)}, 0.8, "expo.out");' for i, (n, v, hi) in enumerate(rows))}
      const H = rig("s2-host");
      H.face(T.t550, "shocked").pose(T.t550, {{ aB: [-150, -40] }}, 0.4).face(T.bill, "confident").pose(T.bill, {{ aB: [-20, 8] }}, 0.5);
      // station B
      inn(["#s2-h2", "#s2-co", "#s2-cnt", "#s2-ill"], T.engine + 0.3, 0.1);
      inn(["#s2-rep-svg", "#s2-rep-label"], T.rep, 0.05);
      draw("#s2-fa", T.rep + 0.3, 0.8);
      pop("#s2-s0", T.seat1); counter("#s2-n", (v) => Math.round(v)).to(T.seat1, 11, 0.3, "none");
      pop("#s2-off", T.office); draw("#s2-fb", T.office + 0.3, 0.6);
      inn(".s2-seat:not(#s2-s0)", T.fifty, 0.12);
      counter("#s2-n", (v) => Math.round(v)).to(T.fifty, 61, 1.3, "power2.out");
      rig("s2-rep").face(T.rep, "confident").pose(T.rep + 0.2, {{ aB: [-80, 0] }}, 0.4);
      inn("#s2-grew", T.grew);
      // station C
      inn(["#s2-h3", "#s2-ch", "#s2-ill2"], T.you + 0.3, 0.1);
      tl.fromTo("#s2-step", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 3.0, ease: "none" }}, T.line);
      const Y = rig("s2-you");
      const P = packet("s2-yt", (u) => [5040 + u * 260, 300 + u * 230 - Math.sin(u * Math.PI) * 140], 110, 44);
      inn("#s2-yt", T.hired); P.to(T.hired, 1, 0.8, "power2.in");
      Y.face(T.line, "confident").face(T.hired + 0.8, "shocked").pose(T.hired + 0.8, {{ aA: [150, 30] , aB: [-150, -30] }}, 0.3, "back.out(2)")
       .face(T.decades, "neutral").pose(T.decades, {{ aA: [20, -8], aB: [-20, 8] }}, 0.5)
       .prop(T.itself, "laptop").face(T.itself, "confused");
    """
    sc.sfx(T["formula"] + 0.2, "click"); sc.sfx(T["t25"], "click"); sc.sfx(T["t550"], "click2")
    sc.sfx(T["seat1"], "pop"); sc.sfx(T["office"], "click"); sc.sfx(T["fifty"], "pop"); sc.sfx(T["hired"] + 0.8, "pop")
    sc.sfx(T["itself"], "click2")
    write(sc, world, js, [(T["engine"] - 0.2, 1), (T["you"] - 0.2, 2)], 3)


# ====================================================================== 3 a product that works too well
def s3():
    sc = Scene(3); c = sc.c
    T = dict(prob=c("here's the problem"), left=c("on one side"), right=c("on the other side"), push=c("push one up"),
             charge=c("people are the thing"), smarter=c("makes its agent smarter"), fewer=c("case for fewer seats"),
             imagine=c("imagine a car maker"), never=c("never breaks down"), great=c("great car"),
             terrible=c("terrible business model"), saw=c("salesforce saw this coming"), may=c("in may"),
             flex=c("flex credits"), words=c("in its own words"), cons=c("consumption-based"),
             founders=c("software founders"), reddit=c("reddit's saas forum"), dead=c("is saas dead"),
             isnt=c("it isn't dead"), broken=c("meter is broken"), racing=c("racing to install"))
    T["say1"] = c.words_of("Great car. Terrible business model.")
    T["say2"] = c.words_of("Stop counting people. Start counting work.")
    seesaw = f"""<svg id="s3-ss" viewBox="0 0 1400 460" style="position:absolute;left:260px;top:330px;width:1400px;height:460px;overflow:visible">
        <path d="M700 330 L770 450 H630 Z" fill="#2a2b2e" stroke="#3a3b3f" stroke-width="4"/>
        <g id="s3-pl">
          <rect x="80" y="316" width="1240" height="16" rx="8" fill="#ece8df"/>
          <rect x="80" y="196" width="420" height="110" rx="10" fill="#1a1b1e" stroke="{GRN}" stroke-width="4"/>
          <text x="290" y="262" text-anchor="middle" font-family="Inter" font-size="34" font-weight="800" fill="#ece8df">How well the AI works</text>
          <rect x="900" y="196" width="420" height="110" rx="10" fill="#1a1b1e" stroke="{RED}" stroke-width="4"/>
          <text x="1110" y="262" text-anchor="middle" font-family="Inter" font-size="34" font-weight="800" fill="#ece8df">Seats you need</text>
          <g id="s3-dl" opacity="0"><rect x="1050" y="120" width="120" height="60" rx="8" fill="{RED}"/>
          <text x="1110" y="162" text-anchor="middle" font-family="Inter" font-size="34" font-weight="900" fill="#111214">$ $ $</text></g>
        </g></svg>"""
    car = f"""<svg class="hide" id="s3-car" viewBox="0 0 520 240" style="position:absolute;left:2140px;top:470px;width:620px;height:286px">
        <path d="M30 170 V120 Q40 90 90 88 L150 40 Q170 26 200 26 H330 Q360 26 380 44 L430 88 Q490 92 500 130 V170 Z" fill="#1a1b1e" stroke="#ece8df" stroke-width="7" stroke-linejoin="round"/>
        <circle cx="130" cy="178" r="38" fill="#111214" stroke="#ece8df" stroke-width="7"/><circle cx="400" cy="178" r="38" fill="#111214" stroke="#ece8df" stroke-width="7"/></svg>"""
    world = f"""
      {H("s3-h", 0, "A product that works too well")}
      {seesaw}
      <div class="lbl hide" id="s3-up" style="left:340px;top:820px"><b class="green">↑ better AI</b></div>
      <div class="lbl hide" id="s3-dn" style="left:1250px;top:820px"><b class="red">↓ fewer seats</b></div>
      <div class="tag hide" id="s3-ill" style="left:200px;top:1000px">Illustrative</div>

      {H("s3-h2", 1920, "Paid per mechanic")}
      {car}
      <div class="chip hide" id="s3-nb" style="left:2300px;top:420px;border-color:{GRN}">✓ never breaks</div>
      {fig("s3-mech", 2860, 420, 1.0, "host", "mechanic")}
      {ptag("s3-pay", 3260, 420, '$ per repair', GRN)}
      <div class="cap" id="s3-c1" style="left:2120px;top:850px;font-size:64px;font-weight:900;width:1500px">{words_html("Great car. Terrible business model.", "w hide", {2: "red", 3: "red", 4: "red"})}</div>

      {H("s3-h3", 3840, "May 2025: Flex Credits")}
      {doc_card("s3-doc", 4040, 300, 1300, "Salesforce Newsroom", "May 15, 2025",
                ["Now, Salesforce introduces Flex Credits … [[a consumption-based model that aligns cost with business outcomes|s3-m1]]."])}
      <div class="cap" id="s3-c2" style="left:4040px;top:640px;font-size:64px;font-weight:900;width:1500px">{words_html("Stop counting people. Start counting work.", "w hide", {2: "red", 6: "green"})}</div>
      {SRC("s3-src", 3840, "Source: Salesforce press release, “Agentforce flexible pricing”, May 15, 2025")}

      {H("s3-h4", 5760, "Is SaaS dead?")}
      <div class="post hide" id="s3-post" style="left:5960px;top:300px;width:900px"><div class="sub">r/SaaS · Nov 24, 2026</div><div class="ttl">Is SaaS dead because of AI?</div></div>
      <div class="tag hide" id="s3-com" style="left:5960px;top:510px">community discussion, not a source of fact</div>
      {dial_svg("s3-meter", 7000, 300, "the seat meter", INKC, 1.2)}
      <div class="cap hide" id="s3-brk" style="left:6990px;top:640px;color:{RED}">meter: broken</div>
      {"".join(ptag(f"s3-q{i}", 5980 + i * 330, 760, "?", "#3a3b3f") for i in range(3))}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s3-h", T.prob);
      glow("#s3-up", T.left, GREEN);
      turn("#s3-pl", T.push, 0, 9, 0.9, 700, 324);
      inn("#s3-up", T.push + 0.4); inn("#s3-dn", T.push + 0.6); inn("#s3-ill", T.push);
      tl.fromTo("#s3-dl", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, T.charge + 0.6);
      turn("#s3-pl", T.smarter, 9, 13, 0.6, 700, 324); turn("#s3-pl", T.fewer, 13, 16, 0.6, 700, 324);
      tl.fromTo("#s3-dl", {{ opacity: 1 }}, {{ opacity: 0.25, duration: 0.5, immediateRender: false }}, T.fewer);
      // station B
      inn(["#s3-h2", "#s3-car"], T.imagine + 0.3, 0.1);
      swing("#s3-pay", T.imagine + 0.8);
      pop("#s3-nb", T.never);
      fade("#s3-pay", T.great, 0.15, 0.6);
      say("#s3-c1 .w", T.say1);
      rig("s3-mech").face(T.imagine + 0.6, "confident").pose(T.imagine + 0.6, {{ aB: [-80, 0] }}, 0.4)
        .face(T.terrible, "sweating").sweat(T.terrible, T.saw);
      // station C
      inn(["#s3-h3", "#s3-doc", "#s3-src"], T.may - 0.2, 0.1);
      hl("#s3-m1", T.cons, 1.6);
      say("#s3-c2 .w", T.say2);
      // station D
      inn("#s3-h4", T.founders + 0.3); inn("#s3-post", T.dead - 0.3); inn("#s3-com", T.dead);
      inn("#s3-meter", T.isnt - 0.4);
      turn("#s3-meter-n", T.isnt - 0.4, -40, 35, 0.8, 0, 0);
      turn("#s3-meter-n", T.broken, 35, 110, 0.25, 0, 0);
      tint("#s3-brk", T.broken, RED, RED); inn("#s3-brk", T.broken);
      {"".join(f'swing("#s3-q{i}", T.racing + {i * 0.35});' for i in range(3))}
    """
    sc.sfx(T["push"], "whoosh2"); sc.sfx(T["charge"] + 0.6, "click"); sc.sfx(T["fewer"], "thud")
    sc.sfx(T["never"], "pop"); sc.sfx(T["terrible"], "thud"); sc.sfx(T["cons"], "click")
    sc.sfx(T["dead"] - 0.3, "click2"); sc.sfx(T["broken"], "thud")
    for i in range(3):
        sc.sfx(T["racing"] + i * 0.35, "click")
    write(sc, world, js, [(T["imagine"] - 0.3, 1), (T["saw"] - 0.3, 2), (T["founders"] - 0.3, 3)], 4)


# ====================================================================== 4 three new meters
def s4():
    sc = Scene(4); c = sc.c
    T = dict(m1=c("meter number one"), action=c("takes an action"), f20=c("twenty flex credits"), f500=c("five hundred dollars"),
             math=c("do the math"), ten=c("ten cents"), two=c("two dollars per conversation"), m2=c("meter number two"),
             april=c("in april"), stopped=c("stopped charging"), fifty=c("fifty cents"), resolves=c("actually resolves"),
             half=c("cut the price in half"), m3=c("meter number three"), fin=c("a company called fin"),
             n99=c("ninety-nine cents per outcome"), promise=c("makes a promise"), nothing=c("you pay nothing"),
             again=c("look at the seesaw again"), under1=c("under seats"), smaller=c("smaller bill"), under2=c("under outcomes"),
             bigger=c("bigger bill"), same=c("same technology"), first=c("for the first time"), here=c("here's what that looks like"),
             r197=c("one hundred and ninety-seven"), r390=c("three hundred and ninety"), chair=c("one chair"))
    T["say"] = c.words_of("Same technology. Opposite incentive.")

    def mini(px, title, col, bill_down, key):
        y0 = 760
        return (f'<div class="lbl hide s4-pn" style="left:{px}px;top:300px;font-size:40px"><b>{title}</b></div>'
                f'<div class="lbl hide s4-pn" style="left:{px}px;top:{y0 + 20}px">AI quality</div>'
                f'<div class="lbl hide s4-pn" style="left:{px + 300}px;top:{y0 + 20}px">your bill</div>'
                f'<div class="abs" id="s4-{key}q" style="position:absolute;left:{px}px;top:{y0 - 380}px;width:200px;height:380px;background:{GRN};border-radius:12px 12px 0 0;clip-path:inset(100% 0 0 0)"></div>'
                f'<div class="abs" id="s4-{key}b" style="position:absolute;left:{px + 300}px;top:{y0 - 380}px;width:200px;height:380px;background:{col};border-radius:12px 12px 0 0;clip-path:inset({"30%" if bill_down else "60%"} 0 0 0 round 12px)"></div>')
    receipts = (f'<div class="rcpt" id="s4-rf" style="left:8800px;top:{900 - 236}px;height:236px"></div>'
                f'<div class="rcpt" id="s4-rh" style="left:9150px;top:{900 - 468}px;height:468px"></div>')
    chair = ('<svg class="hide" id="s4-chair" viewBox="0 0 200 260" style="position:absolute;left:7940px;top:520px;width:220px;height:286px">'
             '<path d="M40 20 H160 V130 H40 Z M30 130 H170 V150 H30 Z M50 150 V250 M150 150 V250 M100 150 V230" fill="none" stroke="#ece8df" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/></svg>')
    world = f"""
      {H("s4-h", 0, "Meter 1 · Salesforce")}
      {fig("s4-sf", 220, 400, 1.0, SF, "Salesforce")}
      {ptag("s4-t1", 640, 380, "20 Flex Credits <small>per agent action</small>", SF)}
      {ptag("s4-t2", 1040, 380, "$500 <small>per 100,000 credits</small>", SF)}
      {ptag("s4-t3", 640, 640, '<span class="green">= $0.10</span> <small>per action</small>', GRN)}
      {ptag("s4-t4", 1040, 640, "$2 <small>per conversation</small>", SF)}
      <div class="tag hide" id="s4-c3" style="left:640px;top:880px">$500 ÷ 100,000 × 20 = $0.10 (also stated by Salesforce)</div>
      {SRC("s4-src", 0, "Sources: salesforce.com/agentforce/pricing & Flex Credits rate card (updated Nov 3, 2026); Salesforce press release, May 15, 2025")}

      {H("s4-h2", 1920, "Meter 2 · HubSpot")}
      {fig("s4-hs", 2140, 400, 1.0, HS, "HubSpot")}
      {ptag("s4-t5", 2560, 380, "$1.00 <small>per conversation</small>", "#3a3b3f")}
      <div class="strike" id="s4-x5" style="left:2560px;top:420px;width:300px;transform:scaleX(0)"></div>
      {ptag("s4-t6", 2560, 640, '<span class="green">$0.50</span> <small>per <b style="color:#ece8df">resolved</b> conversation</small>', GRN)}
      {chip("s4-apr", 3060, 400, "from April 14, 2026")}
      <div class="cap hide" id="s4-half" style="left:2560px;top:880px">Half the price. <span class="green">Paid only when it works.</span></div>
      {SRC("s4-src2", 1920, "Source: HubSpot, “Customer Agent and Prospecting Agent: now you pay when the task is complete”")}

      {H("s4-h3", 3840, "Meter 3 · Fin")}
      {fig("s4-fin", 4060, 400, 1.0, FIN, "Fin (formerly Intercom)")}
      {ptag("s4-t7", 4480, 380, '<span class="green">$0.99</span> <small>per outcome</small>', GRN)}
      {doc_card("s4-doc", 4480, 600, 1180, "intercom.com/pricing", "Dec 2026",
                ["“If Fin can’t answer or fails to perform an action, or if at any point the customer asks to speak to a human, [[you pay nothing|s4-m1]].”"])}
      {SRC("s4-src3", 3840, "Source: intercom.com/pricing (Fin), Dec 2026")}

      {H("s4-h4", 5760, "Now flip the seesaw")}
      {mini(5980, "Under seats", RED, True, "u")}
      {mini(6880, "Under outcomes", GRN, False, "o")}
      <div class="cap" id="s4-say" style="left:5960px;top:860px;width:1500px;font-size:48px">{words_html("Same technology. Opposite incentive.", "w hide", {3: "green"})}</div>
      <div class="tag hide" id="s4-ill" style="left:5960px;top:1000px">Illustrative</div>

      {H("s4-h5", 7680, "One chair vs. a pile of receipts")}
      {chair}
      <div class="val hide" id="s4-v195" style="left:7940px;top:830px">$195</div>
      <div class="tag hide" id="s4-l195" style="left:7940px;top:890px">one service seat, one month</div>
      {receipts}
      <div class="val green hide" id="s4-vf" style="left:8800px;top:840px">≈197</div>
      <div class="val green hide" id="s4-vh" style="left:9150px;top:840px">390</div>
      <div class="lbl hide" id="s4-lf" style="left:8800px;top:910px">Fin outcomes</div>
      <div class="lbl hide" id="s4-lh" style="left:9150px;top:910px">HubSpot resolutions</div>
      <div class="tag hide" id="s4-calc" style="left:7880px;top:990px;width:1500px">Our calculation: $195 ÷ $0.99; $195 ÷ $0.50. List prices, before discounts; different products.</div>
    """
    js = f"""
      const T = {json.dumps(T)};
      inn(["#s4-h", "#s4-src"], T.m1, 0.1);
      const S = rig("s4-sf"); S.face(T.m1, "confident").pose(T.action, {{ aB: [-80, 0] }}, 0.4);
      swing("#s4-t1", T.f20); swing("#s4-t2", T.f500); swing("#s4-t3", T.ten - 0.1); inn("#s4-c3", T.ten);
      swing("#s4-t4", T.two); glow("#s4-t3", T.ten, GREEN);
      sway(["#s4-t1", "#s4-t2", "#s4-t3", "#s4-t4"], T.two + 1.5, T.m2);
      // HubSpot
      inn(["#s4-h2", "#s4-src2"], T.m2 + 0.3, 0.1);
      swing("#s4-t5", T.april); pop("#s4-apr", T.april + 0.4); strike("#s4-x5", T.stopped + 0.6);
      fade("#s4-t5", T.fifty - 0.2, 0.35); swing("#s4-t6", T.fifty); glow("#s4-t6", T.resolves, GREEN);
      inn("#s4-half", T.half);
      rig("s4-hs").face(T.fifty, "confident").pose(T.fifty, {{ aB: [-150, -30] }}, 0.4);
      // Fin
      inn(["#s4-h3", "#s4-src3"], T.m3 + 0.3, 0.1);
      swing("#s4-t7", T.n99); inn("#s4-doc", T.promise); hl("#s4-m1", T.nothing, 0.8);
      rig("s4-fin").face(T.fin, "confident").pose(T.n99, {{ aA: [80, 0] }}, 0.4);
      // the flip
      inn(["#s4-h4", ".s4-pn", "#s4-ill"], T.again + 0.4, 0.05);
      const bq = (s) => {{ const e = document.querySelector(s); return val(0, (h) => e.style.clipPath = "inset(" + (100 - h).toFixed(1) + "% 0 0 0 round 12px)"); }};
      bq("#s4-uq").to(T.under1, 30, 0.01, "none").to(T.under1 + 0.3, 85, 1.0, "power2.inOut");
      bq("#s4-ub").to(T.under1, 70, 0.01, "none").to(T.smaller, 25, 1.0, "power2.inOut");
      bq("#s4-oq").to(T.under2, 30, 0.01, "none").to(T.under2 + 0.3, 85, 1.0, "power2.inOut");
      bq("#s4-ob").to(T.under2, 40, 0.01, "none").to(T.bigger, 90, 1.0, "power2.inOut");
      say("#s4-say .w", T.say);
      // receipts
      inn("#s4-h5", T.here + 0.3); inn(["#s4-chair", "#s4-v195", "#s4-l195"], T.here + 0.5, 0.1);
      inn(["#s4-lf", "#s4-vf"], T.r197); growUp("#s4-rf", 236, "#s4-vf", (v) => "≈" + Math.round(v), 197 / 236).to(T.r197, 236, 1.0, "power2.out");
      inn(["#s4-lh", "#s4-vh"], T.r390); growUp("#s4-rh", 468, "#s4-vh", (v) => Math.round(v), 390 / 468).to(T.r390, 468, 1.2, "power2.out");
      inn("#s4-calc", T.r197);
    """
    for k in ("f20", "f500", "two", "april", "n99"):
        sc.sfx(T[k], "click")
    sc.sfx(T["ten"], "pop"); sc.sfx(T["stopped"] + 0.6, "thud"); sc.sfx(T["fifty"], "pop"); sc.sfx(T["nothing"], "click2")
    sc.sfx(T["smaller"], "thud"); sc.sfx(T["bigger"], "pop"); sc.sfx(T["r197"], "click"); sc.sfx(T["r390"], "click2")
    write(sc, world, js, [(T["m2"] - 0.3, 1), (T["m3"] - 0.3, 2), (T["again"] - 0.3, 3), (T["here"] - 0.3, 4)], 5)


# ====================================================================== 5 the twist
def s5():
    sc = Scene(5); c = sc.c
    T = dict(twist=c("here's the twist"), remember=c("remember fin"), june=c("on june fifteenth"), price=c("three point six"),
             sept=c("on september tenth"), done=c("the deal was done"), k30=c("thirty thousand"), p76=c("seventy-six"),
             think=c("think about what that means"), built=c("built the seat machine"), replace=c("built to replace it"),
             buy=c("you buy it"), panic=c("not a panic move"), hedge=c("it's a hedge"), keeps=c("keeps selling seats"),
             owns=c("owns the meter"), only=c("the only question"), dec=c("on december second"))
    world = f"""
      {H("s5-h", 0, "So Salesforce bought the meter")}
      {fig("s5-fin", 1460, 440, 0.95, FIN, "Fin")}
      {ptag("s5-ft", 1470, 270, '<span class="green">$0.99</span> <small>per outcome</small>', GRN, hide=False)}
      {doc_card("s5-d1", 200, 300, 1120, "Salesforce Newsroom", "June 15, 2026",
                ["“Salesforce will acquire Fin for [[approximately $3.6 billion|s5-m1]]”"])}
      {doc_card("s5-d2", 260, 520, 1120, "Salesforce Newsroom", "Sept 10, 2026",
                ["…[[completed its acquisition of Fin, formerly Intercom|s5-m2]]…"])}
      {chip("s5-k1", 260, 790, "Salesforce says: <b>more than 30,000 companies</b>")}
      {chip("s5-k2", 260, 880, "Salesforce says: <b>average resolution rate of 76%</b>")}
      {SRC("s5-src", 0, "Sources: Salesforce press releases, June 15, 2026 and Sept 10, 2026", top=1000)}

      {H("s5-h2", 1920, "The seat machine bought its replacement")}
      {fig("s5-sf", 2180, 400, 1.05, SF, "Salesforce")}
      {ptag("s5-st", 2620, 360, "$195 <small>per seat</small>", SF)}
      {fig("s5-fin2", 3360, 400, 1.05, FIN, "Fin")}
      <div class="ptag hide" id="s5-mv" style="left:0;top:0;border-color:{GRN}"><span class="green">$0.99</span> <small>per outcome</small></div>
      <div class="cap hide" id="s5-hedge" style="left:2120px;top:880px">Not a panic move. <span class="green">A hedge.</span></div>

      {H("s5-h3", 3840, "Which meter grows faster?")}
      {dial_svg("s5-d1n", 4100, 360, "seats", SF, 1.3)}
      {dial_svg("s5-d2n", 4900, 360, "outcomes", GRN, 1.3)}
      {chip("s5-dec", 4100, 800, "Dec 2, 2026: Q3 results →", GRN)}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s5-h", T.twist + 0.3);
      sway("#s5-ft", 0.4, T.june);
      rig("s5-fin").face(T.remember, "confident").pose(T.remember, {{ aB: [-150, -30] }}, 0.4).face(T.price, "shocked");
      inn(["#s5-d1", "#s5-src"], T.june, 0.1); hl("#s5-m1", T.price, 1.0);
      inn("#s5-d2", T.sept); hl("#s5-m2", T.done, 1.0);
      pop("#s5-k1", T.k30); pop("#s5-k2", T.p76);
      // station B: the tag changes hands
      inn("#s5-h2", T.think + 0.3); swing("#s5-st", T.built);
      const SFR = rig("s5-sf"); SFR.face(T.built, "confident").pose(T.built, {{ aB: [-80, 0] }}, 0.4);
      const F = rig("s5-fin2"); F.face(T.replace, "confident").pose(T.replace, {{ aA: [80, 0] }}, 0.4);
      const MV = packet("s5-mv", (u) => [3260 - u * 450, 420 + u * 160 - Math.sin(u * Math.PI) * 160], 260, 70);
      inn("#s5-mv", T.replace); MV.to(T.buy, 1, 0.8, "power2.inOut");
      F.face(T.buy + 0.4, "confused").pose(T.buy + 0.4, {{ aA: [20, -8] }}, 0.4);
      SFR.face(T.buy + 0.8, "confident").pose(T.buy + 0.8, {{ aA: [150, 10], aB: [-150, -10] }}, 0.35, "back.out(2)");
      inn("#s5-hedge", T.panic);
      glow("#s5-st", T.keeps, INK); unglow("#s5-st", T.keeps + 1.0, INK);
      // station C: two dials
      inn(["#s5-h3", "#s5-d1n", "#s5-d2n"], T.only - 0.2, 0.1);
      turn("#s5-d1n-n", T.only, 40, 15, 2.0, 0, 0); turn("#s5-d2n-n", T.only, -60, -20, 2.0, 0, 0);
      turn("#s5-d1n-n", T.only + 2.2, 15, 25, 1.2, 0, 0); turn("#s5-d2n-n", T.only + 2.2, -20, -35, 1.2, 0, 0);
      inn("#s5-dec", T.dec);
    """
    sc.sfx(T["price"], "click"); sc.sfx(T["done"], "click2"); sc.sfx(T["k30"], "pop"); sc.sfx(T["p76"], "pop")
    sc.sfx(T["buy"] + 0.8, "pop"); sc.sfx(T["hedge"], "click"); sc.sfx(T["dec"], "click")
    write(sc, world, js, [(T["think"] - 0.2, 1), (T["only"] - 0.6, 2)], 3)


# ====================================================================== 6 what the numbers show
def s6():
    sc = Scene(6); c = sc.c
    T = dict(summer=c("where things stood"), july=c("ended in july"), r113=c("eleven point three"), up11=c("up eleven percent"),
             agent=c("its ai business"), b15=c("one and a half billion"), foot=c("read the footnote"), widened=c("widened"),
             slack=c("and slackbot"), bigger=c("bigger definition"), next=c("for the next quarter"), r115=c("eleven and a half"),
             dec=c("now december second"), r116=c("eleven point six"), above=c("above that forecast"), m470=c("four hundred and seventy"),
             info=c("informatica"), gone=c("and that agentforce revenue"), report=c("doesn't report it"), work=c("instead it counts work"),
             b72=c("seven point two"), grew=c("the definition grew"), fin=c("now includes fin"), b32=c("three point two"),
             four=c("up to four"), seat=c("meanwhile the seat side"), six=c("about six percent"), thirty=c("nearly thirty percent"),
             dollars=c("counted in dollars"), tasks=c("counted in tasks"), simple=c("here's the simple way"),
             grows=c("if the ai meter grows"), working=c("the bet is working"), doesnt=c("if it doesn't"),
             printer=c("receipt printer"))
    T["say"] = c.words_of("Bigger definition, bigger number.")
    K = 1300 / 12.0
    printer = ('<svg class="hide" id="s6-pr" viewBox="0 0 300 220" style="position:absolute;left:8340px;top:430px;width:330px;height:242px">'
               '<rect x="20" y="70" width="260" height="120" rx="16" fill="#1a1b1e" stroke="#ece8df" stroke-width="6"/>'
               '<rect x="70" y="70" width="160" height="14" fill="#111214"/><circle cx="240" cy="160" r="9" fill="#4cc38a"/></svg>')
    world = f"""
      {H("s6-h", 0, "This summer: Q2")}
      {doc_card("s6-q2", 200, 290, 1180, "Salesforce 8-K Ex. 99.1", "Aug 26, 2026",
                ["Revenue of [[$11.3 billion, up 11% Y/Y|s6-a1]] and in CC, including $456 million Informatica contribution",
                 "[[Agentforce ARR exceeded $1.5 billion|s6-a2]], up over 240% Y/Y. [[Effective Q2 FY27, Agentforce ARR includes our AI offerings, Slackbot and Headless 360|s6-a3]]",
                 "Initiates third quarter FY27 revenue guidance of [[$11.42 billion to $11.5 billion|s6-a4]]…"])}
      {fig("s6-host", 1460, 440, 0.9)}
      <div class="cap" id="s6-say" style="left:1400px;top:300px;width:400px;font-size:40px">{words_html("Bigger definition, bigger number.", "w hide", {1: "green", 3: "green"})}</div>
      {SRC("s6-src", 0, "Source: Salesforce 8-K Exhibit 99.1, Aug 26, 2026 (Q2 FY27 results)")}

      {H("s6-h2", 1920, "December 2: Q3 revenue")}
      <div class="lbl hide" id="s6-bl" style="left:2120px;top:330px">Revenue, quarter ended Oct 31, 2026</div>
      <div class="bar" id="s6-rb" style="left:2120px;top:380px;width:{round(11.6 * K)}px;background:{GRN}">
        <div class="seg" style="left:{round(11.13 * K)}px;width:{round(0.47 * K)}px;background:#8fd9b3;padding-left:0"></div></div>
      <div class="val hide" id="s6-rv" style="left:2140px;top:408px;color:#111214">$11.6B</div>
      <div class="dash hide" id="s6-g1" style="left:{2120 + round(11.5 * K)}px;top:350px;height:180px"></div>
      <div class="tag hide" id="s6-gl" style="left:{2120 + round(11.5 * K) - 420}px;top:540px;width:400px;text-align:right">guidance: up to $11.5B</div>
      <div class="tag hide" id="s6-il" style="left:{2120 + round(11.13 * K) - 40}px;top:300px">Informatica $470M</div>
      {doc_card("s6-q3a", 2120, 630, 1300, "Salesforce 8-K Ex. 99.1", "Dec 2, 2026",
                ["Revenue of [[$11.6 billion, up 13% Y/Y|s6-b1]] and in CC, [[including $470 million Informatica contribution|s6-b2]]"])}
      {SRC("s6-src2", 1920, "Sources: Salesforce 8-K Ex. 99.1, Dec 2, 2026 (Q3 FY27); Q3 guidance from Aug 26, 2026 release")}

      {H("s6-h3", 3840, "Where did the AI revenue number go?")}
      <div class="node hide" id="s6-c1" style="left:4040px;top:300px;width:560px;height:170px;flex-direction:column">Agentforce ARR · Q2<span class="green" style="font-size:52px;font-weight:900">&gt; $1.5B</span></div>
      <div class="node hide" id="s6-c2" style="left:4680px;top:300px;width:560px;height:170px;border-style:dashed;color:#77777b">Agentforce ARR · Q3</div>
      <div class="stamp hide" id="s6-stamp" style="left:4750px;top:420px">NOT REPORTED</div>
      <div class="tag hide" id="s6-ourl" style="left:4680px;top:520px">our label: no ARR figure in the Dec 2 release</div>
      {doc_card("s6-q3b", 4040, 590, 1500, "Salesforce 8-K Ex. 99.1", "Dec 2, 2026",
                ["15.2 billion Agentic Work Units (“AWUs”) delivered to date across the Salesforce Platform, with [[7.2 billion in Q3, which now includes our latest Agents, Fin and Qualified|s6-c3]]"])}
      <div class="cap hide" id="s6-r1" style="left:5300px;top:330px;width:440px;font-size:36px">Q2 AWUs<br><span id="s6-32">3.2B</span> <span class="tag" style="position:static">Aug 26</span></div>
      <div class="strike" id="s6-x32" style="left:5300px;top:400px;width:100px;transform:scaleX(0)"></div>
      <div class="cap hide" id="s6-r2" style="left:5300px;top:440px;font-size:36px"><span class="green">4.0B</span> <span class="tag" style="position:static">Dec 2 recast</span></div>
      {SRC("s6-src3", 3840, "Sources: Salesforce 8-K Ex. 99.1, Aug 26, 2026 and Dec 2, 2026")}

      {H("s6-h4", 5760, "Meanwhile, the seats")}
      {doc_card("s6-q3c", 5960, 290, 1500, "Salesforce 8-K Ex. 99.1", "Dec 2, 2026",
                ["Led by the new Max edition, [[premium license mix grew nearly 30% Q/Q to approximately 6% of Sales and Service Cloud licenses|s6-d1]]"])}
      <div class="tag hide" id="s6-xtra" style="left:5960px;top:560px;width:1500px">Also in the release: “cRPO of $33.6 billion, up 14% Y/Y” · “Raises midpoint of full year FY27 revenue guidance by $75M”</div>
      {ptag("s6-ts", 6160, 760, '<span class="green">SEATS · $</span>', GRN)}
      {ptag("s6-ta", 6760, 760, "AI · 7.2B tasks", INKC)}
      {SRC("s6-src4", 5760, "Source: Salesforce 8-K Ex. 99.1, Dec 2, 2026 (Q3 FY27)")}

      {H("s6-h5", 7680, "How to read it")}
      {dial_svg("s6-ds", 7900, 330, "seat business", SF, 1.1)}
      {dial_svg("s6-dm", 7900, 640, "AI meter", GRN, 1.1)}
      {printer}
      <div class="packet hide" id="s6-rc" style="left:0;top:0;background:#ece8df;color:#111214;box-shadow:none;font-size:30px;border-radius:2px">receipt · $0.99</div>
      <div class="tag hide" id="s6-ill" style="left:7900px;top:1000px">Illustrative</div>
    """
    W116 = round(11.6 * K)
    js = f"""
      const T = {json.dumps(T)};
      inn("#s6-h", T.summer); inn(["#s6-q2", "#s6-src"], T.july, 0.1);
      hl("#s6-a1", T.r113, 1.0); hl("#s6-a2", T.b15, 0.9); hl("#s6-a3", T.widened, 1.6); hl("#s6-a4", T.r115, 0.9);
      const Hh = rig("s6-host"); Hh.face(T.foot, "confused").pose(T.foot, {{ aB: [-150, -40] }}, 0.4)
        .face(T.bigger, "confident").pose(T.bigger, {{ aB: [-20, 8] }}, 0.4);
      say("#s6-say .w", T.say);
      // Q3 revenue
      inn(["#s6-h2", "#s6-bl", "#s6-src2"], T.dec + 0.2, 0.1);
      inn(["#s6-g1", "#s6-gl"], T.dec + 0.4);
      grow("#s6-rb", {W116}).to(T.r116, {W116}, 1.1, "expo.out"); inn("#s6-rv", T.r116 + 0.2);
      glow("#s6-rb", T.above, GREEN);
      inn("#s6-il", T.m470); inn("#s6-q3a", T.m470 - 0.3); hl("#s6-b1", T.r116 + 0.3, 0.8); hl("#s6-b2", T.info, 1.0);
      // ARR gone
      inn(["#s6-h3", "#s6-c1", "#s6-c2", "#s6-src3"], T.gone + 0.3, 0.1);
      pop("#s6-stamp", T.report + 0.3); inn("#s6-ourl", T.report + 0.5);
      inn("#s6-q3b", T.work); hl("#s6-c3", T.b72, 1.4);
      inn("#s6-r1", T.b32 - 0.3); strike("#s6-x32", T.four); inn("#s6-r2", T.four + 0.1);
      // seats
      inn(["#s6-h4", "#s6-q3c", "#s6-src4"], T.seat + 0.3, 0.1); hl("#s6-d1", T.six, 1.4); inn("#s6-xtra", T.thirty);
      swing("#s6-ts", T.dollars); swing("#s6-ta", T.tasks);
      // read it
      inn(["#s6-h5", "#s6-ds", "#s6-dm", "#s6-ill"], T.simple, 0.1);
      turn("#s6-dm-n", T.grows, -40, 55, 1.4, 0, 0); turn("#s6-ds-n", T.grows, 20, -10, 1.4, 0, 0);
      turn("#s6-dm-n", T.doesnt, 55, -50, 1.0, 0, 0);
      inn("#s6-pr", T.doesnt + 0.5);
      const R = packet("s6-rc", (u) => [8505, 505 - u * 130], 250, 52);
      inn("#s6-rc", T.printer); R.to(T.printer, 1, 0.9, "power1.out");
    """
    for k in ("r113", "b15", "r116", "b72", "six"):
        sc.sfx(T[k], "click")
    sc.sfx(T["foot"], "click2"); sc.sfx(T["above"], "pop"); sc.sfx(T["report"] + 0.3, "thud"); sc.sfx(T["four"], "thud")
    sc.sfx(T["dollars"], "pop"); sc.sfx(T["tasks"], "pop"); sc.sfx(T["printer"], "pop")
    write(sc, world, js, [(T["dec"] - 0.3, 1), (T["gone"] - 0.3, 2), (T["seat"] - 0.3, 3), (T["simple"] - 0.6, 4)], 5)


# ====================================================================== 7 why this hits your desk
def s7():
    sc = Scene(7); c = sc.c
    T = dict(care=c("so why should you care"), two=c("two reasons"), bill=c("your company's bill"), job=c("and your job"),
             start=c("start with the bill"), boring=c("a seat bill is boring"), moves=c("a meter bill moves"),
             busy=c("a busy month"), finance=c("finance teams"), problems=c("how many problems"), decide=c("has to decide"),
             fin=c("here's how fin defines"), confirms=c("a customer confirms"), dont=c("they don't ask"),
             quiet=c("goes quiet"), win=c("that's a win"), maybe=c("maybe they got"), cant=c("the meter can't tell"),
             fair=c("to be fair"), fine=c("the fine print"), nowjob=c("now the job"), under1=c("under seats"),
             bonus=c("small bonus"), under2=c("under outcomes"), means=c("which means"), fewer=c("hires fewer people"),
             tomorrow=c("disappears tomorrow"), side=c("no longer on the side of hiring"))
    T["say1"] = c.words_of("Maybe they got their answer. Maybe they gave up.")
    T["say2"] = c.words_of("are no longer on the side of hiring.")
    jag = "M0 230 L80 200 L160 250 L240 140 L320 210 L400 90 L480 180 L560 120 L640 230 L720 60 L800 150 L880 110 L960 170 L1000 140"
    world = f"""
      {H("s7-h", 0, "Why this hits your desk")}
      {fig("s7-host", 820, 380, 1.1)}
      {chip("s7-l1", 200, 400, "1 · YOUR COMPANY’S BILL", GRN, "font-size:40px")}
      {chip("s7-l2", 1220, 400, "2 · YOUR JOB", RED, "font-size:40px")}

      {H("s7-h2", 1920, "Your company’s bill")}
      <svg class="hide" id="s7-ch" viewBox="0 0 1000 320" style="position:absolute;left:2120px;top:300px;width:1000px;height:320px;overflow:visible">
        <line x1="0" y1="300" x2="1000" y2="300" stroke="#3a3b3f" stroke-width="3"/>
        <path id="s7-flat" d="M0 160 H1000" fill="none" stroke="#77777b" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
        <path id="s7-jag" d="{jag}" fill="none" stroke="{GRN}" stroke-width="6" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
      <div class="lbl hide" id="s7-fl" style="left:3140px;top:440px">seat bill</div>
      <div class="lbl hide" id="s7-jl" style="left:3140px;top:330px"><b class="green">meter bill</b></div>
      <div class="tag hide" id="s7-ill" style="left:2120px;top:640px">Illustrative</div>
      {chip("s7-q1", 2120, 730, "How many people do we have?")}
      <div class="strike" id="s7-xq" style="left:2130px;top:760px;width:560px;transform:scaleX(0)"></div>
      {chip("s7-q2", 2120, 830, "How many problems did we solve?", GRN)}

      {H("s7-h3", 3840, "Who decides what counts as solved?")}
      {doc_card("s7-doc", 4040, 300, 1000, "intercom.com/pricing", "Dec 2026",
                ["An outcome is counted when:", "A customer confirms their issue is resolved, or",
                 "[[They don’t ask for more help after Fin responds|s7-m1|r]], or"])}
      {fig("s7-cust", 5200, 400, 0.85, "#77777b", "customer")}
      <div class="stamp hide" id="s7-ok" style="left:5140px;top:330px;border-color:{GRN};color:{GRN}">✓ outcome</div>
      <div class="cap" id="s7-say1" style="left:4040px;top:760px;width:1500px;font-size:48px">{words_html("Maybe they got their answer. Maybe they gave up.", "w hide", {4: "green", 8: "red", 9: "red"})}</div>
      {chip("s7-fair", 4040, 880, "To be fair: you pay nothing when a customer asks for a human")}
      {SRC("s7-src", 3840, "Source: intercom.com/pricing (Fin outcome definitions), Dec 2026")}

      {H("s7-h4", 5760, "Your job")}
      <div class="lbl hide s7-jb" style="left:5960px;top:300px;font-size:40px"><b>Under seats</b></div>
      <div class="lbl hide s7-jb" style="left:6880px;top:300px;font-size:40px"><b>Under outcomes</b></div>
      {"".join(f'<div class="abs" id="s7-b{i}" style="position:absolute;left:{x}px;top:380px;width:170px;height:420px;background:{col};border-radius:12px 12px 0 0;clip-path:inset(100% 0 0 0)"></div>' for i, (x, col) in enumerate([(5960, GRY), (6170, GRN), (6880, GRY), (7090, GRN)]))}
      {"".join(f'<div class="lbl hide s7-jb" style="left:{x}px;top:815px;font-size:28px">{t}</div>' for x, t in [(5960, "headcount"), (6170, "vendor revenue"), (6880, "headcount"), (7090, "vendor revenue")])}
      <div class="tag hide s7-jb" style="left:5960px;top:1000px">Illustrative</div>
      {fig("s7-you", 7360, 420, 0.95, "host", "you")}
      <div class="cap" id="s7-say2" style="left:5960px;top:880px;width:1500px;font-size:48px">{words_html("are no longer on the side of hiring.", "w hide", {2: "red", 3: "red"})}</div>
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s7-h", T.care);
      const Hh = rig("s7-host"); Hh.face(T.care, "confused").face(T.two, "confident").pose(T.two, {{ aA: [100, -12] }}, 0.4)
        .pose(T.job, {{ aA: [20, -8], aB: [-100, -12] }}, 0.4);
      pop("#s7-l1", T.bill); pop("#s7-l2", T.job);
      // bill lane
      inn(["#s7-h2", "#s7-ch", "#s7-ill"], T.start + 0.3, 0.1);
      tl.fromTo("#s7-flat", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 1.4, ease: "none" }}, T.boring); inn("#s7-fl", T.boring + 1.0);
      tl.fromTo("#s7-jag", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 2.0, ease: "none" }}, T.moves); inn("#s7-jl", T.moves + 1.2);
      inn("#s7-q1", T.finance + 0.6); strike("#s7-xq", T.problems - 0.3); pop("#s7-q2", T.problems);
      // definition
      inn(["#s7-h3", "#s7-doc", "#s7-src"], T.fin + 0.3, 0.1); hl("#s7-m1", T.dont, 1.4);
      const C = rig("s7-cust");
      C.face(T.fin + 0.5, "confused");
      C.pose(T.quiet - 0.3, {{ x: 420, lA: [25, 10], lB: [-25, 10] }}, 1.4, "power1.in");
      tl.fromTo("#s7-cust-svg, #s7-cust-label", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.4, immediateRender: false }}, T.quiet + 0.9);
      pop("#s7-ok", T.win);
      say("#s7-say1 .w", T.say1);
      inn("#s7-fair", T.fair);
      // job lane
      inn(["#s7-h4", ".s7-jb"], T.nowjob + 0.3, 0.05);
      const bq = (s) => {{ const e = document.querySelector(s); return val(0, (h) => e.style.clipPath = "inset(" + (100 - h).toFixed(1) + "% 0 0 0 round 12px)"); }};
      bq("#s7-b0").to(T.under1, 30, 0.01, "none").to(T.bonus, 75, 1.4, "power2.inOut");
      bq("#s7-b1").to(T.under1, 30, 0.01, "none").to(T.bonus, 75, 1.4, "power2.inOut");
      bq("#s7-b2").to(T.under2, 30, 0.01, "none").to(T.means, 30, 1.0, "none");
      bq("#s7-b3").to(T.under2, 30, 0.01, "none").to(T.under2 + 1.0, 90, 2.0, "power2.inOut");
      const Y = rig("s7-you");
      Y.face(T.under2, "confused").face(T.fewer, "sweating").sweat(T.fewer, {sc.dur - 0.4}).pose(T.fewer, {{ aA: [130, 61], aB: [-130, -61] }}, 0.35);
      say("#s7-say2 .w", T.say2);
    """
    sc.sfx(T["bill"], "click"); sc.sfx(T["job"], "click2"); sc.sfx(T["problems"], "pop"); sc.sfx(T["dont"], "click")
    sc.sfx(T["win"], "pop"); sc.sfx(T["cant"], "thud"); sc.sfx(T["fewer"], "thud")
    stations = [(T["start"] - 0.3, 1), (T["fin"] - 0.3, 2), (T["nowjob"] - 0.3, 3)]
    write(sc, world, js, stations, 4)
    # slow push-in on the last line (replace the drift after the last pan)
    p = os.path.join(HERE, "compositions/s7.html")
    d = open(p).read()
    t3 = stations[-1][0] + 1.0
    d = d.replace(f'cam.to({t3:.3f}, {{ s: 1.03 }}, {sc.dur - 0.5 - t3:.3f}, "sine.inOut");',
                  f'cam.to({t3:.3f}, {{ s: 1.03 }}, {T["fewer"] - t3:.3f}, "sine.inOut");')
    d = d.replace(f'cam.to({sc.dur - 0.5:.3f}, {{ x: {1920 * 3 + 420}, s: 1.03 }}, 0.5, "power2.in");',
                  f'cam.to({T["fewer"]:.3f}, {{ x: {1920 * 3 + 60}, y: 60, s: 1.08 }}, {max(1.0, sc.dur - T["fewer"] - 0.6):.3f}, "sine.inOut");')
    open(p, "w").write(d)


# ====================================================================== 8 close
def s8():
    sc = Scene(8); c = sc.c
    T = dict(back=c("back to that support team"), still=c("still there"), full=c("still full"), changed=c("price tags have changed"),
             outcome=c("say per outcome"), failing=c("isn't failing"), smart=c("smart incumbent"), real=c("the shift is real"),
             twenty=c("for twenty years"), now=c("now it gets paid"), want=c("if you want to know"), loop=c("ai money loop"))
    T["say1"] = c.words_of("For twenty years, software got paid when you hired.")
    T["say2"] = c.words_of("Now it gets paid when you don't have to.")
    T["end"] = round(c.last_end, 3)
    flips = "".join(f'<div class="dtag hide s8-new" id="s8-n{i}" style="left:{x + 2}px;top:{y + 176}px;border-color:{GRN}"><span class="green">$0.99</span><br>/outcome</div>'
                    for i, (x, y) in enumerate(DESKS))
    world = f"""
      {H("s8-h", 0, "Back to the support team")}
      {office("s8", tag_txt="$195/mo")}
      {flips}
      {fig("s8-host", 330, 560, 0.85)}
      {chip("s8-c1", 200, 330, "Salesforce isn’t failing")}
      {chip("s8-c2", 200, 430, "It’s moving its own meter", GRN)}

      <div class="cap" id="s8-l1" style="left:2120px;top:330px;width:1600px;font-size:76px;font-weight:900;letter-spacing:-0.02em">{words_html("For twenty years, software got paid when you hired.", "w hide", {7: "red"})}</div>
      <div class="cap" id="s8-l2" style="left:2120px;top:520px;width:1600px;font-size:76px;font-weight:900;letter-spacing:-0.02em">{words_html("Now it gets paid when you don't have to.", "w hide", {5: "green", 6: "green", 7: "green"})}</div>
      <div class="post hide" id="s8-end" style="left:2120px;top:760px;width:860px"><div class="sub">Next on Stack Economics</div><div class="ttl">The AI Money Loop</div></div>
    """
    off = [i for i in range(10) if i not in (0, 4, 7)]
    js = f"""
      const T = {json.dumps(T)};
      inn("#s8-h", T.back);
      {"".join(f'tl.fromTo("#s8-w{i}-svg", {{ opacity: 1 }}, {{ opacity: 0.12, duration: 0.01, immediateRender: true }}, 0);' for i in off)}
      for (let i = 0; i < 10; i++) {{
        const t = T.changed + 0.3 + i * 0.22;
        tl.fromTo("#s8-t" + i, {{ rotationX: 0, opacity: 1 }}, {{ rotationX: 90, opacity: 0, duration: 0.15, ease: "power2.in", immediateRender: false }}, t);
        tl.fromTo("#s8-n" + i, {{ rotationX: -90, opacity: 0 }}, {{ rotationX: 0, opacity: 1, duration: 0.18, ease: "power2.out", immediateRender: false }}, t + 0.15);
      }}
      const Hh = rig("s8-host");
      Hh.face(T.outcome, "confident").pose(T.failing, {{ aB: [-100, -10] }}, 0.4).face(T.real, "neutral");
      inn("#s8-c1", T.failing); inn("#s8-c2", T.smart);
      say("#s8-l1 .w", T.say1); say("#s8-l2 .w", T.say2);
      inn("#s8-end", T.loop);
    """
    for i in range(10):
        sc.sfx(T["changed"] + 0.3 + i * 0.22, "click2" if i % 2 else "click")
    sc.sfx(T["failing"], "click"); sc.sfx(T["loop"], "pop")
    write(sc, world, js, [(T["twenty"] - 0.8, 1)], 2)


def main():
    os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
    for f in (s1, s2, s3, s4, s5, s6, s7, s8):
        f()
    copy_sfx(HERE)
    audio = (f'      <audio id="vo" class="clip" src="assets/vo.wav" data-start="0" data-track-index="3" data-volume="1"></audio>\n'
             + sfx_tags(SFX_EVENTS))
    hosts = [(f"s{n}", starts[n - 1], round(ends[n - 1] - starts[n - 1], 3)) for n in range(1, NSC + 1)]
    open(os.path.join(HERE, "index.html"), "w").write(root_doc(total, hosts, audio))
    print(f"{NSC} scenes, {total}s ({total / 60:.2f} min), {len(SFX_EVENTS)} SFX")


if __name__ == "__main__":
    main()
