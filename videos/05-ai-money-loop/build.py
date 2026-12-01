#!/usr/bin/env python3
"""Build Video #2 "The AI Money Loop" on the v2 look from the narrator's word timestamps.

python build.py  ->  compositions/s1..s10.html + index.html (voiceover + SFX clips)
Every cue is a word Daniel says (assets/vo_words.json); re-running re-syncs everything.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "hf"))
sys.path.insert(0, os.path.join(HERE, "..", "02-agents-cost"))
from v2 import (scene_doc, root_doc, sfx_tags, copy_sfx, flow_svg, DOC_CSS, DOC_JS,   # noqa: E402
                doc_card, badge, words_html, cam_plan)
from stickman import stickman_svg, STICKMAN_CSS, RIG_JS, TIE                           # noqa: E402
from build_lib import Cues                                                             # noqa: E402

VO = json.load(open(os.path.join(HERE, "assets/vo_words.json")))
WORDS, BEATS = VO["words"], VO["beats"]
LEAD, END_HOLD = 0.45, 5.0
starts = [0.0] + [round(b["start"] - LEAD, 3) for b in BEATS[1:]]
total = round(VO["duration"] + END_HOLD, 2)
ends = starts[1:] + [total]
SFX_EVENTS = []
CSS = STICKMAN_CSS + DOC_CSS
COL = {"nvidia": TIE["nvidia"], "openai": "#f4f4f5", "microsoft": TIE["microsoft"], "amazon": TIE["amazon"],
       "amd": "#9a9aa0", "anthropic": TIE["anthropic"], "oracle": TIE["oracle"], "coreweave": TIE["coreweave"],
       "alphabet": TIE["google"], "meta": TIE["meta"], "softbank": "#c9c9cf"}
JS_BASE = RIG_JS + DOC_JS


def H(hid, x, text, top=120, hide=True, size=76):
    return (f'<h1 class="h{" hide" if hide else ""}" id="{hid}" style="left:{x + 200}px;top:{top}px;'
            f'font-size:{size}px;width:1520px">{text}</h1>')


def SRC(sid_, x, text, top=948):
    return f'<div class="tag hide" id="{sid_}" style="left:{x + 200}px;top:{top}px;width:1520px;font-size:28px">{text}</div>'


def fig(pid, x, y, scale, tie="host", label=None):
    lab = label
    return stickman_svg(pid, x, y, scale, lab, tie=tie)


class Scene:
    def __init__(self, n):
        self.n, self.sid = n, f"s{n}"
        self.t0, self.dur = starts[n - 1], round(ends[n - 1] - starts[n - 1], 3)
        self.c = Cues(WORDS, n, self.t0)

    def sfx(self, t, name):
        if 0 <= t < self.dur:
            SFX_EVENTS.append((round(self.t0 + t, 3), name))


def write(sc, world, js, stations, nst, extra_css=""):
    cam = cam_plan(stations, sc.dur).replace("SID", json.dumps(sc.sid))
    if sc.n == 1:   # the first frame is the thumbnail: no entrance whip
        cam = cam.replace('const cam = camera(SID, { x: -380, y: 0, s: 1 });', '').replace(
            'const cam = camera("s1", { x: -380, y: 0, s: 1 });', 'const cam = camera("s1", { x: 0, y: 0, s: 1 });')
    for t, _ in stations:
        sc.sfx(t + 0.05, "whoosh" if (int(t) % 2) else "whoosh2")
    if sc.n > 1:
        sc.sfx(0.0, "whoosh2")
    import re as _re
    m = _re.search(r"const T = (\{.*?\});\n", js)
    cues = json.loads(m.group(1)) if m else {}
    js = js.replace(m.group(0), "") if m else js
    if sc.n == 10:   # last scene holds the closing line: no exit whip
        cam = "\n".join(cam.splitlines()[:-1])
    doc = scene_doc(sc.sid, CSS + extra_css, world, JS_BASE + cam + "\n" + js, cues=cues, world_w=1920 * nst)
    open(os.path.join(HERE, f"compositions/{sc.sid}.html"), "w").write(doc)


def loop_paths(sid, a, b, lift=170, colour="#4cc38a", back="#77777b"):
    """Two curved paths between points a and b: over the top a->b, under the bottom b->a."""
    (ax, ay), (bx, by) = a, b
    mx = (ax + bx) / 2
    top = f"M{ax} {ay} Q{(ax + mx) / 2} {ay - lift} {mx} {ay - lift} Q{(mx + bx) / 2} {by - lift} {bx} {by}"
    bot = f"M{bx} {by + 40} Q{(mx + bx) / 2} {by + 40 + lift} {mx} {by + 40 + lift} Q{(ax + mx) / 2} {ay + 40 + lift} {ax} {ay + 40}"
    return top, bot


# ====================================================================== 1 the circle
def s1():
    sc = Scene(1); c = sc.c
    T = dict(ann=c("announced"), hb=c("one hundred billion"), prog=c("progressively"), what=c("deployed on what"),
             nv=c("nvidia systems"), gives=c("gives"), build=c("build"), scandal=c("scandal"),
             q=c("who is actually paying"), follow=c("follow"))
    top, bot = loop_paths("s1", (2440, 560), (3320, 560))
    world = f"""
      {H("s1-h", 0, "Who’s actually paying?", hide=False)}
      {fig("s1-host", 150, 340, 1.45)}
      <div class="packet" id="s1-bill" style="font-size:40px">$100B</div>
      {doc_card("s1-doc", 760, 300, 960, "NVIDIA Newsroom", "Sept 22, 2025",
                ["NVIDIA [[intends to invest up to $100 billion|s1-m1]] in OpenAI [[progressively as each gigawatt is deployed|s1-m2]]."])}
      {SRC("s1-src", 0, "Source: NVIDIA Newsroom, “OpenAI and NVIDIA Announce Strategic Partnership to Deploy 10 Gigawatts of NVIDIA Systems”, Sept 22, 2025")}

      {H("s1-h2", 1920, "Out of Nvidia… and back in")}
      {fig("s1-nv", 2240, 420, 1.0, "nvidia", "Nvidia")}
      {fig("s1-oa", 3320, 420, 1.0, "openai", "OpenAI")}
      {flow_svg("s1", [("s1-f1", top, "#4cc38a", None), ("s1-f2", bot, "#77777b", None)], w=3840)}
      <div class="lbl hide" id="s1-l1" style="left:2700px;top:330px"><b class="green">$ investment</b></div>
      <div class="lbl hide" id="s1-l2" style="left:2690px;top:790px"><b>orders for Nvidia systems</b></div>
      <div class="packet hide" id="s1-p1">$</div>{"".join('<div class="trail s1-p1-tr"></div>' for _ in range(4))}
      <div class="packet hide" id="s1-p2" style="background:#ece8df;box-shadow:none">GPU rack</div>{"".join('<div class="trail s1-p2-tr" style="background:#ece8df"></div>' for _ in range(3))}
      {fig("s1-host2", 2000, 640, 0.75)}
    """
    js = f"""
      const T = {json.dumps(T)};
      const H1 = rig("s1-host");
      // host holds the $100B bill (a packet parked at his hand)
      packet("s1-bill", () => [455, 640], 150, 66).to(0, 0, 0.01);
      H1.pose(0.3, {{ aB: [-70, -20] }}, 0.6, "power2.out");
      inn("#s1-doc", T.ann - 0.2); hl("#s1-m1", T.hb, 0.8); hl("#s1-m2", T.prog, 1.0); inn("#s1-src", T.ann);
      H1.face(T.ann, "confident").pose(T.ann + 0.2, {{ aA: [8, 0], aB: [-100, -10] }}, 0.5);
      // station B: the loop
      draw("#s1-f1", T.what + 0.6, 0.9); draw("#s1-f2", T.what + 1.0, 0.9);
      inn(["#s1-l1", "#s1-l2", "#s1-h2"], T.what + 0.7, 0.1);
      const P1 = pathPacket("s1-p1", "#s1-f1", 60, 52), P2 = pathPacket("s1-p2", "#s1-f2", 150, 52);
      inn("#s1-p1", T.gives); inn("#s1-p2", T.build);
      // keep the money circling until the scene ends (micro-motion)
      let t = T.gives, u = 0;
      while (t < {sc.dur - 1.2}) {{ P1.to(t, 1, 1.6, "power1.inOut").to(t + 1.7, 0, 0.01); t += 3.2; }}
      t = T.build;
      while (t < {sc.dur - 1.2}) {{ P2.to(t, 1, 1.6, "power1.inOut").to(t + 1.7, 0, 0.01); t += 3.2; }}
      const NV = rig("s1-nv"), OA = rig("s1-oa"), H2 = rig("s1-host2");
      NV.face(T.gives, "confident").pose(T.gives, {{ aB: [-80, 0] }}, 0.5);
      OA.face(T.build, "confident").pose(T.build, {{ aA: [80, 0] }}, 0.5);
      H2.face(T.scandal, "confused").pose(T.scandal, {{ aA: [55, -95], aB: [-55, 95] }}, 0.5)
        .face(T.q, "sweating").sweat(T.q, {sc.dur - 0.6}).pose(T.q, {{ aA: [130, 61], aB: [-130, -61] }}, 0.4)
        .face(T.follow, "confident").pose(T.follow, {{ aA: [8, 0], aB: [-100, -10] }}, 0.5);
    """
    for k in ("ann", "hb", "prog"):
        sc.sfx(T[k], "click")
    sc.sfx(T["gives"], "pop"); sc.sfx(T["build"], "pop"); sc.sfx(T["q"], "thud")
    write(sc, world, js, [(T["what"] - 0.3, 1)], 2)


# ====================================================================== 2 the size of the bill
def s2():
    sc = Scene(2); c = sc.c
    T = dict(amz=c("amazon"), alp=c("alphabet"), msft=c("microsoft"), meta=c("meta"), add=c("add them up"),
             two03=c("two hundred and three"), dbl=c("more than double"), day=c("every single day"),
             slow=c("not slowing down"), g220=c("two hundred and twenty"), g135=c("one hundred and thirty-five"),
             out=c("money going in"))
    K = 1100 / 80   # px per $B
    rows = [("amz", "Amazon", 77.259, "amazon"), ("alp", "Alphabet", 51.355, "alphabet"),
            ("msft", "Microsoft", 39.367, "microsoft"), ("meta", "Meta", 34.91, "meta")]
    rh = ""
    for i, (k, name, v, col) in enumerate(rows):
        y = 250 + i * 160
        rh += (badge(f"s2-b{k}", 200, y, name, COL[col]) +
               f'<div class="bar" id="s2-r{k}" style="left:200px;top:{y + 74}px;width:{round(v * K)}px;height:70px;background:#ece8df"></div>'
               f'<div class="val hide" id="s2-v{k}" style="left:226px;top:{y + 84}px">${v:.1f}B</div>')
    world = f"""
      {H("s2-h", 0, "Q3 2026 capital spending", top=110)}
      {rh}
      {fig("s2-host", 1500, 420, 1.05)}
      {SRC("s2-src", 0, "Purchases of property &amp; equipment, quarter ended Sept 30, 2026 (Meta incl. finance-lease principal). Sources: Amazon, Alphabet, Microsoft 8-K/10-Q; Meta Q3 2026 results", top=905)}

      {H("s2-h2", 1920, "Four companies. One quarter.")}
      <div class="big red hide" id="s2-big" style="left:2120px;top:300px">$0B</div>
      <div class="lbl hide" id="s2-bl" style="left:2120px;top:480px;font-size:36px">spent in three months · <b>our calculation</b></div>
      <div class="lbl hide" id="s2-la" style="left:2120px;top:570px">Q3 2025</div>
      <div class="bar" id="s2-ya" style="left:2120px;top:610px;width:{round(97.8 * 5.6)}px;background:#77777b"></div>
      <div class="val hide" id="s2-va" style="left:2146px;top:640px">$97.8B</div>
      <div class="lbl hide" id="s2-lb" style="left:2120px;top:740px">Q3 2026</div>
      <div class="bar" id="s2-yb" style="left:2120px;top:780px;width:{round(202.9 * 5.6)}px;background:#e5484d"></div>
      <div class="val red hide" id="s2-vb" style="left:2146px;top:810px">$202.9B ×2.07</div>
      <div class="dash" id="s2-d" style="left:{2120 + round(97.8 * 5.6)}px;top:600px;height:300px;opacity:0"></div>
      <div class="cap hide" id="s2-day" style="left:3020px;top:215px;width:620px;text-align:right"><span class="red" style="font-size:96px;font-weight:900">$2.2B</span><br>every single day</div>
      {fig("s2-host2", 3480, 430, 0.7)}

      {H("s2-h3", 3840, "And they’re not slowing down")}
      {doc_card("s2-d1", 4040, 300, 760, "Amazon Q3 2026 results", "Oct 29, 2026",
                ["“We continue to expect [[2026 cash capital expenditures to be approximately $220 billion|s2-m1]].”"])}
      {doc_card("s2-d2", 4860, 300, 760, "Meta Q3 2026 results", "Oct 2026",
                ["“We anticipate 2026 capital expenditures, including principal payments on finance leases, to be in the range of [[$135-145 billion|s2-m2]]…”"])}
      {fig("s2-host3", 4700, 640, 0.75)}
      {SRC("s2-src3", 3840, "Sources: Amazon 8-K Ex. 99.1 (Oct 29, 2026); Meta Q3 2026 results (Ex. 99.1)")}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s2-h", 0.2); inn("#s2-src", 0.6);
      {"".join(f'inn(["#s2-b{k}", "#s2-v{k}"], T.{k} - 0.15); grow("#s2-r{k}", {round(v * K)}, "#s2-v{k}").to(T.{k}, {round(v * K)}, 0.8, "expo.out");' for k, _, v, _ in rows)}
      const H = rig("s2-host");
      H.pose(T.amz, {{ aA: [100, -12] }}, 0.5).face(T.amz, "shocked").face(T.msft, "sweating").sweat(T.msft, T.add);
      // station B
      inn(["#s2-big", "#s2-bl"], T.add + 0.6);
      counter("#s2-big", (v) => "$" + Math.round(v) + "B").to(T.add + 0.6, 203, Math.max(1.2, T.two03 - T.add), "power2.out");
      inn(["#s2-la", "#s2-va"], T.dbl - 0.2); grow("#s2-ya", {round(97.8 * 5.6)}, "#s2-va").to(T.dbl, {round(97.8 * 5.6)}, 0.6, "expo.out");
      inn(["#s2-lb", "#s2-vb"], T.dbl + 0.5); grow("#s2-yb", {round(202.9 * 5.6)}, "#s2-vb").to(T.dbl + 0.5, {round(202.9 * 5.6)}, 1.0, "power2.inOut");
      tl.fromTo("#s2-d", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, T.dbl + 0.4);
      inn("#s2-day", T.day);
      const H2 = rig("s2-host2");
      H2.face(T.two03, "shocked").pose(T.two03, {{ aA: [140, -30], aB: [-140, 30] }}, 0.25, "back.out(2)")
        .face(T.day, "sweating").sweat(T.day, T.slow).pose(T.day + 0.2, {{ aA: [130, 61], aB: [-130, -61] }}, 0.35);
      // station C
      inn("#s2-d1", T.g220 - 0.6); hl("#s2-m1", T.g220, 0.9);
      inn("#s2-d2", T.g135 - 0.6); hl("#s2-m2", T.g135, 0.8); inn("#s2-src3", T.g220);
      rig("s2-host3").face(T.slow, "confused").pose(T.out, {{ aA: [100, -12] }}, 0.5).face(T.out, "neutral");
    """
    for k in ("amz", "alp", "msft", "meta"):
        sc.sfx(T[k], "click")
    sc.sfx(T["two03"], "thud"); sc.sfx(T["day"], "click2"); sc.sfx(T["g220"], "click"); sc.sfx(T["g135"], "click2")
    write(sc, world, js, [(T["add"] - 0.4, 1), (T["slow"] - 0.4, 2)], 3)


# ====================================================================== 3 where it lands
def s3():
    sc = Scene(3); c = sc.c
    T = dict(here=c("comes out here"), rev=c("one hundred and fifteen"), fifty7=c("fifty-seven"), dbl=c("doubled"),
             f59=c("fifty-nine"), look=c("look at who paid"), fourteen=c("fourteen"), t36=c("thirty-six"),
             name=c("doesn't name them"), know=c("we know"))
    src_pts = [(560, 330), (560, 470), (560, 610), (560, 750)]
    paths = [(f"s3-f{i}", f"M{x + 230} {y} C{x + 520} {y} {1040 - 120} 520 1040 540", "#4cc38a", None)
             for i, (x, y) in enumerate(src_pts)]
    badges = "".join(badge(f"s3-b{i}", x - 330, y - 32, n, COL[k])
                     for i, ((x, y), (n, k)) in enumerate(zip(src_pts, [("Amazon", "amazon"), ("Alphabet", "alphabet"),
                                                                        ("Microsoft", "microsoft"), ("Meta", "meta")])))
    pk = "".join(f'<div class="packet hide" id="s3-p{i}" style="font-size:28px;padding:4px 10px">$</div>' for i in range(4))
    world = f"""
      {H("s3-h", 0, "Where the money lands")}
      {badges}
      {flow_svg("s3", paths, w=3840)}
      {pk}
      <div class="node" id="s3-nv" style="left:1060px;top:430px;width:660px;height:240px;border-color:{COL['nvidia']};flex-direction:column;align-items:flex-start;padding:24px 30px;justify-content:flex-start">
        <div style="font-size:30px;color:#77777b">Nvidia revenue, one quarter</div></div>
      <div class="lbl" style="left:1090px;top:500px;font-size:28px">year earlier</div>
      <div class="bar" id="s3-r0" style="left:1090px;top:536px;width:{round(57.0 * 4)}px;height:52px;background:#77777b"></div>
      <div class="val hide" id="s3-v0" style="left:1104px;top:538px;font-size:40px">$57.0B</div>
      <div class="lbl" style="left:1090px;top:596px;font-size:28px">Oct 2026 quarter</div>
      <div class="bar" id="s3-r1" style="left:1090px;top:630px;width:{round(115.8 * 4)}px;height:52px;background:#4cc38a"></div>
      <div class="val green hide" id="s3-v1" style="left:1104px;top:632px;font-size:40px">$115.8B</div>
      <div class="cap green hide" id="s3-delta" style="left:1090px;top:720px">+$58.8B in a year <span class="tag">our calculation</span></div>
      {fig("s3-nvf", 1500, 120, 0.72, "nvidia")}
      {SRC("s3-src", 0, "Source: NVIDIA 8-K, Q3 FY2027 supplemental financial information (quarter ended Oct 25, 2026)")}

      {H("s3-h2", 1920, "Who paid?")}
      <div class="lbl hide" id="s3-tl" style="left:2120px;top:300px">Nvidia revenue, quarter ended Oct 25, 2026 = 100%</div>
      <div class="bar" id="s3-cb" style="left:2120px;top:345px;width:1500px">
        <div class="seg" style="left:0;width:206px;background:#4cc38a">A 14%</div>
        <div class="seg" style="left:210px;width:161px;background:#4cc38a">B 11%</div>
        <div class="seg" style="left:375px;width:161px;background:#4cc38a">C 11%</div>
        <div class="seg" style="left:540px;width:960px;background:#2a2b2e;color:#77777b">everyone else</div></div>
      <div class="cap hide" id="s3-36" style="left:2120px;top:500px"><span class="green" style="font-size:96px;font-weight:900">≈ 36%</span><br>from three unnamed buyers <span class="tag">our calculation</span></div>
      {doc_card("s3-doc", 2920, 520, 760, "NVIDIA Q3 FY2027 supplemental", "Nov 2026",
                ["Direct customers represented [[14%, 11%, and 11% of total revenue|s3-m1]]."])}
      {fig("s3-host", 2700, 690, 0.7)}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s3-h", 0.2); inn(Array.from({{ length: 4 }}, (_, i) => "#s3-b" + i), 0.3, 0.12); inn("#s3-src", 0.8);
      Array.from({{ length: 4 }}, (_, i) => draw("#s3-f" + i, 0.5 + i * 0.12, 0.8));
      for (let i = 0; i < 4; i++) {{
        const P = pathPacket("s3-p" + i, "#s3-f" + i, 34, 40); inn("#s3-p" + i, T.here + i * 0.25);
        for (let t = T.here + i * 0.25; t < T.look - 1.6; t += 2.0) P.to(t, 1, 1.4, "power1.in").to(t + 1.5, 0, 0.01);
      }}
      glow("#s3-nv", T.here + 1.4, GREEN);
      inn("#s3-v0", T.fifty7 - 0.1); grow("#s3-r0", {round(57.0 * 4)}, "#s3-v0").to(T.fifty7, {round(57.0 * 4)}, 0.6, "expo.out");
      inn("#s3-v1", T.rev - 0.1); grow("#s3-r1", {round(115.8 * 4)}, "#s3-v1").to(T.rev, {round(115.8 * 4)}, 0.9, "expo.out");
      inn("#s3-delta", T.f59);
      rig("s3-nvf").face(T.rev, "confident").pose(T.dbl, {{ aA: [150, 10], aB: [-150, -10] }}, 0.35, "back.out(2)");
      // station B
      inn("#s3-tl", T.look + 0.6); grow("#s3-cb", 1500).to(T.look + 0.7, 1500, 1.0, "power2.inOut");
      inn("#s3-doc", T.fourteen - 0.5); hl("#s3-m1", T.fourteen, 1.2);
      inn("#s3-36", T.t36);
      const H = rig("s3-host");
      H.pose(T.fourteen, {{ aA: [110, -15] }}, 0.5).face(T.t36, "shocked").face(T.name, "confused")
       .pose(T.name, {{ aA: [55, -95], aB: [-55, 95] }}, 0.5).face(T.know, "confident");
    """
    sc.sfx(T["here"], "whoosh2"); sc.sfx(T["rev"], "click"); sc.sfx(T["f59"], "pop"); sc.sfx(T["fourteen"], "click"); sc.sfx(T["t36"], "thud")
    write(sc, world, js, [(T["look"] - 0.4, 1)], 2)


# ====================================================================== 4 Nvidia and OpenAI
def s4():
    sc = Scene(4); c = sc.c
    T = dict(back=c("back to that"), loi=c("letter of intent"), ten=c("ten gigawatts"), hb=c("one hundred billion", n=1),
             five=c("five months later"), fin=c("finalizing"), noa=c("no assurance"), two=c("two days after"),
             nv30=c("thirty billion dollars from nvidia"), amz=c("fifty billion from amazon"), sb=c("thirty billion from softbank"),
             three=c("three gigawatts"), month=c("a month later"), b122=c("one hundred and twenty-two"),
             fleet=c("training fleet"), intent=c("intention"), commit=c("commitment"), shape=c("shape"),
             out=c("money flows out"), orders=c("orders for nvidia"))
    top, bot = loop_paths("s4", (8120, 540), (9000, 540))
    world = f"""
      {H("s4-h", 0, "Read the announcement closely")}
      {doc_card("s4-d1", 200, 290, 1000, "NVIDIA Newsroom", "Sept 22, 2025",
                ["OpenAI and NVIDIA today announced a [[letter of intent|s4-m1]] for a landmark strategic partnership…",
                 "…build and deploy [[at least 10 gigawatts|s4-m2]] of AI data centers with NVIDIA systems…",
                 "NVIDIA intends to invest [[up to $100 billion|s4-m3]] in OpenAI…"])}
      <div class="packet hide" id="s4-ghost" style="left:1340px;top:360px;font-size:60px;padding:18px 30px;background:transparent;color:#4cc38a;border:4px dashed #4cc38a;box-shadow:none">$100B</div>
      <div class="lbl hide" id="s4-gl" style="left:1340px;top:480px">an <b>intention</b>, not a signed deal</div>
      {fig("s4-host", 1450, 540, 0.9)}
      {SRC("s4-src", 0, "Source: NVIDIA Newsroom, Sept 22, 2025")}

      {H("s4-h2", 1920, "Five months later")}
      {doc_card("s4-d2", 2120, 300, 1100, "NVIDIA Form 10-K, fiscal 2026", "filed Feb 25, 2026",
                ["…[[finalizing an investment and partnership agreement with OpenAI|s4-m4]]…",
                 "…[[no assurance that we will enter into an investment and partnership agreement with OpenAI|s4-m5|r]]…"])}
      {fig("s4-host2", 3360, 520, 0.9)}
      {SRC("s4-src2", 1920, "Source: NVIDIA Form 10-K for fiscal year ended Jan 25, 2026 (excerpts)")}

      {H("s4-h3", 3840, "Two days later: a new funding round")}
      {doc_card("s4-d3", 4040, 290, 1000, "OpenAI, “Scaling AI for everyone”", "Feb 27, 2026",
                ["This includes $30B from SoftBank, [[$30B from NVIDIA|s4-m6]], and $50B from Amazon.",
                 "…including the use of [[3 GW of dedicated inference capacity and 2 GW of training on Vera Rubin systems|s4-m7]]"])}
      {badge("s4-bn", 5180, 320, "NVIDIA · $30B", COL["nvidia"])}
      {badge("s4-ba", 5180, 410, "Amazon · $50B", COL["amazon"])}
      {badge("s4-bs", 5180, 500, "SoftBank · $30B", COL["softbank"])}
      {SRC("s4-src3", 3840, "Source: OpenAI, “Scaling AI for everyone”, Feb 27, 2026")}

      {H("s4-h4", 5760, "The round closes")}
      {doc_card("s4-d4", 5960, 300, 1200, "OpenAI, “Accelerating the next phase of AI”", "Mar 31, 2026",
                ["…[[$122 billion in committed capital at a post money valuation of $852 billion|s4-m8]].",
                 "Our training fleet and the majority of our inference stack [[continue to run on Nvidia GPUs|s4-m9]]…"])}
      {SRC("s4-src4", 5760, "Source: OpenAI, “Accelerating the next phase of AI”, Mar 31, 2026")}

      {H("s4-h5", 7680, "Same shape")}
      {fig("s4-nv", 7920, 400, 1.0, "nvidia", "Nvidia")}
      {fig("s4-oa", 9000, 400, 1.0, "openai", "OpenAI")}
      {flow_svg("s4", [("s4-f1", top, "#4cc38a", None), ("s4-f2", bot, "#77777b", None)], w=9600)}
      <div class="packet hide" id="s4-p0" style="background:transparent;color:#4cc38a;border:3px dashed #4cc38a;box-shadow:none">$100B</div>
      <div class="packet hide" id="s4-p1">$30B</div>{"".join('<div class="trail s4-p1-tr"></div>' for _ in range(4))}
      <div class="packet hide" id="s4-p2" style="background:#ece8df;box-shadow:none">Nvidia systems</div>{"".join('<div class="trail s4-p2-tr" style="background:#ece8df"></div>' for _ in range(3))}
      <div class="cap hide" id="s4-c1" style="left:7880px;top:850px"><span class="green">intention</span> $100B · <span class="green">commitment</span> $30B</div>
    """
    js = f"""
      const T = {json.dumps(T)};
      inn(["#s4-h", "#s4-d1", "#s4-src"], T.back, 0.15);
      hl("#s4-m1", T.loi); hl("#s4-m2", T.ten); hl("#s4-m3", T.hb);
      inn(["#s4-ghost", "#s4-gl"], T.hb + 0.8);
      const H = rig("s4-host"); H.pose(T.loi, {{ aA: [100, -12] }}, 0.5).face(T.loi, "confident").face(T.hb + 0.8, "confused");
      inn(["#s4-h2", "#s4-d2", "#s4-src2"], T.five + 0.5, 0.15); hl("#s4-m4", T.fin, 1.2); hl("#s4-m5", T.noa, 1.6);
      rig("s4-host2").face(T.noa, "shocked").face(T.noa + 1.4, "sweating").sweat(T.noa + 1.4, T.two);
      inn(["#s4-h3", "#s4-d3", "#s4-src3"], T.two + 0.5, 0.15);
      hl("#s4-m6", T.nv30); inn("#s4-bn", T.nv30); inn("#s4-ba", T.amz); inn("#s4-bs", T.sb); hl("#s4-m7", T.three, 1.4);
      inn(["#s4-h4", "#s4-d4", "#s4-src4"], T.month + 0.5, 0.15); hl("#s4-m8", T.b122, 1.2); hl("#s4-m9", T.fleet + 1.2, 1.0);
      // the loop, redrawn with real numbers
      inn("#s4-h5", T.intent - 0.6);
      draw("#s4-f1", T.intent - 0.3, 0.9); draw("#s4-f2", T.intent, 0.9);
      const G = pathPacket("s4-p0", "#s4-f1", 120, 52), P1 = pathPacket("s4-p1", "#s4-f1", 90, 52), P2 = pathPacket("s4-p2", "#s4-f2", 200, 52);
      inn("#s4-p0", T.intent); G.to(T.intent, 0.5, 1.0, "power2.out");
      tl.fromTo("#s4-p0", {{ opacity: 1 }}, {{ opacity: 0.25, duration: 0.6, immediateRender: false }}, T.commit);
      inn("#s4-p1", T.commit);
      for (let t = T.commit; t < {sc.dur - 1.4}; t += 3.0) P1.to(t, 1, 1.5, "power1.inOut").to(t + 1.6, 0, 0.01);
      inn("#s4-p2", T.orders);
      for (let t = T.orders; t < {sc.dur - 1.4}; t += 3.0) P2.to(t, 1, 1.5, "power1.inOut").to(t + 1.6, 0, 0.01);
      inn("#s4-c1", T.commit + 0.4);
      rig("s4-nv").face(T.out, "confident").pose(T.out, {{ aB: [-80, 0] }}, 0.5);
      rig("s4-oa").face(T.orders, "confident").pose(T.orders, {{ aA: [80, 0] }}, 0.5);
    """
    for k in ("loi", "ten", "hb", "fin", "nv30", "amz", "sb", "three", "b122"):
        sc.sfx(T[k], "click" if k[0] in "lhnt" else "click2")
    sc.sfx(T["noa"], "thud"); sc.sfx(T["commit"], "pop")
    write(sc, world, js, [(T["five"], 1), (T["two"], 2), (T["month"], 3), (T["intent"] - 1.1, 4)], 5)


# ====================================================================== 5 AMD
def s5():
    sc = Scene(5); c = sc.c
    T = dict(amd=c("amd found"), six=c("six gigawatts"), warrant=c("warrant"), cent=c("one cent"),
             vest=c("those shares vest"), first=c("first tranche"), scale=c("scale up"), cfo=c("chief financial officer"),
             tens=c("tens of billions"), plain=c("in plain english"))
    T["say"] = c.words_of("the customer gets paid in the seller's stock, for buying the seller's product.")
    boxes = "".join(f'<div class="node" id="s5-k{i}" style="left:{2420 + i * 175}px;top:470px;width:140px;height:110px;font-size:28px;color:#77777b">GW {i + 1}</div>' for i in range(6))
    shares = "".join(f'<div class="packet hide" id="s5-s{i}" style="background:#ece8df;box-shadow:none;font-size:28px">shares</div>' for i in range(6))
    world = f"""
      {H("s5-h", 0, "AMD pays in its own stock")}
      {doc_card("s5-doc", 200, 280, 1100, "AMD Form 8-K, Exhibit 99.1", "Oct 6, 2025",
                ["…announced a [[6 gigawatt agreement|s5-m1]] to power OpenAI’s next-generation AI infrastructure.",
                 "AMD has issued OpenAI a [[warrant for up to 160 million shares|s5-m2]] of AMD common stock…",
                 "“Our partnership with OpenAI is expected to deliver [[tens of billions of dollars in revenue|s5-m3]] for AMD…”"])}
      {badge("s5-cent", 1380, 330, "exercise price: $0.01 / share", "#ece8df")}
      {fig("s5-host", 1460, 470, 0.9)}
      {SRC("s5-src", 0, "Sources: AMD Form 8-K and Exhibit 99.1, Oct 6, 2025")}

      {H("s5-h2", 1920, "Vesting as the gigawatts arrive")}
      {fig("s5-amd", 2080, 330, 0.95, "#9a9aa0", "AMD")}
      {fig("s5-oa", 3560, 330, 0.95, "openai", "OpenAI")}
      {boxes}{shares}
      <div class="packet hide" id="s5-gpu" style="background:#ece8df;box-shadow:none">GPUs →</div>
      <div class="cap" id="s5-cap" style="left:2120px;top:780px;width:1520px">{words_html("the customer gets paid in the seller's stock, for buying the seller's product.", "w hide", {7: "green", 10: "red"})}</div>
    """
    js = f"""
      const T = {json.dumps(T)};
      inn(["#s5-h", "#s5-doc", "#s5-src"], T.amd, 0.15);
      hl("#s5-m1", T.six); hl("#s5-m2", T.warrant, 1.0); inn("#s5-cent", T.cent); hl("#s5-m3", T.tens, 1.0);
      rig("s5-host").pose(T.warrant, {{ aA: [100, -12] }}, 0.5).face(T.warrant, "shocked").face(T.cent, "confused");
      // station B: tranche boxes fill as GPUs ship; shares fly back
      const gpu = packet("s5-gpu", (u) => [2300 + u * 1260, 420], 150, 52);
      const fills = [T.first, T.first + 1.2, T.first + 2.0, T.first + 2.8, T.first + 3.6, T.scale + 0.6];
      inn("#s5-gpu", T.first - 0.8);
      fills.forEach((t, i) => {{
        gpu.to(t - 0.75, 1, 0.7, "power1.inOut").to(t, 0, 0.01);
        glow("#s5-k" + i, t, GREEN); tl.fromTo("#s5-k" + i, {{ color: GREY }}, {{ color: GREEN, duration: 0.2, immediateRender: false }}, t);
        const S = packet("s5-s" + i, (u) => [2490 + i * 175 + u * (3640 - 2490 - i * 175), 600 - Math.sin(u * Math.PI) * 120], 110, 44);
        inn("#s5-s" + i, t + 0.1); S.to(t + 0.1, 1, 1.1, "power1.inOut"); out("#s5-s" + i, t + 1.25);
      }});
      rig("s5-amd").face(T.first, "confident").pose(T.first, {{ aB: [-80, 0] }}, 0.5);
      rig("s5-oa").face(T.first + 1.2, "confident").pose(T.first + 1.2, {{ aA: [150, 10], aB: [-150, -10] }}, 0.35, "back.out(2)");
      say("#s5-cap .w", T.say);
    """
    sc.sfx(T["six"], "click"); sc.sfx(T["warrant"], "click2"); sc.sfx(T["cent"], "pop"); sc.sfx(T["tens"], "click")
    for i, t in enumerate([T["first"], T["first"] + 1.2, T["first"] + 2.0, T["first"] + 2.8, T["first"] + 3.6, T["scale"] + 0.6]):
        sc.sfx(t, "pop" if i % 2 == 0 else "click2")
    write(sc, world, js, [(T["vest"] - 0.4, 1)], 2)


# ====================================================================== 6 Microsoft
def s6():
    sc = Scene(6); c = sc.c
    T = dict(ms=c("then there's microsoft"), b135=c("one hundred and thirty-five"), t27=c("twenty-seven"),
             b250=c("two hundred and fifty"), landlord=c("landlord"), backlog=c("backlog"), b625=c("six hundred and twenty-five"),
             f45=c("forty-five"), b280=c("two hundred and eighty"), profits=c("profits now move"), b31=c("three point one"),
             m207=c("two hundred and seven"), owner=c("owner and landlord"), both=c("both sides"))
    arrow = f"M2900 470 C2900 260 2400 260 2400 440"
    world = f"""
      {H("s6-h", 0, "Microsoft plays every role")}
      {fig("s6-ms", 260, 360, 1.0, "microsoft", "Microsoft")}
      {fig("s6-oa", 1300, 360, 1.0, "openai", "OpenAI")}
      <svg style="position:absolute;left:820px;top:330px;width:320px;height:320px;overflow:visible" viewBox="-160 -160 320 320">
        <circle r="150" fill="#1a1b1e" stroke="#f4f4f5" stroke-width="4"/>
        <path id="s6-wedge" d="M0 0 L0 -150 A150 150 0 0 1 148.8 18.8 Z" fill="#2f7de1" opacity="0"/>
        <text y="12" text-anchor="middle" fill="#77777b" font-size="28" font-family="Inter">OpenAI</text></svg>
      <div class="cap hide" id="s6-27" style="left:820px;top:680px;width:340px;text-align:center"><span style="color:#2f7de1">≈27%</span> · ≈$135B</div>
      {doc_card("s6-d1", 200, 790, 1500, "Microsoft 8-K Ex. 99.2, “The next chapter of the Microsoft–OpenAI partnership”", "Oct 28, 2025",
                ["…[[roughly 27 percent on an as-converted diluted basis|s6-m1]] … OpenAI has contracted to purchase [[an incremental $250B of Azure services|s6-m2]]"])}

      {H("s6-h2", 1920, "Shareholder and landlord")}
      {fig("s6-ms2", 2160, 400, 1.0, "microsoft", "Microsoft")}
      {fig("s6-oa2", 3000, 400, 1.0, "openai", "OpenAI")}
      {flow_svg("s6", [("s6-f1", arrow, "#2f7de1", None)], w=5760)}
      <div class="cap hide" id="s6-250" style="left:2480px;top:230px;color:#2f7de1">$250B of Azure</div>
      {badge("s6-r1", 3400, 420, "shareholder", "#2f7de1")}
      {badge("s6-r2", 3400, 510, "landlord", "#2f7de1")}

      {H("s6-h3", 3840, "Microsoft’s backlog")}
      <div class="lbl hide" id="s6-bl" style="left:4040px;top:330px">Commercial remaining performance obligation, Dec 31, 2025</div>
      <div class="bar" id="s6-bk" style="left:4040px;top:375px;width:1500px">
        <div class="seg" style="left:0;width:675px;background:#f4f4f5">OpenAI ≈45%</div>
        <div class="seg" style="left:679px;width:821px;background:#2f7de1;color:#ece8df">everyone else</div></div>
      <div class="val hide" id="s6-625" style="left:4040px;top:510px">$625B</div>
      <div class="cap hide" id="s6-280" style="left:4040px;top:590px">≈ $281B from one customer <span class="tag">our calculation</span></div>
      {doc_card("s6-d2", 4040, 690, 1300, "Microsoft FY26 Q2 earnings call", "Jan 28, 2026",
                ["“[[Approximately 45% of our commercial RPO balance is from OpenAI.|s6-m3]]”"])}

      {H("s6-h4", 5760, "Profits that move with OpenAI")}
      <div style="position:absolute;left:6000px;top:560px;width:900px;height:3px;background:#3a3b3f"></div>
      <div class="lbl" style="left:6020px;top:870px">Q1 FY2026</div><div class="lbl" style="left:6520px;top:870px">Q1 FY2027</div>
      <div class="abs" id="s6-neg" style="position:absolute;left:6020px;top:562px;width:220px;height:280px;background:#e5484d;border-radius:0 0 12px 12px;clip-path:inset(0 0 100% 0)"></div>
      <div class="val red hide" id="s6-vn" style="left:6020px;top:480px">−$3.1B</div>
      <div class="abs" id="s6-pos" style="position:absolute;left:6520px;top:540px;width:220px;height:20px;background:#4cc38a;border-radius:6px 6px 0 0;clip-path:inset(100% 0 0 0)"></div>
      <div class="val green hide" id="s6-vp" style="left:6520px;top:470px">+$207M</div>
      <div class="lbl hide" id="s6-nl" style="left:6000px;top:300px">Effect of OpenAI investment on Microsoft’s net income</div>
      <div class="node" id="s6-is1" style="left:7050px;top:340px;width:520px;height:90px">Revenue · Azure</div>
      <div class="node" id="s6-is2" style="left:7050px;top:460px;width:520px;height:90px">Other income · OpenAI stake</div>
      {doc_card("s6-d3", 6880, 620, 640, "Microsoft 8-K Ex. 99.1", "Oct 28, 2026",
                ["…[[a decrease in net income and diluted earnings per share of $3.1 billion and $0.41|s6-m4|r]], respectively."])}
      {SRC("s6-src4", 5760, "Sources: Microsoft 8-K Ex. 99.1, Oct 28, 2026; FY26 Q2 earnings call, Jan 28, 2026")}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s6-h", T.ms);
      tl.fromTo("#s6-wedge", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, T.b135);
      inn("#s6-27", T.t27); inn("#s6-d1", T.t27 + 0.3); hl("#s6-m1", T.t27 + 0.5); hl("#s6-m2", T.b250, 1.0);
      rig("s6-ms").face(T.b135, "confident").pose(T.b135, {{ aB: [-80, 0] }}, 0.5);
      // station B
      inn("#s6-h2", T.landlord - 1.8); draw("#s6-f1", T.landlord - 1.6, 1.0); inn("#s6-250", T.landlord - 1.2);
      inn("#s6-r1", T.landlord - 0.4); inn("#s6-r2", T.landlord); glow("#s6-r2", T.landlord, INK);
      rig("s6-ms2").face(T.landlord, "confident").pose(T.landlord, {{ aA: [150, 10], aB: [-150, -10] }}, 0.35, "back.out(2)");
      rig("s6-oa2").face(T.landlord, "confused");
      // station C: backlog
      inn(["#s6-h3", "#s6-bl"], T.backlog + 0.3, 0.1); grow("#s6-bk", 1500).to(T.b625 - 0.2, 1500, 1.0, "power2.inOut");
      inn("#s6-625", T.b625); inn("#s6-d2", T.f45 - 0.6); hl("#s6-m3", T.f45, 1.2); inn("#s6-280", T.b280);
      // station D: income swing
      inn(["#s6-h4", "#s6-nl", "#s6-src4"], T.profits + 0.5, 0.1);
      tl.fromTo("#s6-neg", {{ clipPath: "inset(0 0 100% 0)" }}, {{ clipPath: "inset(0 0 0% 0)", duration: 0.7, ease: "power3.out" }}, T.b31);
      inn("#s6-vn", T.b31 + 0.2); inn("#s6-d3", T.b31 + 0.4); hl("#s6-m4", T.b31 + 0.6, 1.4);
      tl.fromTo("#s6-pos", {{ clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.5, ease: "power3.out" }}, T.m207);
      inn("#s6-vp", T.m207 + 0.2);
      glow("#s6-is1", T.owner, INK); glow("#s6-is2", T.both, INK);
    """
    sc.sfx(T["b135"], "click"); sc.sfx(T["b250"], "pop"); sc.sfx(T["landlord"], "click2"); sc.sfx(T["b625"], "click")
    sc.sfx(T["f45"], "click2"); sc.sfx(T["b31"], "thud"); sc.sfx(T["m207"], "pop"); sc.sfx(T["both"], "click")
    write(sc, world, js, [(T["landlord"] - 2.4, 1), (T["backlog"] - 0.4, 2), (T["profits"] - 0.3, 3)], 4)


# ====================================================================== 7 same loop across the stack
def s7():
    sc = Scene(7); c = sc.c
    T = dict(see=c("you see it everywhere"), cw=c("coreweave is"), rents=c("rents out"), jan=c("in january"),
             b2=c("two billion"), p87=c("eighty-seven"), sept=c("in september"), b63=c("six point three"),
             obl=c("obligated"), supplier=c("supplier"), shareholder=c("shareholder"), backstop=c("backstop"),
             left=c("leftovers"), swap=c("swap the names"), b30=c("thirty billion dollars of azure"), b10=c("ten billion"),
             diff=c("different lab"), even=c("even openai's"), lists=c("lists its cloud"), anchors=c("two of the three"),
             also=c("also sell"))
    T["say"] = c.words_of("Different lab. Same loop.")
    pa = [("s7-fa", "M5010 450 C4880 330 4520 330 4400 450", "#4cc38a", None),
          ("s7-fb", "M5520 430 C5400 160 4620 160 4350 420", "#4cc38a", None),
          ("s7-fc", "M4320 772 C4500 812 4900 812 5060 772", "#d97757", None)]
    world = f"""
      {H("s7-h", 0, "The same loop, across the stack")}
      {fig("s7-nv", 260, 360, 1.0, "nvidia", "Nvidia")}
      {fig("s7-cw", 1420, 360, 1.0, "coreweave", "CoreWeave")}
      {badge("s7-hat1", 560, 330, "supplier", COL["nvidia"])}
      {badge("s7-hat2", 560, 420, "shareholder", COL["nvidia"])}
      {badge("s7-hat3", 560, 510, "backstop customer", COL["nvidia"])}
      {doc_card("s7-d1", 560, 640, 820, "CoreWeave 8-K", "Jan 2026",
                ["…[[22,935,780 shares|s7-m1]] … at a price of [[$87.20 per share|s7-m2]] for an aggregate purchase price of [[$2 billion|s7-m3]] in cash"])}
      {SRC("s7-src", 0, "Sources: CoreWeave 8-K (Jan 2026); CoreWeave Form 10-K FY2025 (“NVIDIA GPUs”)")}

      {H("s7-h2", 1920, "Nvidia, on three sides")}
      {doc_card("s7-d2", 2120, 300, 1100, "CoreWeave 8-K", "Sept 2025",
                ["…an order form … [[which has an initial value of $6.3 billion|s7-m4]]…",
                 "…[[NVIDIA is obligated to purchase the residual unsold capacity through April 13, 2032|s7-m5]]…"])}
      {fig("s7-host", 3360, 470, 0.9)}

      {H("s7-h3", 3840, "Now swap the names")}
      {fig("s7-an", 4200, 360, 0.9, "anthropic", "Anthropic")}
      {fig("s7-ms", 4950, 360, 0.9, "microsoft", "Microsoft")}
      {fig("s7-nv2", 5420, 360, 0.9, "nvidia", "Nvidia")}
      {flow_svg("s7", pa, w=7680)}
      <div class="lbl hide" id="s7-la" style="left:4610px;top:280px"><b class="green">up to $5B</b></div>
      <div class="lbl hide" id="s7-lb" style="left:4900px;top:165px"><b class="green">up to $10B</b></div>
      <div class="lbl hide" id="s7-lc" style="left:4560px;top:715px"><b style="color:#d97757">$30B of Azure compute</b></div>
      {doc_card("s7-d3", 4040, 830, 1500, "Anthropic", "Nov 18, 2025",
                ["…committed to purchase [[$30 billion of Azure compute capacity|s7-m6]]…"])}
      <div class="cap" id="s7-cap" style="left:5150px;top:120px">{words_html("Different lab. Same loop.", "w hide", {2: "green", 3: "green"})}</div>

      {H("s7-h4", 5760, "OpenAI says it out loud")}
      {doc_card("s7-d4", 5960, 290, 1520, "OpenAI, “Accelerating the next phase of AI”", "Mar 31, 2026",
                ["…anchored by our strategic partners [[Amazon, NVIDIA, and SoftBank|s7-m7]]…",
                 "…[[cloud through Microsoft, Oracle, AWS, CoreWeave, and Google Cloud|s7-m8]]…",
                 "…[[silicon through NVIDIA, AMD, AWS Trainium|s7-m9]], Cerebras, and our own chip in partnership with Broadcom…"])}
      {badge("s7-x1", 6060, 760, "Amazon: investor → AWS supplier", COL["amazon"])}
      {badge("s7-x2", 6860, 760, "NVIDIA: investor → GPU supplier", COL["nvidia"])}
      {SRC("s7-src4", 5760, "Sources: Anthropic, Nov 18, 2025; OpenAI, Mar 31, 2026")}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s7-h", T.see - 0.3);
      inn("#s7-hat1", T.rents); inn("#s7-src", T.rents);
      inn("#s7-d1", T.jan); hl("#s7-m3", T.b2); hl("#s7-m2", T.p87); hl("#s7-m1", T.p87 + 0.6); inn("#s7-hat2", T.b2);
      rig("s7-nv").face(T.b2, "confident").pose(T.b2, {{ aB: [-80, 0] }}, 0.5);
      rig("s7-cw").face(T.rents, "confident");
      inn(["#s7-h2", "#s7-d2"], T.sept + 0.5, 0.1); hl("#s7-m4", T.b63, 1.0); hl("#s7-m5", T.obl, 1.8);
      inn("#s7-hat3", T.backstop);
      [["#s7-hat1", T.supplier], ["#s7-hat2", T.shareholder], ["#s7-hat3", T.backstop]].forEach(([s, t]) => {{ glow(s, t, GREEN); unglow(s, t + 0.9, GREEN); }});
      rig("s7-host").face(T.obl, "shocked").face(T.left, "confident").pose(T.left, {{ aA: [55, -95], aB: [-55, 95] }}, 0.5);
      inn(["#s7-h3", "#s7-d3"], T.swap + 0.4, 0.1); hl("#s7-m6", T.b30, 1.0);
      draw("#s7-fc", T.b30, 1.0); inn("#s7-lc", T.b30 + 0.6);
      draw("#s7-fa", T.b10 + 0.3, 0.8); inn("#s7-la", T.b10 + 0.6); draw("#s7-fb", T.b10, 0.8); inn("#s7-lb", T.b10 + 0.3);
      rig("s7-an").face(T.b10, "confident").pose(T.b10 + 0.2, {{ aA: [150, 10], aB: [-150, -10] }}, 0.35, "back.out(2)");
      say("#s7-cap .w", T.say);
      inn(["#s7-h4", "#s7-d4", "#s7-src4"], T.even + 0.4, 0.1);
      hl("#s7-m8", T.lists, 1.4); hl("#s7-m7", T.anchors, 1.0); hl("#s7-m9", T.also, 1.0);
      inn("#s7-x1", T.also); inn("#s7-x2", T.also + 0.3); glow("#s7-x1", T.also + 0.2, INK); glow("#s7-x2", T.also + 0.5, INK);
    """
    for k in ("b2", "b63", "obl", "b30", "b10", "lists", "also"):
        sc.sfx(T[k], "click" if k in ("b2", "b30", "lists") else "click2")
    sc.sfx(T["backstop"], "pop"); sc.sfx(T["left"], "pop")
    write(sc, world, js, [(T["sept"] - 0.3, 1), (T["swap"] - 0.4, 2), (T["even"] - 0.4, 3)], 4)


# ====================================================================== 8 Oracle
def s8():
    sc = Scene(8); c = sc.c
    T = dict(oracle=c("then there's oracle"), b664=c("six hundred and sixty-four"), thirteen=c("thirteen"),
             b86=c("eighty-six"), years=c("stretches out"), meanwhile=c("meanwhile"), b285=c("twenty-eight and a half"),
             b85=c("eight and a half"), b125=c("one hundred and twenty-five"), building=c("building now"))
    W = 1500
    bonds = "".join(f'<div class="node hide s8-bond" style="left:{3080 + (i % 4) * 140}px;top:{700 - (i // 4) * 74}px;width:128px;height:64px;font-size:28px;color:#77777b">note</div>' for i in range(12))
    world = f"""
      {H("s8-h", 0, "Oracle’s long promise")}
      <div class="lbl hide" id="s8-bl" style="left:200px;top:300px">Remaining performance obligations, Aug 31, 2026</div>
      <div class="bar" id="s8-bk" style="left:200px;top:345px;width:{W}px">
        <div class="seg" style="left:0;width:{round(W * 0.13)}px;background:#c74634;color:#ece8df">12 mo</div>
        <div class="seg" style="left:{round(W * 0.13) + 4}px;width:{W - round(W * 0.13) - 4}px;background:#2a2b2e;color:#77777b;border:2px dashed #55565b">… years</div></div>
      <div class="val hide" id="s8-664" style="left:200px;top:480px">$664B</div>
      <div class="cap hide" id="s8-86" style="left:200px;top:560px"><span style="color:#c74634">≈ $86B</span> in the next 12 months <span class="tag">our calculation</span></div>
      {doc_card("s8-d1", 200, 660, 1100, "Oracle Form 10-Q", "quarter ended Aug 31, 2026",
                ["Remaining performance obligations were $664 billion … [[we expect to recognize approximately 13%|s8-m1]] as revenues over the next twelve months"])}
      {fig("s8-host", 1440, 520, 0.9)}
      <div class="tag hide" id="s8-nn" style="left:1340px;top:900px">Customers not named here.</div>

      {H("s8-h2", 1920, "Building now, paying later")}
      <div class="lbl" style="left:2140px;top:870px">year earlier</div><div class="lbl" style="left:2460px;top:870px">Aug 2026 quarter</div>
      <div class="abs" id="s8-c0" style="position:absolute;left:2140px;top:460px;width:220px;height:400px;background:#77777b;border-radius:12px 12px 0 0;clip-path:inset(100% 0 0 0)"></div>
      <div class="val hide" id="s8-v0" style="left:2140px;top:800px">$8.5B</div>
      <div class="abs" id="s8-c1" style="position:absolute;left:2460px;top:460px;width:220px;height:400px;background:#c74634;border-radius:12px 12px 0 0;clip-path:inset(100% 0 0 0)"></div>
      <div class="val hide" id="s8-v1" style="left:2460px;top:800px">$28.5B</div>
      <div class="lbl hide" id="s8-cl" style="left:2140px;top:300px">Capital expenditures, one quarter · <b>×3.4</b> &nbsp;<span class="tag">(our calculation)</span></div>
      {bonds}
      <div class="cap hide" id="s8-125" style="left:3080px;top:330px;width:640px">$125.0B<br><span class="tag" style="font-size:30px">senior notes &amp; other long-term borrowings</span></div>
      {SRC("s8-src", 1920, "Source: Oracle Form 10-Q, quarter ended Aug 31, 2026")}
    """
    js = f"""
      const T = {json.dumps(T)};
      inn(["#s8-h", "#s8-bl"], T.oracle, 0.1); grow("#s8-bk", {W}).to(T.b664 - 0.2, {W}, 1.2, "power2.inOut"); inn("#s8-664", T.b664);
      inn("#s8-d1", T.thirteen - 0.5); hl("#s8-m1", T.thirteen, 1.0); inn("#s8-86", T.b86); inn("#s8-nn", T.years);
      rig("s8-host").pose(T.years, {{ aB: [-150, -40] }}, 0.5).face(T.years, "confused");
      const bar = (s, v, H) => {{ const e = document.querySelector(s); return val(0, (h) => e.style.clipPath = "inset(" + (H - h).toFixed(1) + "px 0 0 0 round 12px)"); }};
      inn(["#s8-h2", "#s8-cl", "#s8-src"], T.meanwhile + 0.5, 0.1);
      bar("#s8-c1", 0, 400).to(T.b285, 400, 0.7, "expo.out"); inn("#s8-v1", T.b285 + 0.3);
      bar("#s8-c0", 0, 400).to(T.b85, 119, 0.6, "expo.out"); inn("#s8-v0", T.b85 + 0.3);
      inn(".s8-bond", T.b125 - 0.6, 0.05); inn("#s8-125", T.b125);
    """
    sc.sfx(T["b664"], "click"); sc.sfx(T["thirteen"], "click2"); sc.sfx(T["b285"], "thud"); sc.sfx(T["b125"], "thud")
    write(sc, world, js, [(T["meanwhile"] - 0.3, 1)], 2)


# ====================================================================== 9 who pays
def s9():
    sc = Scene(9); c = sc.c
    T = dict(who=c("who is actually paying"), follow=c("follow the green"), three=c("three exits"), e1=c("exit one"),
             fcf=c("free cash flow is"), alph=c("alphabet brought in"), b42=c("forty-two billion"), b51=c("fifty-one billion"),
             neg91=c("nine point one"), meta=c("meta's was"), amz=c("amazon's free cash flow"), b424=c("forty-two point four"),
             owners=c("back to owners"), e2=c("exit two"), debt=c("financed with debt"), e3=c("exit three"),
             only=c("only money"), deals=c("the vendor investments"), circ=c("circular money"))
    T["say1"] = c.words_of("Circular money isn't fake money.")
    T["say2"] = c.words_of("But it only becomes profit when the outside world pays for what the loop produces.")
    names = [("Nvidia", "nvidia"), ("OpenAI", "openai"), ("Microsoft", "microsoft"), ("AMD", "amd"),
             ("CoreWeave", "coreweave"), ("Anthropic", "anthropic"), ("Oracle", "oracle"), ("Amazon", "amazon")]
    import math
    ring = ""
    for i, (n, k) in enumerate(names):
        a = -math.pi / 2 + i * 2 * math.pi / len(names)
        x, y = 960 + 360 * math.cos(a), 560 + 250 * math.sin(a)
        ring += badge(f"s9-n{i}", round(x - 95), round(y - 32), n, COL[k])
    circle = "M960 290 A380 270 0 1 1 959.9 290"
    world = f"""
      {H("s9-h", 0, "So who’s actually paying?")}
      {flow_svg("s9", [("s9-ring", circle, "#4cc38a", None),
                       ("s9-x1", "M600 560 C460 560 330 600 210 640", "#e5484d", None),
                       ("s9-x2", "M960 840 C960 900 960 930 960 990", "#e5484d", None),
                       ("s9-x3", "M1760 640 C1640 600 1480 560 1350 560", "#4cc38a", None)], w=9600)}
      {"".join(f'<div class="packet hide" id="s9-p{i}" data-layout-allow-overlap style="font-size:28px;padding:4px 10px">$</div>' for i in range(3))}
      {ring}
      <div class="cap hide" id="s9-o1" style="left:210px;top:660px;color:#e5484d">shareholders</div>
      <div class="cap hide" id="s9-o2" style="left:1000px;top:930px;color:#e5484d">lenders</div>
      <div class="cap hide" id="s9-o3" style="left:1420px;top:660px;color:#4cc38a">end customers</div>

      {H("s9-h2", 1920, "Exit one: shareholders")}
      <div class="lbl hide" id="s9-def" style="left:2120px;top:225px;width:1520px;white-space:normal;font-size:32px"><b>Free cash flow</b> = cash from operations − investment in property &amp; equipment</div>
      <div class="lbl hide" id="s9-al" style="left:2120px;top:310px">Alphabet, Q3 2026</div>
      <div class="bar" id="s9-ab1" style="left:2120px;top:350px;width:{round(42.29 * 20)}px;height:80px;background:#4cc38a"></div>
      <div class="val hide" id="s9-av1" style="left:2146px;top:364px;font-size:44px">$42.3B in</div>
      <div class="bar" id="s9-ab2" style="left:2120px;top:440px;width:{round(51.355 * 20)}px;height:80px;background:#e5484d"></div>
      <div class="val red hide" id="s9-av2" style="left:2146px;top:454px;font-size:44px">$51.4B out</div>
      <div class="lbl hide" id="s9-fl" style="left:2120px;top:570px">Free cash flow</div>
      <div class="cap hide" id="s9-f1" style="left:2120px;top:620px;color:#e5484d">Alphabet −$9.1B</div>
      <div class="cap hide" id="s9-f2" style="left:2120px;top:690px;color:#e5484d">Meta −$2.1B</div>
      <div class="cap hide" id="s9-f3" style="left:2120px;top:760px;color:#e5484d">Amazon −$42.4B <span class="tag" style="font-size:28px">(trailing twelve months)</span></div>
      {fig("s9-sh", 3300, 470, 0.95, "#77777b", "Shareholder")}
      {SRC("s9-src2", 1920, "Sources: Alphabet 8-K Ex. 99.1 (Oct 28, 2026); Meta Q3 2026 results; Amazon 8-K Ex. 99.1 (Oct 29, 2026)")}

      {H("s9-h3", 3840, "Exit two: lenders")}
      {"".join(f'<div class="node hide s9-bond" style="left:{4140 + (i % 5) * 170}px;top:{760 - (i // 5) * 80}px;width:150px;height:66px;font-size:28px;color:#77777b">note</div>' for i in range(15))}
      <div class="cap hide" id="s9-125" style="left:5100px;top:420px">Oracle: <span style="color:#c74634">$125.0B</span><br><span class="tag" style="font-size:30px">senior notes &amp; other long-term borrowings</span></div>
      {SRC("s9-src3", 3840, "Source: Oracle Form 10-Q, quarter ended Aug 31, 2026")}

      {H("s9-h4", 5760, "Exit three: end customers")}
      {"".join(fig(f"s9-c{i}", 5980 + i * 170, 560, 0.55, "#4cc38a") for i in range(5))}
      {flow_svg("s9b", [("s9-in", "M6900 600 C7100 520 7250 520 7420 560", "#4cc38a", None)], w=9600)}
      <div class="node" id="s9-loop" style="left:7440px;top:450px;width:240px;height:240px;border-radius:50%;border-color:#4cc38a">the loop</div>
      <div class="cap hide" id="s9-onl" style="left:5960px;top:300px">the only money that enters <span class="green">from outside</span></div>

      {H("s9-h5", 7680, "")}
      <div class="cap" id="s9-l1" style="left:7880px;top:380px;font-size:72px;font-weight:900;width:1520px">{words_html("Circular money isn't fake money.", "w hide")}</div>
      <div class="cap" id="s9-l2" style="left:7880px;top:500px;font-size:56px;width:1520px">{words_html("But it only becomes profit when the outside world pays for what the loop produces.", "w hide", {7: "green", 8: "green"})}</div>
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s9-h", T.who - 0.2);
      inn({json.dumps([f"#s9-n{i}" for i in range(len(names))])}, T.who, 0.08);
      draw("#s9-ring", T.follow - 0.4, 1.0);
      for (let i = 0; i < 3; i++) {{
        const P = pathPacket("s9-p" + i, "#s9-ring", 34, 40); inn("#s9-p" + i, T.follow + i * 0.4);
        for (let t = T.follow + i * 0.4; t < T.e1 - 1.2; t += 2.6) P.to(t, 1, 2.4, "none").to(t + 2.45, 0, 0.01);
      }}
      draw("#s9-x1", T.three, 0.7); draw("#s9-x2", T.three + 0.3, 0.7); draw("#s9-x3", T.three + 0.6, 0.7);
      inn("#s9-o1", T.three + 0.4); inn("#s9-o2", T.three + 0.7); inn("#s9-o3", T.three + 1.0);
      // exit one
      inn(["#s9-h2", "#s9-src2"], T.e1 + 0.3, 0.1); inn("#s9-def", T.fcf);
      inn(["#s9-al", "#s9-av1"], T.alph); grow("#s9-ab1", {round(42.29 * 20)}, "#s9-av1").to(T.b42, {round(42.29 * 20)}, 0.8, "expo.out");
      inn("#s9-av2", T.b51); grow("#s9-ab2", {round(51.355 * 20)}, "#s9-av2").to(T.b51, {round(51.355 * 20)}, 0.9, "expo.out");
      inn(["#s9-fl", "#s9-f1"], T.neg91); inn("#s9-f2", T.meta); inn("#s9-f3", T.b424);
      rig("s9-sh").face(T.neg91, "shocked").face(T.b424, "sweating").sweat(T.b424, T.e2)
        .pose(T.b424, {{ aA: [130, 61], aB: [-130, -61] }}, 0.35);
      // exit two
      inn(["#s9-h3", "#s9-src3"], T.e2 + 0.3, 0.1); inn(".s9-bond", T.debt - 0.4, 0.04); inn("#s9-125", T.debt + 0.6);
      // exit three
      inn("#s9-h4", T.e3 + 0.3); draw("#s9-in", T.e3 + 0.8, 1.0); inn("#s9-onl", T.only);
      glow("#s9-loop", T.only, GREEN);
      {"".join(f'rig("s9-c{i}").face(T.e3 + 0.5, "confident").pose(T.e3 + 0.5 + {i * 0.12}, {{ aB: [-80, 0] }}, 0.4);' for i in range(5))}
      // the line
      say("#s9-l1 .w", T.say1); say("#s9-l2 .w", T.say2);
    """
    sc.sfx(T["three"], "pop"); sc.sfx(T["b42"], "click"); sc.sfx(T["b51"], "click2"); sc.sfx(T["neg91"], "thud")
    sc.sfx(T["b424"], "thud"); sc.sfx(T["debt"], "thud"); sc.sfx(T["only"], "pop")
    write(sc, world, js, [(T["e1"] - 0.4, 1), (T["e2"] - 0.4, 2), (T["e3"] - 0.4, 3), (T["circ"] - 0.9, 4)], 5)


# ====================================================================== 10 what to watch + close
def s10():
    sc = Scene(10); c = sc.c
    T = dict(watch=c("what to watch"), one=c("one"), two=c("two"), three=c("three"), check=c("check whether"),
             ifo=c("if outside revenue"), follow=c("follow the money"))
    T["say"] = c.words_of("Follow the money until it leaves the circle. That's who's paying.")
    T["next"] = round(c.last_end + 1.5, 3)
    nodes = [("Hyperscaler free cash flow", "recovering, or still negative?"),
             ("Nvidia’s top-3 customer share", "more buyers, or the same three?"),
             ("Backlog → revenue", "are the promises getting paid?")]
    nh = "".join(f'<div class="node hide" id="s10-n{i}" style="left:{200 + i * 520}px;top:330px;width:480px;height:110px">{a}</div>'
                 f'<div class="lbl hide" id="s10-m{i}" style="left:{200 + i * 520}px;top:460px;width:480px;text-align:center;white-space:normal">{b}</div>'
                 for i, (a, b) in enumerate(nodes))
    world = f"""
      {H("s10-h", 0, "What to watch in 2027")}
      {nh}
      <div class="lbl hide" id="s10-gl" style="left:200px;top:600px">outside revenue</div>
      <div class="lbl hide" id="s10-gr" style="left:1420px;top:600px">loop money</div>
      <div class="hide" id="s10-g" style="position:absolute;left:200px;top:650px;width:1520px;height:24px;border-radius:12px;background:linear-gradient(90deg,#4cc38a,#2a2b2e 50%,#e5484d)"></div>
      <div class="hide" id="s10-needle" style="position:absolute;left:952px;top:630px;width:16px;height:64px;border-radius:8px;background:#ece8df"></div>
      <div class="cap" id="s10-fin" style="left:200px;top:760px;width:1520px;font-size:72px;font-weight:900">{words_html("Follow the money until it leaves the circle. That's who's paying.", "w hide", {5: "green", 6: "green", 7: "green"})}</div>
      {fig("s10-host", 1650, 128, 0.5)}
      <div class="packet hide" id="s10-bill" style="font-size:36px">$1B</div>
      <div class="tag hide" id="s10-next" style="left:200px;top:960px;font-size:30px">Previously on Stack Economics: <b style="color:#ece8df">AI Agents Cost More Than They Save</b></div>
    """
    js = f"""
      const T = {json.dumps(T)};
      inn("#s10-h", T.watch);
      [T.one, T.two, T.three].forEach((t, i) => {{ inn(["#s10-n" + i, "#s10-m" + i], t); glow("#s10-n" + i, t + 0.1, GREEN); }});
      inn(["#s10-g", "#s10-needle", "#s10-gl", "#s10-gr"], T.ifo - 0.3, 0.05);
      const nd = document.getElementById("s10-needle");
      val(0, (v) => nd.style.transform = "translateX(" + v.toFixed(1) + "px)")
        .to(T.ifo, -180, 1.0, "sine.inOut").to(T.ifo + 1.0, 140, 1.2, "sine.inOut").to(T.ifo + 2.2, -60, 1.0, "sine.inOut");
      say("#s10-fin .w", T.say);
      const H = rig("s10-host");
      H.face(T.check, "confused").face(T.follow, "confident").pose(T.follow, {{ aB: [-100, -10] }}, 0.5);
      // the bill finally walks out of the frame
      const B = packet("s10-bill", (u) => [1770 + u * 520, 200 - Math.sin(u * Math.PI) * 60], 90, 56);
      inn("#s10-bill", T.follow + 0.5); B.to(T.follow + 0.6, 1, 2.6, "power1.in");
      inn("#s10-next", T.next);
    """
    for k in ("one", "two", "three"):
        sc.sfx(T[k], "click")
    sc.sfx(T["follow"] + 0.6, "whoosh2")
    cam = []
    write(sc, world, js, [], 1)


def main():
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9, s10):
        f()
    copy_sfx(HERE)
    audio = (f'      <audio id="vo" class="clip" src="assets/vo.wav" data-start="0" data-track-index="3" data-volume="1"></audio>\n'
             + sfx_tags(SFX_EVENTS))
    hosts = [(f"s{n}", starts[n - 1], round(ends[n - 1] - starts[n - 1], 3)) for n in range(1, 11)]
    open(os.path.join(HERE, "index.html"), "w").write(root_doc(total, hosts, audio))
    print(f"10 scenes, {total}s ({total / 60:.2f} min), {len(SFX_EVENTS)} SFX")


if __name__ == "__main__":
    main()
