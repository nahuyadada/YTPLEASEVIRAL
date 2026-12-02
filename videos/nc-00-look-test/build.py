#!/usr/bin/env python3
"""10-second dual-theme look test (second channel).
Story Mode: YOU walks in, stubs a toe on a table leg (HUD, status pill, pill headline).
Camera zooms into the toe -> X-Ray Blueprint: foot cutaway, leader callouts, nerve signal
particles, NORMAL vs YOU bars, live telemetry box. All illustrative."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "hf"))
from dualtheme import (hoodie_svg, hud_html, leader, telemetry, dual_scene_doc, dual_root_doc, foley_tags, copy_foley,  # noqa: E402
                       INK, TAN, SLATE, LINE, HOODIE, DANGER, SAFE, ENERGY, NAVY)

TOTAL = 10.0
SID = "test"

# ---------------------------------------------------------------- World A: Story (paper)
paper = f"""
        <div class="prop" style="left:560px;top:210px;width:1240px;height:690px;border-radius:300px;opacity:0.45"></div>
        <div class="prop" style="left:1330px;top:200px;width:300px;height:300px;border-radius:6px"></div>
        {"".join(f'<div class="prop" style="left:{1344 + dx}px;top:{214 + dy}px;width:128px;height:128px;background:#F5F0E6;border-radius:3px"></div>'
                 for dx in (0, 144) for dy in (0, 144))}
        <div class="prop" style="left:1100px;top:600px;width:560px;height:30px;border-radius:6px;background:#D9CDB6"></div>
        <div class="prop" style="left:1140px;top:630px;width:30px;height:256px;background:#D9CDB6"></div>
        <div class="prop" style="left:1610px;top:630px;width:30px;height:256px;background:#D9CDB6"></div>
        {hoodie_svg("you", 150, 198, 1.9)}
        <svg id="bump" style="position:absolute;left:1060px;top:786px;width:160px;height:160px;overflow:visible;opacity:0" viewBox="0 0 160 160">
          {"".join(f'<path d="M80 80 L{80 + 70 * __import__("math").cos(a * 0.785):.1f} {80 + 70 * __import__("math").sin(a * 0.785):.1f}" stroke="{DANGER}" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="0.55 1" stroke-dashoffset="-0.45"/>' for a in range(8))}
        </svg>
        <div class="hd" id="hw" style="left:120px;top:760px"><span class="w hide" id="hw0">YOUR</span> <span class="w hide" id="hw1">TOE</span></div>
        <div class="pillh hide" id="hp" style="left:112px;top:895px;background:{DANGER};color:#FFFFFF">SENDS AN ALARM</div>
