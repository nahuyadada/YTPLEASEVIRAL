#!/usr/bin/env python3
"""Two native vertical Shorts (1080x1920, 30 fps, < 59 s) cut from Episode 1.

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
from build import EP_JS, CSS as EP_CSS, words, pill, wrist                                                        # noqa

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


# ================================================================== Short 1 · Instant blindness
def short1():
    f, _, _ = find("Zero point zero one", 2)
    _, l, _ = find("all you see is black", 2)
    a, b = f["start"] - 0.35, l["end"] + 1.2
    ws, total = slice_words([(a, b)])
    total = round(total + 1.8, 3)
    d = os.path.join(HERE, "short1-blindness")
    os.makedirs(os.path.join(d, "assets"), exist_ok=True)
    cut_wav(os.path.join(EP, "assets/vo.wav"), [(a, b)], os.path.join(d, "assets/vo.wav"), pad=1.8)
    c = Cues(ws, 1, 0.0)
    T = dict(zero=c("zero point zero one"), black=c("pitch black"), blind=c("completely utterly blind"), why=c("heres why"),
             see=c("you see light"), photons=c("photons"), speed=c("three hundred thousand"), stop=c("just stop moving"),
             beam=c("every single beam"), data=c("zero visual data"), open_=c("your eyes are wide open"),
             allblack=c("all you see is black"), end=round(ws[-1]["end"], 3))
    FX = []
    fx = lambda t, n, v=None: FX.append((round(t, 3), n) + ((v,) if v else ()))
    LAMP, DESKP, EYE = (250, 690), (380, 960), (720, 820)
    hs = 1.35
    hx, hy = round(540 - 120 * hs), round(1070 - 362 * hs)
    paper = room_v() + f"""
      {hoodie_svg("you", hx, hy, hs)}
      <div class="black hide" id="dark"></div>
      <div class="hide" id="eyes" style="position:absolute;left:{hx + 104 * hs - 32}px;top:{hy + 57 * hs - 21}px;width:100px;height:42px">
        <div id="eyeL" style="position:absolute;left:0;top:0;width:28px;height:38px;border-radius:50%;background:#FFFFFF"></div>
        <div id="eyeR" style="position:absolute;left:58px;top:0;width:28px;height:38px;border-radius:50%;background:#FFFFFF"></div></div>
      <div class="big hide" id="t001" style="left:120px;top:440px;width:768px;text-align:center;font-size:120px;color:#FFFFFF">0.01 s</div>
