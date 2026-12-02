#!/usr/bin/env python3
"""Two native vertical Shorts (1080x1920, 30 fps, < 59 s) cut from Episode 2.

python build_shorts.py   ->  short1-blindness/ and short2-nuke/ HyperFrames projects
Audio: slices of the episode's existing voiceover (assets/vo.wav + vo_words.json, no new
Cartesia calls) and music bed; foley re-cued to the same words. Safe zones (YouTube Shorts UI):
nothing key in the top 15 % (288 px), the right 140 px, or the bottom 22 % (y > 1498).
"""
import json, math, os, shutil, subprocess, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EP, "..", "..", "tools", "hf"))
sys.path.insert(0, os.path.join(EP, "..", "02-agents-cost"))
sys.path.insert(0, EP)
from dualtheme import (hoodie_svg, leader, telemetry, dual_scene_doc, dual_root_doc, foley_tags, copy_foley,  # noqa
                       _foley, INK, TAN, SLATE, LINE, HOODIE, DANGER, SAFE, ENERGY, COOL, PAPER)
from build_lib import Cues, norm                                                                                  # noqa
from build import (EP_JS, CSS as EP_CSS, words, pill, wrist, CLOCK_JS, water, seabed, bubble_html, gills,      # noqa
                   bars, bars_js, depth_ruler, drift, host_y)

W, H = 1080, 1920
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 120, 888, 288, 1248   # clear on Shorts, Reels and TikTok
VO = json.load(open(os.path.join(EP, "assets/vo_words.json")))
FOLEY = _foley()
SR = 44100

CSS = EP_CSS + f"""
.scap {{ position: absolute; left: 120px; top: 1092px; width: 768px; text-align: center; font-size: 64px; font-weight: 900;
         line-height: 1.05; letter-spacing: -0.01em; color: #FFFFFF; -webkit-text-stroke: 12px {INK}; paint-order: stroke fill;
         text-transform: uppercase; z-index: 6; }}
.scap .cw {{ display: inline-block; margin: 0 8px; }}
.cta {{ position: absolute; z-index: 7; left: 194px; top: 1130px; width: 580px; height: 76px; border-radius: 40px; background: {INK};
        color: #FFFFFF; font-size: 36px; font-weight: 900; letter-spacing: 0.06em; display: flex; align-items: center; justify-content: center; }}
.shud {{ position: absolute; z-index: 5; font-weight: 800; white-space: nowrap; font-variant-numeric: tabular-nums; }}
"""


# ------------------------------------------------------------------ audio + words
def slice_words(segments):
    """segments: [(a, b)] global seconds kept, in order. Returns local word list + total length."""
    out, t = [], 0.0
    for a, b in segments:
        for w in VO["words"]:
            if w["start"] >= a - 1e-6 and w["end"] <= b + 1e-6:
                out.append({"beat": 1, "word": w["word"], "start": round(w["start"] - a + t, 3), "end": round(w["end"] - a + t, 3)})
        t += b - a
    return out, round(t, 3)