"""

# ---------------------------------------------------------------- World B: X-Ray blueprint
SKIN = ("M880 -60 L880 600 Q870 690 820 740 Q788 800 840 832 L1330 842 Q1392 840 1394 800 "
        "Q1392 768 1330 760 L1150 720 Q1080 690 1060 620 L1060 -60")
NERVE = "M1362 788 C1250 762 1120 742 1062 700 C1000 650 1036 500 1031 300 C1028 150 1031 40 1032 -60"
bone = f'fill="rgba(241,245,249,0.06)" stroke="{LINE}" stroke-width="3" stroke-linejoin="round"'
bp = f"""
        <svg style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible" data-layout-allow-overflow>
          <rect x="1396" y="520" width="44" height="380" rx="4" fill="none" stroke="{LINE}" stroke-width="2.5" opacity="0.25"/>
          <path d="{SKIN}" fill="rgba(241,245,249,0.04)" stroke="{LINE}" stroke-width="3" opacity="0.25"/>
          <rect x="950" y="-60" width="52" height="660" rx="24" {bone}/>
          <rect x="902" y="-60" width="24" height="650" rx="12" {bone}/>
          <ellipse cx="962" cy="662" rx="62" ry="40" {bone}/>
          <path d="M852 702 Q828 760 862 802 L960 802 Q992 760 958 702 Z" {bone}/>
          <ellipse cx="1052" cy="716" rx="36" ry="26" {bone}/>
          <rect x="1090" y="742" width="160" height="24" rx="12" transform="rotate(15 1090 754)" {bone}/>
          <rect x="1262" y="776" width="58" height="20" rx="10" transform="rotate(7 1262 786)" {bone}/>
          <rect x="1326" y="782" width="48" height="18" rx="9" transform="rotate(4 1326 791)" {bone}/>
        </svg>
        <div id="glow" style="position:absolute;left:1290px;top:700px;width:190px;height:190px;border-radius:50%;opacity:0;
             background:radial-gradient(circle, rgba(239,68,68,0.75) 0%, rgba(239,68,68,0.25) 40%, rgba(239,68,68,0) 70%)"></div>
        <svg style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible" data-layout-allow-overflow>
          <path id="crack" d="M1366 783 L1376 792 L1369 798 L1380 806" fill="none" stroke="{DANGER}" stroke-width="4"
                stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1"/>
          <path id="nerve" d="{NERVE}" fill="none" stroke="{ENERGY}" stroke-width="3" stroke-dasharray="1 1.2" stroke-dashoffset="1"
                pathLength="1" opacity="0.8"/>
        </svg>
        {"".join(f'<div class="sig hide" id="sig{i}"></div>' for i in range(4))}
        {leader("c1", [(1388, 796), (1470, 690), (1515, 690)], "1. IMPACT", 1530, 666)}
        {leader("c2", [(1046, 470), (1515, 470)], "2. SIGNAL", 1530, 446)}
        {leader("c3", [(1032, 250), (1515, 250)], "3. RESPONSE", 1530, 226)}
        <div class="hd hide" id="bh" style="left:120px;top:190px;font-size:100px;color:{LINE}">INSIDE</div>
        <div class="pillh hide" id="bpill" style="left:112px;top:310px;font-size:64px;background:{ENERGY};color:{INK}">THE ALARM</div>
        <div class="cmp hide" id="cl0" style="left:120px;top:800px;font-size:24px;color:{SLATE}">SIGNAL STRENGTH</div>
        <div class="cmp hide" id="cl1" style="left:120px;top:852px">NORMAL</div>
        <div class="cbar" id="cb0" style="left:300px;top:846px;width:160px;background:{SLATE}"></div>
        <div class="cmp hide" id="cv0" style="left:476px;top:852px;color:{SLATE}">LOW</div>
        <div class="cmp hide" id="cl2" style="left:120px;top:922px;color:{HOODIE}">YOU</div>
        <div class="cbar" id="cb1" style="left:300px;top:916px;width:420px;background:{DANGER}"></div>
        <div class="cmp hide" id="cv1" style="left:736px;top:922px;color:{DANGER}">MAX</div>
        {telemetry("tele", 1490, 830, 340, 150, "NERVE SIGNAL")}
"""

hud = (hud_html("STEP 1 / 3", "STATUS: INTACT", SAFE) +
       f'<div class="hud hpill hide" id="hud-step2" style="left:70px;top:58px;color:{LINE}">STEP 2 / 3</div>'
       f'<div class="hud status hide" id="hud-status2" style="right:70px;top:130px;background:{DANGER}" data-layout-allow-overlap>STATUS: ALARM</div>'
       f'<div class="tagi" style="right:70px;top:1020px">Illustrative</div>')

css = f"""
.sig {{ position: absolute; left: 0; top: 0; width: 20px; height: 20px; border-radius: 50%; background: {ENERGY};
        box-shadow: 0 0 18px 4px rgba(245,158,11,0.55); }}