"""
    beams = [("b1", f"M{LAMP[0]} {LAMP[1] + 40} L{DESKP[0]} {DESKP[1]}"), ("b2", f"M{DESKP[0]} {DESKP[1]} L{EYE[0] - 86} {EYE[1]}"),
             ("b3", f"M{LAMP[0] + 20} {LAMP[1] + 40} L{EYE[0] - 86} {EYE[1] - 20}")]
    dots = [(f"ph{i}", beams[i % 3][0], round((i * 0.137) % 1, 3)) for i in range(27)]
    bp = f"""
      <svg style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible" data-layout-allow-overflow>
        <path d="M{LAMP[0] - 64} {LAMP[1] + 40} L{LAMP[0] - 36} {LAMP[1] - 26} H{LAMP[0] + 36} L{LAMP[0] + 64} {LAMP[1] + 40} Z" fill="none" stroke="{LINE}" stroke-width="3"/>
        <path d="M{LAMP[0]} {LAMP[1] - 26} V610" stroke="{LINE}" stroke-width="3"/>
        <path d="M130 {DESKP[1] + 4} H600" stroke="{LINE}" stroke-width="3"/><path d="M150 {DESKP[1] + 4} V1080 M570 {DESKP[1] + 4} V1080" stroke="{LINE}" stroke-width="3" opacity="0.4"/>
        {"".join(f'<path id="{bb}" d="{dd}" fill="none" stroke="{ENERGY}" stroke-width="2" stroke-dasharray="6 10" opacity="0.35"/>' for bb, dd in beams)}
        <circle cx="{EYE[0]}" cy="{EYE[1]}" r="112" fill="rgba(241,245,249,0.04)" stroke="{LINE}" stroke-width="3"/>
        <path d="M{EYE[0] - 95} {EYE[1] - 60} Q{EYE[0] - 130} {EYE[1]} {EYE[0] - 95} {EYE[1] + 60}" fill="none" stroke="{LINE}" stroke-width="3"/>
        <ellipse cx="{EYE[0] - 82}" cy="{EYE[1]}" rx="14" ry="40" fill="none" stroke="{LINE}" stroke-width="3"/>
        <path id="retina" d="M{EYE[0] + 52} {EYE[1] - 90} Q{EYE[0] + 130} {EYE[1]} {EYE[0] + 52} {EYE[1] + 90}" fill="none" stroke="{ENERGY}" stroke-width="6" stroke-linecap="round"/>
      </svg>
      {"".join(f'<div class="dot amber" id="{dd}"></div>' for dd, _, _ in dots)}
      {leader("c1", [(LAMP[0] + 60, LAMP[1] + 10), (400, 650), (430, 650)], "1. LIGHT", 440, 626)}
      {leader("c2", [(EYE[0] + 110, EYE[1] + 40), (830, 950), (800, 950)], "2. RETINA", 620, 930)}
      <div class="hd hide" id="bh" style="left:120px;top:448px;font-size:64px;color:{LINE}">YOU SEE</div>
      {pill("bp", 114, 524, "LIGHT, NOT OBJECTS", ENERGY, INK, size=40)}
      <div class="lab hide" id="spd" style="left:236px;top:760px;color:{ENERGY};transform:rotate(66deg);transform-origin:0 0">300,000 KM/S</div>
      <div class="lab hide" id="frz" style="left:236px;top:760px;color:{DANGER};transform:rotate(66deg);transform-origin:0 0">FROZEN</div>
      {pill("p-data", 600, 372, "VISUAL DATA: 0", DANGER, size=30)}
      {telemetry("tele", 568, 980, 320, 96, "PHOTONS / SEC")}
      <svg id="flat" class="hide" style="position:absolute;left:570px;top:982px;width:316px;height:92px" viewBox="0 0 316 92"><path d="M0 60 H316" stroke="{DANGER}" stroke-width="3"/></svg>
      <div class="lab" style="left:120px;top:1040px;font-size:28px;color:#94A3B8;letter-spacing:0">Light ≈ 300,000 km/s (SI)</div>