def cut_wav(src, segments, dst, pad=0.0):
    with wave.open(src) as r:
        sr, ch, sw = r.getframerate(), r.getnchannels(), r.getsampwidth()
        data = r.readframes(r.getnframes())
    fb = ch * sw
    out = bytearray()
    for a, b in segments:
        i, j = int(a * sr) * fb, int(b * sr) * fb
        seg = bytearray(data[i:j])
        n = min(len(seg) // fb, int(0.012 * sr))          # 12 ms fades at the splice points (no clicks)
        import array
        arr = array.array("h", seg)
        for k in range(n * ch):
            arr[k] = int(arr[k] * (k // ch) / n)
            arr[-1 - k] = int(arr[-1 - k] * (k // ch) / n)
        out += arr.tobytes()
    out += bytes(int(pad * sr) * fb)                   # silent tail (room for the end card)
    with wave.open(dst, "wb") as w_:
        w_.setnchannels(ch); w_.setsampwidth(sw); w_.setframerate(sr); w_.writeframes(bytes(out))


def find(phrase, beat):
    ws = [w for w in VO["words"] if w["beat"] == beat]
    toks = [norm(w["word"]) for w in ws]
    q = [norm(p) for p in phrase.split()]
    i = next(k for k in range(len(toks)) if toks[k:k + len(q)] == q)
    return ws[i], ws[i + len(q) - 1], (ws[i + len(q)] if i + len(q) < len(ws) else None)


# ------------------------------------------------------------------ captions
def chunks(ws):
    """3-4 word caption chunks, breaking after punctuation."""
    out, cur = [], []
    for w in ws:
        cur.append(w)
        end = w["word"].rstrip()[-1:] in ".,?!:;" or "—" in w["word"]
        if len(cur) >= 4 or (len(cur) >= 3 and end) or (end and w["word"].endswith((".", "?", "!"))):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def captions(ws, end_t):
    cs = chunks(ws)
    html, js = [], []
    for i, c in enumerate(cs):
        spans = "".join(f'<span class="cw" id="cw{i}_{k}">{w["word"].replace("—", " ").strip(",")}</span>' for k, w in enumerate(c))
        html.append(f'<div class="scap" id="cap{i}" style="opacity:0">{spans}</div>')
        t0 = c[0]["start"] - 0.05
        t1 = cs[i + 1][0]["start"] - 0.05 if i + 1 < len(cs) else end_t
        js.append(f'tl.fromTo("#cap{i}", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.12, ease: "power3.out" }}, {t0:.3f});')
        js.append(f'tl.fromTo("#cap{i}", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.05, immediateRender: false }}, {t1:.3f});')
        for k, w in enumerate(c):      # the spoken word lights up amber
            js.append(f'tl.fromTo("#cw{i}_{k}", {{ color: "#FFFFFF" }}, {{ color: "#F59E0B", duration: 0.06, immediateRender: false }}, {w["start"]:.3f});')
            js.append(f'tl.fromTo("#cw{i}_{k}", {{ color: "#F59E0B" }}, {{ color: "#FFFFFF", duration: 0.08, immediateRender: false }}, {w["end"]:.3f});')
    return "\n".join(html), "\n".join(js)


def hud(step, status, col, step_col=INK):
    fg = INK if col in (SAFE, ENERGY) else "#FFFFFF"
    return (f'<div class="shud hpill" id="hud-step" style="left:120px;top:304px;color:{step_col}">{step}</div>'
            f'<div class="shud" id="hud-watch" style="left:120px;top:370px;font-size:46px;font-weight:900;color:{step_col}"><span id="hud-time">00:00.00</span></div>'
            f'<div class="shud status" id="hud-status" style="right:196px;top:308px;background:{col};color:{fg}">{status}</div>')


def status(pid, text, col):
    fg = INK if col in (SAFE, ENERGY) else "#FFFFFF"
    return f'<div class="shud status hide" id="{pid}" style="right:196px;top:308px;background:{col};color:{fg}">{text}</div>'


def cta(t):
    return ('<div class="cta" id="cta" style="opacity:0">▶ FULL VIDEO BELOW <span id="cta-arr" style="display:inline-block;margin-left:12px">↓</span></div>',
            f'''tl.fromTo("#cta", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)" }}, {t:.3f});
      for (let k = 0; k < 6; k++) tl.fromTo("#cta-arr", {{ y: 0 }}, {{ y: 8, duration: 0.25, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }}, {t:.3f} + 0.4 + k * 0.5);''')


def room_v():
    """the bedroom, recomposed for vertical"""
    return f"""
      <div class="prop" style="left:40px;top:520px;width:1000px;height:760px;border-radius:300px;opacity:0.40"></div>
      <div class="prop" style="left:560px;top:560px;width:300px;height:260px;border-radius:8px"></div>
      {"".join(f'<div class="prop" style="left:{574 + ox}px;top:{574 + oy}px;width:129px;height:109px;background:#F5F0E6;border-radius:4px"></div>' for ox in (0, 143) for oy in (0, 123))}
      <svg style="position:absolute;left:600px;top:880px;width:180px;height:180px;overflow:visible" viewBox="0 0 220 220">
        <circle cx="110" cy="110" r="96" fill="#EDE6D8" stroke="{TAN}" stroke-width="14"/>
        <path d="M110 110 L110 62 M110 110 L146 110" stroke="{SLATE}" stroke-width="9" stroke-linecap="round"/>
        <path d="M110 122 L110 34" stroke="{DANGER}" stroke-width="4" stroke-linecap="round"/><circle cx="110" cy="110" r="8" fill="{SLATE}"/></svg>
      <div class="prop" style="left:560px;top:1120px;width:440px;height:26px;border-radius:6px;background:#D9CDB6"></div>
      <div class="prop" style="left:590px;top:1146px;width:26px;height:110px;background:#D9CDB6"></div>
      <div class="prop" style="left:940px;top:1146px;width:26px;height:110px;background:#D9CDB6"></div>
"""


def project(name, total, comp_html, audio_events, vo_src, music_src, music_at):
    d = os.path.join(HERE, name)
    os.makedirs(os.path.join(d, "compositions"), exist_ok=True)
    os.makedirs(os.path.join(d, "assets"), exist_ok=True)
    for f in ("hyperframes.json", "CLAUDE.md", "AGENTS.md"):
        shutil.copy(os.path.join(EP, f), os.path.join(d, f))
    json.dump({"name": f"07-{name}", "private": True, "type": "module", "scripts": json.load(open(os.path.join(EP, "package.json")))["scripts"]},
              open(os.path.join(d, "package.json"), "w"), indent=2)
    json.dump({"id": f"07-{name}", "name": f"07-{name}"}, open(os.path.join(d, "meta.json"), "w"), indent=2)
    open(os.path.join(d, "compositions/main.html"), "w").write(comp_html)
    copy_foley(d)
    audio = (f'      <audio id="vo" class="clip" src="assets/vo.wav" data-start="0" data-duration="{total}" data-track-index="3" data-volume="1"></audio>\n'
             + foley_tags(audio_events))
    open(os.path.join(d, "index.html"), "w").write(dual_root_doc(total, [("main", 0, total)], audio, w=W, h=H))
    # music slice for the final mux (same time range of the episode's bed)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(music_at), "-t", str(total), "-i", music_src,
                    os.path.join(d, "assets/music.wav")], check=True)
    print(f"{name}: {total}s, {len(audio_events)} foley cues")


import re


def sentences(beat):
    ws = [w for w in VO["words"] if w["beat"] == beat]
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if re.search(r"[.?!]$", w["word"]):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def keep_segments(beat, keep, tail=1.2):
    """audio segments covering the kept sentence indices (consecutive ones merged), clean pauses at the cuts"""
    S = sentences(beat)
    runs, cur = [], [keep[0]]
    for k in keep[1:]:
        if k == cur[-1] + 1:
            cur.append(k)
        else:
            runs.append(cur); cur = [k]
    runs.append(cur)
    segs = []
    for i, r in enumerate(runs):
        a = S[r[0]][0]["start"] - (0.35 if i == 0 else 0.12)
        last = S[r[-1]][-1]["end"]
        nxt = S[r[-1] + 1][0]["start"] if r[-1] + 1 < len(S) else None
        b = last + tail if i == len(runs) - 1 else min(last + 0.3, (nxt or last + 1) - 0.05)
        segs.append((round(a, 3), round(b, 3)))
    return segs


VJS = CLOCK_JS + r"""
function vclock(v) { const e = document.getElementById("hud-time"); const s = Math.round(v);
  e.textContent = Math.floor(s / 3600) + ":" + String(Math.floor((s % 3600) / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); }
"""


def finish(name, segs, comp_fn):
    ws, total = slice_words(segs)
    total = round(total + 1.8, 3)
    d = os.path.join(HERE, name)
    os.makedirs(os.path.join(d, "assets"), exist_ok=True)
    cut_wav(os.path.join(EP, "assets/vo.wav"), segs, os.path.join(d, "assets/vo.wav"), pad=1.8)
    c = Cues(ws, 1, 0.0)
    comp, fx_events = comp_fn(c, ws)
    project(name, total, comp, fx_events, None, os.path.join(EP, "assets/music_bed.wav"), segs[0][0])


# ================================================================== Short 1 · 30x less oxygen
def short1():
    segs = keep_segments(2, [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 15])

    def comp(c, ws):
        T = dict(breath=c("you are breathing"), why=c("heres why"), packed=c("packed with oxygen"), liter=c("every liter"),
                 sea=c("seawater"), thirty=c("thirty times less"), denser=c("eight hundred times"), syrup=c("syrupy water"),
                 gallons=c("fifty gallons"), bathtub=c("whole bathtub"), marathon=c("running a marathon"), end=round(ws[-1]["end"], 3))
        FX = []
        fx = lambda t, n, v=None: FX.append((round(t, 3), n) + ((v,) if v else ()))
        hs = 1.3
        hx, hy = round(540 - 120 * hs), host_y(1060, hs)
        paper = seabed("sb", 1120, x0=-200, x1=1300) + water(top=-400, h=2600) + f"""
      {hoodie_svg("you", hx, hy, hs)}
      {gills("gil", hx, hy, hs, hide=False)}
      {bubble_html("bb", 6, hx + 150 * hs, hy + 40 * hs)}
      {pill("p-sprint", 114, 448, "BREATHING LIKE A SPRINT", DANGER, size=44)}
"""
        import random
        rnd = random.Random(5)
        air = [(rnd.uniform(160, 480), rnd.uniform(640, 960)) for _ in range(54)]
        sea = [(rnd.uniform(540, 860), rnd.uniform(640, 960)) for _ in range(54)]
        bp = drift("dp", n=14, area=(140, 420, 880, 1080)) + f"""
      <div class="hd hide" id="bh" style="left:120px;top:440px;font-size:64px;color:{LINE}">1 LITRE OF…</div>
      <div class="card" id="boxA" style="left:140px;top:620px;width:360px;height:360px;background:rgba(15,23,42,0.6);border:3px solid {LINE};opacity:0"></div>
      <div class="card" id="boxW" style="left:520px;top:620px;width:360px;height:360px;background:rgba(56,189,248,0.10);border:3px solid {COOL};opacity:0"></div>
      <div class="lab hide" id="labA" style="left:140px;top:572px;color:{ENERGY};font-size:30px">AIR · 210 mL O₂</div>
      <div class="lab hide" id="labW" style="left:520px;top:572px;color:{COOL};font-size:30px">SEA · ~6 mL O₂</div>
      {"".join(f'<div class="dot amber hide" id="oa{i}" style="left:{x - 7:.0f}px;top:{y - 7:.0f}px"></div>' for i, (x, y) in enumerate(air))}
      {"".join(f'<div class="dot hide" id="ow{i}" style="background:{COOL};left:{x - 7:.0f}px;top:{y - 7:.0f}px"></div>' for i, (x, y) in enumerate(sea))}
      {"".join(f'<div class="dot amber hide" id="os{i}" style="left:{x - 7}px;top:{y - 7}px"></div>' for i, (x, y) in enumerate([(600, 700), (800, 900)]))}
      {pill("p30", 140, 1000, "30× LESS O₂", DANGER, size=44)}
      {pill("p800", 520, 1000, "800× DENSER", SLATE, size=44)}
      <svg id="tub" class="hide" viewBox="0 0 300 160" style="position:absolute;left:330px;top:640px;width:420px;height:224px;overflow:visible">
        <path d="M10 40 H290 Q286 140 220 146 H80 Q14 140 10 40 Z" fill="none" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>
        <clipPath id="tubc"><path d="M10 40 H290 Q286 140 220 146 H80 Q14 140 10 40 Z"/></clipPath>
        <rect id="tubw" x="0" y="40" width="300" height="120" fill="{COOL}" opacity="0.55" clip-path="url(#tubc)" style="transform-origin:150px 146px"/></svg>
      <div class="lab hide" id="labTub" style="left:180px;top:900px;width:720px;text-align:center;color:{LINE};font-size:44px">~50 GAL EVERY MINUTE</div>
      <div class="lab hide" id="labTub2" style="left:180px;top:960px;width:720px;text-align:center;color:#94A3B8;font-size:28px">Our estimate · depends on gill efficiency</div>
"""
        cap_html, cap_js = captions(ws, T["end"] + 0.4)
        cta_html, cta_js = cta(T["end"] + 0.5)
        hud_ = hud("TRAP 1 / 4", "OXYGEN: 3%", DANGER) + cap_html + cta_html
        js = """
      startMode("#" + SID + "-b", false); vclock(300);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.05 }); A.to(0, { s: 1.0 }, 1.0, "power2.out").to(1.0, { s: 1.03 }, T.why, "sine.inOut");
      seaLife("sb", 0, T.why + 1);
      const Y = rig("you"); Y.face(0, "sweating").sweat(0.3, T.why);
      for (let t = 0.2; t < T.why + 0.5; t += 0.9) Y.pose(t, { lean: 3, aA: [50, -40], aB: [-50, 40] }, 0.45, "sine.inOut").pose(t + 0.45, { lean: -2, aA: [30, -20], aB: [-30, 20] }, 0.45, "sine.inOut");
      bubbles("bb", 6, 0.1, T.why + 0.5, 240); pop("#p-sprint", T.breath + 1.0);
      iris("#" + SID + "-b", T.why, 0.6, 540, 960); hudTo(T.why + 0.4, "#F1F5F9");
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.08 }); B.to(T.why, { s: 1.0 }, 1.2, "power3.out").to(T.why + 1.2, { s: 1.02 }, T.end - T.why, "sine.inOut");
      driftAnim("dp", 14, T.why, T.end + 2);
      inn("#bh", T.packed - 0.4);
      tl.fromTo("#boxA", { opacity: 0 }, { opacity: 1, duration: 0.4 }, T.packed); inn("#labA", T.liter);
      tl.fromTo("[id^=oa]", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.25, stagger: 0.01, immediateRender: false }, T.liter + 0.2);
      tl.fromTo("#boxW", { opacity: 0 }, { opacity: 1, duration: 0.4 }, T.sea); inn("#labW", T.sea + 0.3);
      tl.fromTo("[id^=ow]", { opacity: 0 }, { opacity: 0.5, duration: 0.25, stagger: 0.008, immediateRender: false }, T.sea + 0.3);
      tl.fromTo("[id^=os]", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1.3, duration: 0.3, immediateRender: false }, T.sea + 1.0);
      for (let i = 0; i < 54; i += 3) for (let t = T.liter + 0.6; t < T.gallons; t += 0.5) tl.fromTo("#oa" + i, { x: 0 }, { x: 6, duration: 0.25, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
      pop("#p30", T.thirty); pop("#p800", T.denser);
      hide("#bh, #boxA, #boxW, #labA, #labW, [id^=oa], [id^=ow], [id^=os], #p30, #p800", T.gallons - 0.4, 0.3);
      show("#tub", T.gallons - 0.1, 0.3); inn("#labTub", T.gallons + 0.3); inn("#labTub2", T.gallons + 0.8);
      for (let t = T.gallons; t < T.end + 2.5; t += 2.0) tl.fromTo("#tubw", { scaleY: 0 }, { scaleY: 1, duration: 1.8, ease: "power1.in", immediateRender: false }, t);
      __CAP__
      __CTA__
    """.replace("__CAP__", cap_js).replace("__CTA__", cta_js)
        fx(T["breath"], "heart_fast", 0.6); fx(T["why"] + 0.5, "zoom"); fx(T["liter"] + 0.2, "click"); fx(T["sea"] + 0.3, "click")
        fx(T["thirty"], "pill"); fx(T["denser"], "pill"); fx(T["syrup"], "bubbles", 0.6); fx(T["gallons"], "water_rush", 0.7)
        fx(T["bathtub"], "splash", 0.6)
        for k in range(5):
            fx(T["marathon"] + k * 0.45, "heartbeat", 0.45)
        fx(T["end"] + 0.5, "pill")
        return dual_scene_doc("main", CSS, paper, bp, hud_, EP_JS + VJS + js, cues=T, w=W, h=H), FX
    finish("short1-oxygen", segs, comp)


# ================================================================== Short 2 · broken ears
def short2():
    segs = keep_segments(7, [0, 3, 4, 5, 6, 7, 8, 9, 10, 11])

    def comp(c, ws):
        T = dict(swim=c("swim past"), ears=c("rely on your ears"), broken=c("completely broken"), air=c("in air sound"),
                 left=c("from your left"), delay=c("tiny delay"), faster=c("more than four times"), both=c("both of your ears"),
                 skull=c("skull bones"), center=c("center of your head"), predator=c("giant predator"), end=round(ws[-1]["end"], 3))
        FX = []
        fx = lambda t, n, v=None: FX.append((round(t, 3), n) + ((v,) if v else ()))
        hcx, hcy = 620, 800
        bp = drift("dp", n=18, area=(140, 420, 880, 1200)) + f"""
      <div id="dark7" style="position:absolute;left:-200px;top:-200px;width:1500px;height:2400px;background:#020617;opacity:0"></div>
      <div id="band" style="position:absolute;left:130px;top:460px;width:34px;height:560px;border-radius:17px;background:linear-gradient(180deg,#38BDF8 0%,#1E3A8A 30%,#0B1430 60%,#000 100%)"></div>
      {depth_ruler("dr", 160, 460, 1020, [(0.05, "30 FT · NO RED"), (0.45, "650 FT · TWILIGHT"), (1.0, "3,300 FT · BLACK")])}
      {pill("pdark", 400, 640, "EVERY COLOUR GONE", SLATE, size=40)}
      <svg id="headtop" style="position:absolute;left:{hcx - 150}px;top:{hcy - 150}px;width:300px;height:300px;overflow:visible;opacity:0" viewBox="0 0 320 320">
        <circle cx="160" cy="160" r="120" fill="rgba(241,245,249,0.05)" stroke="{LINE}" stroke-width="4"/>
        <ellipse cx="36" cy="160" rx="16" ry="34" fill="none" stroke="{ENERGY}" stroke-width="4"/>
        <ellipse cx="284" cy="160" rx="16" ry="34" fill="none" stroke="{ENERGY}" stroke-width="4"/>
        <path d="M140 46 L160 20 L180 46" fill="none" stroke="{LINE}" stroke-width="4" stroke-linejoin="round"/>
        <circle id="skullv" cx="160" cy="160" r="60" fill="none" stroke="{DANGER}" stroke-width="3" opacity="0"/></svg>
      {"".join(f'<div id="rg{i}" style="position:absolute;left:{200 - 50}px;top:{hcy - 50}px;width:100px;height:100px;border-radius:50%;border:4px solid {COOL};opacity:0"></div>' for i in range(4))}
      <div id="src7" style="position:absolute;left:182px;top:{hcy - 18}px;width:36px;height:36px;border-radius:50%;background:{COOL};opacity:0"></div>
      {pill("pdt", 160, 1000, "Δt → BRAIN FINDS THE SOURCE", SAFE, INK, size=32)}
      {pill("pzero", 160, 1000, "Δt ≈ 0 → DIRECTION LOST", DANGER, size=32)}
      {"".join(f'<div class="hide qm" id="qm{i}" style="position:absolute;left:{hcx + 190 * math.cos(a_) - 18:.0f}px;top:{hcy + 190 * math.sin(a_) - 36:.0f}px;font-size:64px;font-weight:900;color:{DANGER}">?</div>' for i, a_ in enumerate([k * math.pi / 3 + 0.4 for k in range(6)]))}
      {bars("cb", 120, 436, [("AIR", "760 MPH", 90, SLATE), ("WATER", "3,300 MPH · 4.3×", 300, COOL)], "SPEED OF SOUND", label_w=140, font=28, h=44, gap=62)}
"""
        cap_html, cap_js = captions(ws, T["end"] + 0.4)
        cta_html, cta_js = cta(T["end"] + 0.5)
        hud_ = hud("DEEP OCEAN", "SKIN: FAILING", DANGER, LINE) + status("st-dir", "DIRECTION: LOST", DANGER) + cap_html + cta_html
        js = """
      startMode("#" + SID + "-b", true); vclock(10800);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.04 }); B.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.02 }, T.end + 2, "sine.inOut");
      driftAnim("dp", 18, 0, T.end + 2.5);
      const mk = val(0, (v) => document.getElementById("drm").style.transform = "translateY(" + (v * 560).toFixed(1) + "px)");
      [0, 1, 2].forEach((i) => inn("#dr" + i, T.swim + 0.4 + i * 1.2)); mk.to(T.swim, 1.0, T.ears - T.swim - 0.5);
      tl.fromTo("#dark7", { opacity: 0 }, { opacity: 0.55, duration: T.ears - T.swim, ease: "power1.in", immediateRender: false }, T.swim);
      pop("#pdark", T.swim + 3.0);
      hide("#band, #drsvg, #dr0, #dr1, #dr2, #drm, #pdark", T.broken - 0.3, 0.3);
      tl.fromTo("#headtop", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)", immediateRender: false }, T.broken);
      show("#src7", T.left, 0.2);
      [0, 1, 2, 3].forEach((i) => { for (let t = T.left + i * 0.3; t < T.faster - 0.4; t += 1.6)
        tl.fromTo("#rg" + i, { opacity: 0.9, scale: 0.3 }, { opacity: 0, scale: 7, duration: 1.5, ease: "none", immediateRender: false }, t); });
      pop("#pdt", T.delay);
      [0, 1, 2, 3].forEach((i) => { for (let t = T.faster + i * 0.12; t < T.end + 2.5; t += 0.5)
        tl.fromTo("#rg" + i, { opacity: 0.9, scale: 0.3 }, { opacity: 0, scale: 9, duration: 0.45, ease: "none", immediateRender: false }, t); });
      swap("#pdt", "#pzero", T.both);
      for (let t = T.skull; t < T.end + 2.5; t += 0.5) tl.fromTo("#skullv", { opacity: 0.9, attr: { r: 20 } }, { opacity: 0, attr: { r: 110 }, duration: 0.45, ease: "none", immediateRender: false }, t);
      swap("#hud-status", "#st-dir", T.center);
      tl.fromTo(".qm", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, stagger: 0.12, ease: "back.out(2.5)", immediateRender: false }, T.center + 0.3);
      for (let t = T.center + 1.4; t < T.end + 2.5; t += 1.2) tl.fromTo(".qm", { y: 0 }, { y: -10, duration: 0.6, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
      __BARS__
      __CAP__
      __CTA__
    """
        rows = [("AIR", "760 MPH", 90, SLATE), ("WATER", "3,300 MPH · 4.3×", 300, COOL)]
        js = js.replace("__BARS__", bars_js("cb", rows, [T["air"], T["faster"]])).replace("__CAP__", cap_js).replace("__CTA__", cta_js)
        fx(T["swim"] + 0.3, "deep_hum", 0.6); fx(T["ears"], "pill"); fx(T["broken"], "thud", 0.5); fx(T["left"], "click")
        fx(T["delay"], "pill"); fx(T["faster"], "whoosh", 0.6); fx(T["both"], "alarm", 0.5); fx(T["skull"], "rumble", 0.6)
        fx(T["center"], "thud", 0.5)
        for k in range(5):
            fx(T["predator"] + k * 0.5, "heartbeat", 0.5)
        fx(T["end"] + 0.5, "pill")
        return dual_scene_doc("main", CSS, "", bp, hud_, EP_JS + VJS + js, cues=T, w=W, h=H), FX
    finish("short2-ears", segs, comp)


if __name__ == "__main__":
    short1()
    short2()
