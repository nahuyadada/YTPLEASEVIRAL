#!/usr/bin/env python3
"""Native vertical Short (1080x1920, 30 fps, < 58 s) cut from Video #2 "The AI Money Loop".

python build_short.py  ->  short1-money-loop/ HyperFrames project (index.html, compositions/s1.html,
assets/vo.wav, assets/music.wav, assets/sfx/)

Audio is sliced from the episode's existing Daniel voiceover (no new Cartesia calls): the Beat 1
question as a cold-open hook, then Beat 1's Nvidia -> OpenAI loop and Beat 2's capex bars, with the
pauses between sentences tightened. Safe zones (Shorts UI): key text stays out of the top 15 %
(y < 288), the right 15 % (x > 918) and the bottom 20 % (y > 1536).
"""
import array, json, os, re, shutil, subprocess, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EP, "..", "..", "tools", "hf"))
sys.path.insert(0, os.path.join(EP, "..", "02-agents-cost"))
from v2 import V2_CSS, V2_JS, DOC_CSS, DOC_JS, PARALLAX, GRAIN_SVG, sfx_tags, copy_sfx, flow_svg, badge  # noqa: E402
from stickman import stickman_svg, STICKMAN_CSS, RIG_JS, TIE                                           # noqa: E402
from build_lib import norm                                                                             # noqa: E402

W, H = 1080, 1920
OUT = os.path.join(HERE, "short1-money-loop")
VO = json.load(open(os.path.join(EP, "assets/vo_words.json")))
LEAD, TAIL, HOLD = 0.06, 0.10, 2.3
GRN, RED, INK = "#4cc38a", "#e5484d", "#ece8df"

# (beat, sentence index) kept, in play order: hook first, then the story
KEEP = [(1, 9), (1, 0), (1, 2), (1, 3), (1, 4), (1, 5),
        (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 11), (2, 12)]