"""
    cap_html, cap_js = captions(ws, T["end"] + 0.4)
    cta_html, cta_js = cta(T["end"] + 0.5)
    hud_html_ = (hud("TRAP 1 / 4", "TIME: FROZEN", SAFE) + status("st-blind", "STATUS: BLIND", DANGER) + cap_html + cta_html)
    js = """
      startMode("#" + SID + "-b", false);
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.08, w: 1080, h: 1920 });
      A.to(0, { s: 1.0 }, 1.0, "power2.out").to(1.0, { s: 1.04 }, T.why - 1.0, "sine.inOut");
      hudWatch([[0, 0]]);
      const Y = rig("you"); Y.face(0, "shocked").face(T.zero + 0.5, "curious");
      show("#dark", T.zero + 0.25, 0.15); show("#eyes", T.zero + 0.25, 0.15); hudTo(T.zero + 0.25, "#F1F5F9");
      for (let k = 0; k < 4; k++) tl.fromTo("#eyeL, #eyeR", { scaleY: 1 }, { scaleY: 0.1, duration: 0.09, yoyo: true, repeat: 1, ease: "power1.inOut", immediateRender: false }, T.zero + 1.2 + k * 1.3);
      tl.fromTo("#t001", { opacity: 0 }, { opacity: 1, duration: 0.15 }, T.zero + 0.3);
      swap("#hud-status", "#st-blind", T.blind);
      hide("#t001", T.why - 0.3);
      iris("#" + SID + "-b", T.why, 0.6, __EX__, __EY__);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.3, w: 1080, h: 1920 });
      B.to(T.why, { s: 1.0 }, 1.4, "power3.out").to(T.why + 1.4, { s: 1.02, y: -8 }, T.stop - T.why - 1.4, "sine.inOut")
       .to(T.beam, { x: 0, y: -10, s: 1.03 }, 2.0, "power2.inOut").to(T.data, { x: 0, y: -6, s: 1.02 }, 1.2, "power2.inOut");
      pop("#bh", T.see - 0.2, 0.9); pop("#bp", T.see + 0.5);
      __RIDES__
      inn("#tele", T.see); tl.fromTo("#tele-wave", { x: 0 }, { x: -1200, duration: T.stop - T.see, ease: "none" }, T.see);
      show("#flat", T.stop, 0.1); hide("#tele-wave", T.stop, 0.1);
      pop("#spd", T.speed); swap("#spd", "#frz", T.stop);
      const cal = (id, t) => { tl.fromTo("#" + id + "-dot", { opacity: 0 }, { opacity: 1, duration: 0.15 }, t);
        tl.fromTo("#" + id + "-ln", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t); inn("#" + id, t + 0.3); };
      cal("c1", T.photons); cal("c2", T.photons + 1.2);
      tl.fromTo("#retina", { stroke: "#F59E0B" }, { stroke: "#EF4444", duration: 0.3, immediateRender: false }, T.data);
      pop("#p-data", T.data);
      irisClose("#" + SID + "-b", T.open_, 0.7, __EX__, __EY__);
      __CAP__
      __CTA__
    """
    rides = "\n".join(f'inn("#{dd}", T.see - 0.2); rideLoop("{dd}", "#{bb}", T.see - 0.2, T.stop, 1.6, {ph});' for dd, bb, ph in dots)
    ex, ey = round(hx + 120 * hs), round(hy + 60 * hs)
    js = (js.replace("__RIDES__", rides).replace("__CAP__", cap_js).replace("__CTA__", cta_js)
            .replace("__EX__", str(ex)).replace("__EY__", str(ey)))
    fx(T["zero"] + 0.2, "powerdown"); fx(T["black"], "thud", 0.5); fx(T["blind"], "alarm", 0.5); fx(T["why"] + 0.55, "zoom")
    fx(T["see"] + 0.5, "pill"); fx(T["photons"], "click", 0.6); fx(T["photons"] + 1.2, "click", 0.6); fx(T["speed"], "click", 0.6)
    fx(T["stop"], "watch_click"); fx(T["data"], "thud", 0.45); fx(T["open_"] + 0.35, "whoosh", 0.5); fx(T["end"] + 0.5, "pill")
    comp = dual_scene_doc("main", CSS, paper, bp, hud_html_, EP_JS + js, cues=T, w=W, h=H)
    project("short1-blindness", total, comp, FX, None, os.path.join(EP, "assets/music_bed.wav"), a)


# ================================================================== Short 2 · The accidental nuke
def short2():
    f, _, _ = find("Now watch what happens", 7)
    cut_a, cut_b, after_cut = find("You walk around, feel like a genius, grab a snack from the kitchen, and smile.", 7)
    _, l, _ = find("pressing play", 7)
    segs = [(f["start"] - 0.35, cut_a["start"] - 0.12), (after_cut["start"] - 0.12, l["end"] + 1.2)]
    ws, total = slice_words(segs)
    total = round(total + 1.8, 3)
    d = os.path.join(HERE, "short2-nuke")
    os.makedirs(os.path.join(d, "assets"), exist_ok=True)
    cut_wav(os.path.join(EP, "assets/vo.wav"), segs, os.path.join(d, "assets/vo.wav"), pad=1.8)
    c = Cues(ws, 1, 0.0)
    T = dict(watch=c("now watch what"), brush=c("your hand brushes"), slam=c("gets slammed"), fuse=c("fuse together"),
             step=c("every step you take"), chain=c("chain of miniature"), nothing=c("nothing explodes"), press=c("then you press"),
             micro=c("the very first microsecond"), flash=c("a blinding flash"), vapor=c("vaporizing your house"),
             survived=c("you survived the"), play=c("pressing play"), end=round(ws[-1]["end"], 3))
    FX = []
    fx = lambda t, n, v=None: FX.append((round(t, 3), n) + ((v,) if v else ()))
    hs, hx = 1.15, 120
    hy = round(1070 - 362 * hs)
    mol = (450, round(hy + 130 * hs - 2))
    sparks = "".join(f'<path class="spk" d="M{mol[0]} {mol[1]} L{mol[0] + 210 * math.cos(a_):.0f} {mol[1] + 210 * math.sin(a_):.0f}" stroke="{ENERGY}" stroke-width="4" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1"/>'
                     for a_ in [k * math.pi / 6 for k in range(12)])
    bp = f"""
      {pill("p-inf", 114, 448, "YOUR HAND: ∞ SPEED", DANGER, size=46)}
      <div class="lab hide" id="ctx" style="left:122px;top:528px;color:{LINE};font-size:30px">time frozen · vs. every atom</div>
      {hoodie_svg("you7", hx, hy, hs, world="blueprint")}
      <svg style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible" data-layout-allow-overflow>
        <circle id="ring" cx="{mol[0]}" cy="{mol[1]}" r="230" fill="none" stroke="{DANGER}" stroke-width="3" stroke-dasharray="14 12" opacity="0"/>
        {sparks}
      </svg>
      <div id="crack" style="position:absolute;left:{mol[0] - 90}px;top:{mol[1] - 90}px;width:180px;height:180px;border-radius:50%;opacity:0;
           background:radial-gradient(circle, rgba(239,68,68,0.85) 0%, rgba(239,68,68,0.3) 45%, rgba(239,68,68,0) 70%)"></div>
      <div id="mol" style="position:absolute;left:{mol[0] - 44}px;top:{mol[1] - 24}px;width:88px;height:48px;opacity:0">
        <div style="position:absolute;left:0;top:0;width:48px;height:48px;border-radius:50%;border:4px solid {LINE};background:rgba(241,245,249,0.12)"></div>
        <div style="position:absolute;left:40px;top:0;width:48px;height:48px;border-radius:50%;border:4px solid {LINE};background:rgba(241,245,249,0.12)"></div></div>
      <div class="lab hide" id="n2" style="left:{mol[0] - 30}px;top:{mol[1] + 36}px;color:{LINE}">N₂</div>
      {leader("k1", [(mol[0] + 30, mol[1] - 20), (680, mol[1] - 190), (690, mol[1] - 190)], "1. IMPACT", 696, mol[1] - 214)}
      {leader("k2", [(mol[0] + 100, mol[1] + 20), (680, mol[1] + 50), (690, mol[1] + 50)], "2. FUSION", 696, mol[1] + 26)}
      {leader("k3", [(mol[0] + 170, mol[1] + 150), (600, mol[1] + 230), (610, mol[1] + 230)], "3. SHOCKWAVE", 560, mol[1] + 238)}
      <div class="lab" style="left:122px;top:574px;font-size:28px;color:#94A3B8;letter-spacing:0">Thought experiment · Illustrative</div>