"""

js = f"""
      // ---------------- cameras + the zoom from Story into X-Ray
      const A = camera(SID + "-a", {{ x: 0, y: 0, s: 1 }});
      A.to(0, {{ s: 1.03, x: 24 }}, 3.3, "sine.inOut")
       .to(3.35, {{ x: 172, y: 346, s: 1.8 }}, 0.7, "power2.inOut")
       .to(4.05, {{ s: 3.6 }}, 0.45, "power2.in")
       .to(4.5, {{ s: 8 }}, 0.5, "power2.in");
      startMode("#" + SID + "-b", false); iris("#" + SID + "-b", 4.3, 0.6, 960, 540);
      const B = camera(SID + "-b", {{ x: 428, y: 258, s: 2.4 }});
      B.to(4.3, {{ x: 0, y: 0, s: 1 }}, 1.5, "power3.out").to(5.8, {{ s: 1.035, x: 10 }}, 4.2, "sine.inOut");

      // ---------------- HUD
      stopwatch("#hud-time", 0, {TOTAL}, 1);
      fade("#hud-status", 1.95, 0, 0.08); inn("#hud-status2", 1.95);
      tl.fromTo("#hud-status2", {{ scale: 0.7 }}, {{ scale: 1, duration: 0.35, ease: "back.out(3)" }}, 1.95);
      tl.fromTo(["#hud-step", "#hud-watch"], {{ color: "{INK}" }}, {{ color: "{LINE}", duration: 0.3, immediateRender: false }}, 4.55);
      out("#hud-step", 4.85); inn("#hud-step2", 5.05);

      // ---------------- YOU walks in: 4 steps (contact / passing), body bob, arm swing; stubs the toe
      const Y = rig("you");
      Y.pose(0.25, {{ x: 674 }}, 1.64, "none");
      const C = (f) => f === "A"
        ? {{ lA: [-22, 4], lB: [20, 16], aA: [26, -6], aB: [-12, -4], lean: 3, y: 0 }}
        : {{ lA: [20, 16], lB: [-22, 4], aA: [12, -4], aB: [-26, 6], lean: 3, y: 0 }};
      const P = (sw) => sw === "A"
        ? {{ lA: [-4, 42], lB: [2, 0], aA: [18, -6], aB: [-18, 6], lean: 4, y: -14 }}
        : {{ lA: [2, 0], lB: [-4, 42], aA: [18, -6], aB: [-18, 6], lean: 4, y: -14 }};
      ["P:A", "C:A", "P:B", "C:B", "P:A", "C:A", "P:B", "C:B"].forEach((k, i) => {{
        const [kind, leg] = k.split(":"), t = 0.25 + 0.205 * i;
        Y.pose(t, kind === "C" ? C(leg) : P(leg), 0.205, kind === "C" ? "power1.in" : "power1.out");
      }});
      // impact: a dip and a recoil, then he grabs the foot and hops
      tl.fromTo("#bump", {{ opacity: 0, scale: 0.3, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.16, ease: "power3.out", immediateRender: false }}, 1.9);
      tl.fromTo("#bump", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.3, immediateRender: false }}, 2.3);
      Y.face(1.92, "shocked").pose(1.9, {{ lean: -7, y: 10, aA: [40, -20], aB: [-40, 20] }}, 0.08, "power2.out");
      Y.pose(2.0, {{ lB: [-72, 84], lA: [4, 0], aA: [-14, -24], aB: [-6, -16], lean: 7, y: -46, cross: true }}, 0.18, "power3.out");
      const hops = [[2.18, -8], [2.34, -40], [2.5, -6], [2.66, -36], [2.82, -4]];
      hops.forEach(([t, yy]) => Y.pose(t, {{ y: yy }}, 0.16, yy < -20 ? "power2.out" : "power2.in"));
      Y.shake(2.2, 0.6, 1.6);
      Y.face(2.5, "sweating").sweat(2.5, 4.4);
      Y.pose(2.98, {{ lB: [-3, 0], lA: [3, 0], aA: [20, -8], aB: [-20, 8], lean: 0, y: 0 }}, 0.3, "power2.inOut");
      Y.face(3.3, "curious").pose(3.3, {{ lean: 5, aB: [-28, -24] }}, 0.35, "power2.inOut");

      // ---------------- paper headline: words as said, punchline in a pill
      inn("#hw0", 2.45); inn("#hw1", 2.7);
      inn("#hp", 3.0); tl.fromTo("#hp", {{ scale: 0.6 }}, {{ scale: 1, duration: 0.4, ease: "back.out(2.5)", transformOrigin: "0% 50%" }}, 3.0);

      // ---------------- X-Ray: impact, signal up, response down
      draw("#crack", 4.95, 0.3);
      for (let t = 4.9; t < 9.8; t += 0.9) {{
        tl.fromTo("#glow", {{ opacity: 0.35, scale: 0.85 }}, {{ opacity: 1, scale: 1.08, duration: 0.45, ease: "sine.inOut", immediateRender: false }}, t);
        tl.fromTo("#glow", {{ opacity: 1, scale: 1.08 }}, {{ opacity: 0.35, scale: 0.85, duration: 0.45, ease: "sine.inOut", immediateRender: false }}, t + 0.45);
      }}
      inn("#bh", 5.35); inn("#bpill", 5.6);
      tl.fromTo("#bpill", {{ scale: 0.6 }}, {{ scale: 1, duration: 0.4, ease: "back.out(2.5)", transformOrigin: "0% 50%" }}, 5.6);
      const callout = (id, t) => {{ tl.fromTo("#" + id + "-dot", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, t);
        tl.fromTo("#" + id + "-ln", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }}, t);
        inn("#" + id, t + 0.3); }};
      callout("c1", 5.75);
      inn("#tele", 5.9);
      tl.fromTo("#tele-wave", {{ x: 0 }}, {{ x: -2060, duration: {TOTAL} - 5.9, ease: "none" }}, 5.9);
      draw("#nerve", 6.1, 0.7);
      const sig = (i, t, from, to, d) => {{ inn("#sig" + i, t);
        pathPacket("sig" + i, "#nerve", 20, 20).to(t, from, 0.001, "none").to(t + 0.01, to, d, "power1.inOut");
        tl.fromTo("#sig" + i, {{ opacity: 1 }}, {{ opacity: 0, duration: 0.2, immediateRender: false }}, t + d - 0.1); }};
      sig(0, 6.4, 0, 1, 1.5); sig(1, 6.65, 0, 1, 1.5); sig(2, 6.9, 0, 1, 1.5);
      callout("c2", 6.9);
      callout("c3", 7.7);
      sig(3, 8.05, 1, 0, 1.3);
      const b0 = grow("#cb0", 160), b1 = grow("#cb1", 420);
      inn("#cl0", 8.1); inn("#cl1", 8.2); inn("#cl2", 8.6);
      b0.to(8.3, 160, 0.5, "power3.out"); inn("#cv0", 8.6);
      b1.to(8.7, 420, 0.7, "power3.out"); inn("#cv1", 9.2);
"""

FX = [(0.66, "step1"), (1.07, "step2"), (1.48, "step3"), (1.9, "bump"), (1.9, "punch", 0.6),
      (1.95, "alarm"), (2.34, "step1", 0.5), (2.66, "step2", 0.5), (2.98, "step3", 0.6),
      (2.45, "click"), (2.7, "click"), (3.0, "pill"), (4.85, "zoom"), (5.05, "tick"),
      (5.35, "click"), (5.6, "pill"), (5.75, "click"), (6.2, "heartbeat", 0.5), (7.0, "signal"),
      (6.9, "click"), (7.1, "heartbeat", 0.45), (7.7, "click"), (8.0, "heartbeat", 0.45),
      (8.2, "whoosh", 0.6), (8.3, "click"), (8.7, "thud"), (8.9, "heartbeat", 0.4), (9.45, "heartbeat", 0.35)]

open("compositions/test.html", "w").write(dual_scene_doc(SID, css, paper, bp, hud, js))
copy_foley(".")
open("index.html", "w").write(dual_root_doc(TOTAL, [(SID, 0, TOTAL)], foley_tags(FX)))
print("built")