def sentences(beat):
    ws = [w for w in VO["words"] if w["beat"] == beat]
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if w["word"].rstrip("\"”’'").endswith((".", "?", "!")):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def build_audio():
    segs, words, t = [], [], 0.0
    for k, (b, i) in enumerate(KEEP):
        s = sentences(b)[i]
        a = s[0]["start"] - (0.0 if k == 0 else LEAD)
        e = s[-1]["end"] + TAIL + (0.18 if k == 0 else 0.0)   # a breath after the hook question
        if k == 0:
            a = s[0]["start"] - 0.02
        for w in s:
            words.append({"word": w["word"], "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3), "seg": k})
        segs.append((a, e)); t += e - a
    with wave.open(os.path.join(EP, "assets/vo.wav")) as r:
        sr, ch, sw = r.getframerate(), r.getnchannels(), r.getsampwidth()
        data = r.readframes(r.getnframes())
    fb = ch * sw
    out = bytearray()
    for a, e in segs:
        arr = array.array("h", data[int(a * sr) * fb:int(e * sr) * fb])
        n = min(len(arr) // 2, int(0.010 * sr))          # 10 ms fades at every splice (no clicks)
        for q in range(n):
            arr[q] = int(arr[q] * q / n); arr[-1 - q] = int(arr[-1 - q] * q / n)
        out += arr.tobytes()
    out += bytes(int(HOLD * sr) * fb)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    with wave.open(os.path.join(OUT, "assets/vo.wav"), "wb") as w_:
        w_.setnchannels(ch); w_.setsampwidth(sw); w_.setframerate(sr); w_.writeframes(bytes(out))
    return words, round(t, 3), round(t + HOLD, 3)


# ------------------------------------------------------------------ captions
NUM = [("twenty twentyfive", "2025", None), ("twenty twentysix", "2026", None),
       ("one hundred billion dollars", "$100B", GRN), ("seventyseven billion dollars", "$77B", None),
       ("fiftyone billion", "$51B", None), ("thirtynine billion", "$39B", None), ("thirtyfive billion", "$35B", None),
       ("two hundred and three billion dollars", "$203B", RED), ("two point two billion dollars", "$2.2B", RED)]
RED_WORDS = {"every", "single", "day"}


def tokens(words):
    """Spoken words -> caption tokens; number phrases collapse to figures ("$203B")."""
    toks, i = [], 0
    while i < len(words):
        hit = None
        for phrase, fig, col in NUM:
            q = phrase.split()
            if [norm(w["word"]) for w in words[i:i + len(q)]] == q:
                hit = (q, fig, col); break
        if hit:
            q, fig, col = hit
            last = words[i + len(q) - 1]["word"]
            punct = re.sub(r"^.*?([.,?!]*)$", r"\1", last)
            toks.append({"t": fig + punct, "start": words[i]["start"], "end": words[i + len(q) - 1]["end"],
                         "col": col, "seg": words[i]["seg"]})
            i += len(q)
        else:
            w = words[i]
            col = RED if norm(w["word"]) in RED_WORDS and w["seg"] == 12 else None
            toks.append({"t": w["word"], "start": w["start"], "end": w["end"], "col": col, "seg": w["seg"]}); i += 1
    return toks


def chunks(toks):
    out, cur = [], []
    for k in toks:
        if cur and (len(cur) >= 4 or k["seg"] != cur[-1]["seg"]):
            out.append(cur); cur = []
        cur.append(k)
        if k["t"].endswith((".", "?", "!", ",")) and len(cur) >= 2:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def cue(words, phrase, n=1):
    q = [norm(p) for p in phrase.split()]
    toks = [norm(w["word"]) for w in words]
    hits = [i for i in range(len(toks)) if toks[i:i + len(q)] == q]
    return words[hits[n - 1]]["start"]


# ------------------------------------------------------------------ the page
CSS = V2_CSS + DOC_CSS + STICKMAN_CSS + f"""
.grid {{ width: 3000px; height: 6000px; }}
.cam {{ width: 1080px; height: 3840px; }}
.title {{ position: absolute; font-size: 88px; font-weight: 900; letter-spacing: -0.03em; line-height: 1; white-space: nowrap; }}
.caps {{ position: absolute; left: 120px; top: 1070px; width: 768px; text-align: center; z-index: 6; }}
.cc {{ position: absolute; left: 0; top: 0; width: 768px; font-size: 66px; font-weight: 900; line-height: 1.08;
       letter-spacing: -0.01em; text-transform: uppercase; color: #fff; -webkit-text-stroke: 10px #111214; paint-order: stroke fill; }}
.cc .w {{ margin: 0 8px; }}
.endc {{ position: absolute; inset: 0; z-index: 8; background: rgba(17,18,20,0.93); }}
.chip {{ position: absolute; padding: 10px 22px; border-radius: 30px; border: 3px solid #3a3b3f; background: #1a1b1e;
        font-size: 32px; font-weight: 800; white-space: nowrap; }}
"""


def page(words, speech_end, total):
    c = lambda p, n=1: round(cue(words, p, n), 3)
    T = dict(ann=c("nvidia announced"), hb=c("one hundred billion"), prog=c("progressively"), what=c("deployed on what"),
             nvs=c("nvidia systems"), gives=c("so nvidia gives"), build=c("build data centers"),
             third=c("in the third quarter"), amz=c("amazon spent"), months=c("in three months"), alp=c("alphabet spent"),
             msft=c("microsoft"), meta=c("meta about"), add=c("add them up"), t203=c("two hundred and three"),
             dbl=c("more than double"), t22=c("two point two"), day=c("every single day"), goin=c("the money going in"),
             out=c("where does it come out"), end=round(speech_end, 3))
    T["pan"] = round(T["third"] - 0.5, 3)
    top = "M250 630 Q375 506 505 506 Q635 506 760 630"
    bot = "M760 900 Q635 1020 505 1020 Q375 1020 250 900"
    K = 540 / 80
    rows = [("amz", "Amazon", 77.259, TIE["amazon"]), ("alp", "Alphabet", 51.355, TIE["google"]),
            ("msft", "Microsoft", 39.367, TIE["microsoft"]), ("meta", "Meta", 34.91, TIE["meta"])]
    Y = 1920
    bars = ""
    for i, (k, n, v, col) in enumerate(rows):
        y = Y + 470 + i * 116
        bars += (badge(f"b{k}", 120, y, n, col) +
                 f'<div class="bar" id="r{k}" style="left:120px;top:{y + 68}px;width:{round(v * K)}px;height:44px;background:#ece8df"></div>'
                 f'<div class="val hide" id="v{k}" style="left:134px;top:{y + 68}px;font-size:40px">${v:.1f}B</div>')
    world = f"""
      <div id="stA">
      <div class="title" id="ttl" style="left:120px;top:332px">THE <span class="green">$100B</span> LOOP</div>
      <div class="tag" id="src1" style="left:120px;top:426px;font-size:28px">Source: NVIDIA Newsroom, Sept 22, 2025</div>
      {stickman_svg("nv", 130, 520, 0.8, "Nvidia", tie="nvidia")}
      {stickman_svg("oa", 690, 520, 0.8, "OpenAI", tie="openai")}
      {flow_svg("lp", [("lt", top, GRN, None), ("lb", bot, "#77777b", None)], w=1080, h=1920)}
      <div class="packet" id="bill" style="font-size:40px;padding:10px 18px">$100B</div>{"".join('<div class="trail bill-tr"></div>' for _ in range(4))}
      <div class="packet hide" id="gpu" style="background:#ece8df;box-shadow:none;font-size:28px">Nvidia chips</div>{"".join('<div class="trail gpu-tr" style="background:#ece8df"></div>' for _ in range(3))}
      {stickman_svg("host", 445, 600, 0.5)}
      <div class="chip hide" id="prog" style="left:270px;top:1000px;font-size:28px">paid as each gigawatt is deployed</div>
      </div>
      <div id="stB" class="hide">
      <div class="title" id="h2" style="left:120px;top:{Y + 332}px;font-size:72px">Q3 2026 capex</div>
      <div class="tag" style="left:120px;top:{Y + 424}px;font-size:28px;width:768px">Property &amp; equipment purchases · company filings</div>
      {bars}
      {stickman_svg("host2", 720, Y + 680, 0.55)}
      <div class="big red hide" id="tot" style="left:120px;top:{Y + 948}px;font-size:100px">$0B</div>
      <div class="cap hide" id="day" style="left:500px;top:{Y + 966}px;font-size:54px;font-weight:900"><span class="red">$2.2B</span> / DAY</div>
      <div class="tag hide" id="totl" style="left:500px;top:{Y + 1030}px;font-size:28px">4 companies · our calc.</div>
      </div>
    """
    # fixed layers (outside the camera): day stamp, captions, end card
    groups = chunks(tokens(words))
    caps = ""
    js_caps = []
    for gi, g in enumerate(groups):
        t_on = g[0]["start"]
        t_off = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else T["end"] + 0.05
        spans = "".join(f'<span class="w hide"{f" style=\"color:{k["col"]}\"" if k["col"] else ""}>{k["t"]}</span>' for k in g)
        caps += f'<div class="cc" id="cc{gi}">{spans}</div>'
        js_caps.append(f'say("#cc{gi} .w", {json.dumps([round(k["start"], 3) for k in g])}); '
                       f'tl.fromTo("#cc{gi}", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.05, immediateRender: false }}, {round(t_off - 0.02, 3)});')
    fixed = f"""
      <div class="caps" data-layout-allow-overlap>{caps}</div>
      <div class="endc hide" id="endc">
        <div class="title" style="left:120px;top:520px;font-size:92px;white-space:normal;width:768px;line-height:1.05">Where does it<br>come <span class="green">out?</span></div>
        <div class="cap" style="left:120px;top:780px;width:768px;font-size:52px;line-height:1.2">Full 9-min breakdown<br>linked below <span class="green">↓</span></div>
        <div class="tag" style="left:120px;top:960px;font-size:30px">Stack Economics · The AI Money Loop</div>
      </div>"""
    js = f"""
      const T = {json.dumps(T)};
      const cam = camera("s1", {{ x: 0, y: 0, s: 1.0 }});
      cam.to(0, {{ s: 1.035 }}, T.pan, "sine.inOut").to(T.pan, {{ y: 1920, s: 1 }}, 1.0, "power2.inOut")
         .to(T.pan + 1.0, {{ s: 1.035 }}, T.end - T.pan - 1.0, "sine.inOut");
      // hook: everything is on screen at frame 0, the bill is already moving
      const NV = rig("nv"), OA = rig("oa"), HO = rig("host");
      tl.fromTo("#lt", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 0, duration: 0.01 }}, 0);
      tl.fromTo("#lb", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: 0, duration: 0.01 }}, 0);
      const B = pathPacket("bill", "#lt", 170, 76), G = pathPacket("gpu", "#lb", 210, 56);
      B.to(0, 0.35, 0.01, "none");
      for (let t = 0; t < T.pan + 0.5; t += 2.4) B.to(t + 0.01, 1, 1.9, "power1.inOut").to(t + 2.0, 0, 0.01);
      NV.face(0, "confident").pose(0, {{ aB: [-80, 0] }}, 0.01);
      OA.face(0, "confident").pose(0, {{ aA: [80, 0] }}, 0.01);
      HO.face(0, "sweating").sweat(0, T.ann).pose(0, {{ aA: [130, 61], aB: [-130, -61] }}, 0.01);
      tl.fromTo("#ttl", {{ scale: 1.12 }}, {{ scale: 1, duration: 0.5, ease: "power3.out" }}, 0);
      // body: the loop explained
      glow("#bill", T.hb, GREEN);
      HO.face(T.ann, "confused").pose(T.ann, {{ aA: [20, -8], aB: [-20, 8] }}, 0.4);
      inn("#prog", T.prog); out("#prog", T.what);
      OA.face(T.what, "confused");
      inn("#gpu", T.nvs);
      for (let t = T.nvs; t < T.pan + 0.5; t += 2.4) G.to(t, 1, 1.9, "power1.inOut").to(t + 2.0, 0, 0.01);
      NV.face(T.gives, "confident").pose(T.gives, {{ aB: [-150, -30] }}, 0.4);
      OA.face(T.build, "confident").pose(T.build, {{ aA: [150, 30] }}, 0.4);
      HO.face(T.build, "shocked");
      // capex
      {"".join(f'inn(["#b{k}", "#v{k}"], T.{k} - 0.15); grow("#r{k}", {round(v * K)}, "#v{k}").to(T.{k}, {round(v * K)}, 0.7, "expo.out");' for k, _, v, _ in rows)}
      const H2 = rig("host2");
      H2.face(T.amz, "neutral").face(T.months, "confused");
      inn(["#tot", "#totl"], T.add);
      counter("#tot", (v) => "$" + Math.round(v) + "B").to(T.add, 203, Math.max(1.0, T.t203 - T.add + 0.6), "power2.out");
      H2.face(T.t203, "shocked").pose(T.t203, {{ aA: [140, -30], aB: [-140, 30] }}, 0.25, "back.out(2)")
        .face(T.t22, "sweating").sweat(T.t22, T.end).pose(T.t22 + 0.3, {{ aA: [130, 61], aB: [-130, -61] }}, 0.35);
      inn("#day", T.t22); tl.fromTo("#day", {{ scale: 1.25 }}, {{ scale: 1, duration: 0.4, ease: "back.out(2)", immediateRender: false }}, T.t22);
      glow("#tot", T.goin, GREEN);
      // captions
      {chr(10).join("      " + j for j in js_caps)}
      // end card: clean 2 s hold
      inn("#endc", T.end); out("#s1-cam", T.end + 0.15);
      inn("#stB", T.pan); out("#stA", T.pan + 1.0);
    """
    sfx = [(0.0, "thud"), (T["hb"], "pop"), (T["nvs"], "pop"), (T["pan"], "whoosh"), (T["amz"], "click"), (T["alp"], "click2"),
           (T["msft"], "click"), (T["meta"], "click2"), (T["t203"], "thud"), (T["t22"], "pop"), (T["end"], "whoosh2")]
    scene = f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="s1" data-width="{W}" data-height="{H}">
    <div class="grid" id="s1-grid" data-layout-ignore></div>
    <div class="cam" id="s1-cam" data-layout-allow-overflow>
{world}
    </div>
{fixed}
  </div>
  <script>
    (function () {{
      const SCREEN_W = {W}, SCREEN_H = {H};
      const PARALLAX = {PARALLAX};
{V2_JS}
{RIG_JS}
{DOC_JS}
{js}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["s1"] = tl;
    }})();
  </script>
</template>
"""
    steps = int(total * 15)
    root = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #111214; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: "Inter", sans-serif; color: #ece8df; }}
      #vignette {{ position: absolute; inset: 0; pointer-events: none; z-index: 9;
        background: radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 100%); }}
      #grain {{ position: absolute; left: -200px; top: -200px; width: {W + 400}px; height: {H + 400}px; opacity: 0.06;
        pointer-events: none; z-index: 10; background-image: url("{GRAIN_SVG}"); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
      <div id="s1" class="clip" data-composition-id="s1" data-composition-src="compositions/s1.html" data-start="0" data-duration="{total}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
      <div id="vignette" data-layout-ignore></div>
      <div id="grain" data-layout-ignore></div>
      <audio id="vo" class="clip" src="assets/vo.wav" data-start="0" data-duration="{total}" data-track-index="3" data-volume="1"></audio>
{sfx_tags(sfx)}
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
    os.makedirs(os.path.join(OUT, "compositions"), exist_ok=True)
    open(os.path.join(OUT, "compositions/s1.html"), "w").write(scene)
    open(os.path.join(OUT, "index.html"), "w").write(root)
    return T


def main():
    words, speech_end, total = build_audio()
    assert total < 59.0, total
    T = page(words, speech_end, total)
    copy_sfx(OUT)
    for f in ("hyperframes.json", "package.json", "CLAUDE.md", "AGENTS.md"):
        shutil.copy(os.path.join(EP, f), os.path.join(OUT, f))
    json.dump({"id": "short1-money-loop", "name": "short1-money-loop", "createdAt": "2026-12-03T00:00:00.000Z"},
              open(os.path.join(OUT, "meta.json"), "w"), indent=2)
    # music: the episode's own bed, sliced to the Short (mixed under the voice at the final mux)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(EP, "assets/music_bed.wav"), "-t", str(total),
                    os.path.join(OUT, "assets/music.wav")], check=True)
    print(f"speech {speech_end}s, total {total}s, pan at {T['pan']}s, end card at {T['end']}s")


if __name__ == "__main__":
    main()