"""
    px = round(540 - 120 * 1.35)
    hold = (-62, -58)
    swx, swy = wrist("B", *hold, px, round(1070 - 362 * 1.35), 1.35)
    from build import stopwatch_svg
    paper = room_v() + f"""
      {hoodie_svg("you", px, round(1070 - 362 * 1.35), 1.35)}
      {stopwatch_svg("sw", round(swx - 36), round(swy - 54), 72)}
      <div id="flash" style="position:absolute;inset:0;background:#FFFFFF;opacity:0"></div>
      {"".join(f'<div id="smk{i}" style="position:absolute;left:{px + 250 + i * 40}px;top:{round(1070 - 362 * 1.35) + 60}px;width:{64 + i * 12}px;height:{64 + i * 12}px;border-radius:50%;background:#94A3B8;opacity:0"></div>' for i in range(5))}
      {pill("p-unf", 114, 436, "UNFREEZE: 0.0001 s", DANGER, size=44)}
"""
    cap_html, cap_js = captions(ws, T["end"] + 0.4)
    cta_html, cta_js = cta(T["end"] + 0.5)
    hud_html_ = (hud("TRAP 4 / 4", "STATUS: CRITICAL", DANGER, LINE) + status("st-run", "TIME: RUNNING", DANGER) + cap_html + cta_html)
    js = """
      startMode("#" + SID + "-b", true);
      hudWatch([[0, 0], [T.press + 0.1, 0.0001, 0.05]]);
      const B = camera(SID + "-b", { x: 0, y: 0, s: 1.06, w: 1080, h: 1920 });
      B.to(0, { s: 1.0 }, 1.0, "power3.out").to(1.0, { s: 1.02, y: -10 }, T.brush - 1.0, "sine.inOut")
       .to(T.brush, { x: 10, y: -40, s: 1.06 }, 1.4, "power2.inOut")
       .to(T.fuse + 0.5, { x: 0, y: -20, s: 1.03 }, 1.6, "power2.inOut");
      pop("#p-inf", 0.2); inn("#ctx", 0.6);
      const Y = rig("you7"); Y.face(0, "curious");
      Y.pose(T.brush - 0.4, { aB: [-95, -5] }, 0.9, "power2.inOut");
      show("#mol", T.watch + 0.3, 0.3); inn("#n2", T.watch + 0.6);
      tl.fromTo("#crack", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1.2, duration: 0.3, ease: "power3.out", immediateRender: false }, T.slam);
      for (let t = T.slam + 0.5; t < T.press - 1; t += 0.8) tl.fromTo("#crack", { scale: 1.0 }, { scale: 1.25, duration: 0.4, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, t);
      tl.fromTo(".spk", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.6, ease: "power2.out", stagger: 0.04 }, T.fuse);
      tl.fromTo("#ring", { opacity: 0, attr: { r: 60 } }, { opacity: 1, attr: { r: 230 }, duration: 0.5, ease: "power3.out", immediateRender: false }, T.chain);
      const cal = (id, t) => { tl.fromTo("#" + id + "-dot", { opacity: 0 }, { opacity: 1, duration: 0.15 }, t);
        tl.fromTo("#" + id + "-ln", { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t); inn("#" + id, t + 0.3); };
      cal("k1", T.slam); cal("k2", T.fuse); cal("k3", T.nothing);
      Y.face(T.chain, "shocked");
      // back to the room: press play
      irisClose("#" + SID + "-b", T.press - 0.9, 0.7, 540, 900); hudTo(T.press - 0.6, "#181A1F");
      const A = camera(SID + "-a", { x: 0, y: 0, s: 1.0, w: 1080, h: 1920 }); A.to(T.press - 0.9, { s: 1.04 }, 0.9, "sine.inOut")
        .to(T.press, { s: 1.12 }, 0.3, "power3.out").to(T.flash + 0.6, { s: 1.0 }, 1.0, "power2.out");
      const P = rig("you"); P.face(0, "confident").pose(0, { aB: [-62, -58], cross: true }, 0.001, "none");
      P.pose(T.press - 0.15, { aA: [40, -70], cross: true }, 0.15, "power2.in").pose(T.press + 0.1, { aA: [18, -8] }, 0.3);
      tl.fromTo("#sw", { scale: 1 }, { scale: 0.9, duration: 0.08, yoyo: true, repeat: 1, transformOrigin: "50% 50%" }, T.press);
      swap("#hud-status", "#st-run", T.press + 0.1);
      tl.fromTo("#flash", { opacity: 0, backgroundColor: "#FFFFFF" }, { opacity: 1, duration: 0.08, immediateRender: false }, T.micro);
      tl.fromTo("#flash", { backgroundColor: "#FFFFFF" }, { backgroundColor: "#EF4444", duration: 0.5, immediateRender: false }, T.micro + 0.15);
      tl.fromTo("#flash", { opacity: 1 }, { opacity: 0, duration: 0.9, ease: "power2.in", immediateRender: false }, T.vapor + 0.4);
      hide("#sw", T.micro, 0.05);
      P.face(T.vapor + 0.4, "dizzy").pose(T.vapor + 0.4, { aA: [40, -20], aB: [-40, 20], lean: -6 }, 0.3);
      for (let t = T.vapor + 1.4; t < T.end + 2.5; t += 0.7) P.pose(t, { lean: (Math.round((t - T.vapor) / 0.7) % 2) ? 5 : -5 }, 0.7, "sine.inOut");
      [0, 1, 2, 3, 4].forEach((i) => tl.fromTo("#smk" + i, { opacity: 0, y: 0, scale: 0.6 }, { opacity: 0.5, y: -80 - i * 20, scale: 1.3, duration: 3.0, ease: "power1.out", immediateRender: false }, T.vapor + 0.6 + i * 0.25));
      pop("#p-unf", T.survived);
      __CAP__
      __CTA__
    """.replace("__MX__", str(mol[0])).replace("__MY__", str(round(mol[1])))
    js = js.replace("__CAP__", cap_js).replace("__CTA__", cta_js)
    fx(T["watch"] + 0.3, "pill", 0.6); fx(T["brush"], "whoosh", 0.5)
    fx(T["slam"] - 0.1 + FOLEY["plasma"]["peak"], "plasma"); fx(T["slam"], "bump", 0.6); fx(T["fuse"], "signal")
    fx(T["chain"], "thud", 0.5); fx(T["nothing"] + 0.3, "click"); fx(T["press"] - 0.4, "zoom", 0.6)
    fx(T["press"], "watch_click"); fx(T["micro"], "boom"); fx(T["vapor"] + 0.5, "dizzy"); fx(T["survived"], "pill")
    fx(T["end"] + 0.5, "pill")
    comp = dual_scene_doc("main", CSS, paper, bp, hud_html_, EP_JS + js, cues=T, w=W, h=H)
    project("short2-nuke", total, comp, FX, None, os.path.join(EP, "assets/music_bed.wav"), segs[0][0])


if __name__ == "__main__":
    short1()
    short2()
