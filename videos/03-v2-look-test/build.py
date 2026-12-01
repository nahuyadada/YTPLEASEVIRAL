#!/usr/bin/env python3
"""10-second v2 look test: stickman + chart spike (station A), camera pan, $1B loop (station B)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "hf"))
from v2 import scene_doc, root_doc, sfx_tags, copy_sfx          # noqa: E402
from stickman import stickman_svg, STICKMAN_CSS, RIG_JS        # noqa: E402

TOTAL = 10.0
# Loop geometry (world coordinates, station B starts at x = 1920)
CX, CY, RX, RY = 2880, 600, 470, 200


def pt(deg):
    r = math.radians(deg)
    return round(CX + RX * math.cos(r)), round(CY + RY * math.sin(r))


# ---------------------------------------------------------------- station A: chart + host
BARS = [("Jan", 130, "$40k"), ("Feb", 170, "$52k"), ("Mar", 210, "$61k")]
bars = ""
for i, (m, h, v) in enumerate(BARS):
    x = 110 + i * 210
    red = i == 2
    bars += (f'<div class="vb" id="bar{i}" style="left:{x}px;background:{"#e5484d" if red else "#ece8df"}"></div>'
             f'<div class="bv{" red" if red else ""} hide" id="bv{i}" style="left:{x}px">{v}</div>'
             f'<div class="bm" style="left:{x}px">{m}</div>')

css = STICKMAN_CSS + """
.vb { position: absolute; top: 100px; width: 150px; height: 440px; border-radius: 10px;
      clip-path: inset(100% 0 0 0 round 10px); }
.bv { position: absolute; top: 540px; width: 150px; text-align: center; font-size: 40px; font-weight: 900; }
.bm { position: absolute; top: 556px; width: 150px; text-align: center; font-size: 30px; color: #77777b; }
.loop { position: absolute; left: 0; top: 0; width: 3840px; height: 1080px; overflow: visible; }
"""

cloud, lab, chip = pt(150), pt(-90), pt(30)
world = f"""
      <h1 class="h" style="left:200px;top:150px">When the bill spikes</h1>
      <div class="persp" style="left:180px;top:280px;width:820px;height:640px">
        <div class="card" id="chart" style="left:0;top:0;width:820px;height:640px">
          <div class="lbl" style="left:40px;top:28px"><b>Agent bill per month</b></div>
          <div class="tag" style="left:40px;top:70px">Illustrative</div>
          <div style="position:absolute;left:80px;top:540px;width:680px;height:2px;background:#2a2b2e"></div>
          {bars}
        </div>
      </div>
      {stickman_svg("host", 1180, 290, 1.6)}

      <h1 class="h" style="left:2120px;top:150px">The same $1B,<br>going around</h1>
      <div class="tag" style="left:2120px;top:330px">Illustrative</div>
      <svg class="loop" viewBox="0 0 3840 1080">
        <ellipse cx="{CX}" cy="{CY}" rx="{RX}" ry="{RY}" fill="none" stroke="#3a3b3f" stroke-width="3" stroke-dasharray="10 12"/>
      </svg>
      <div class="lbl" style="left:3310px;top:478px"><b>invests</b></div>
      <div class="lbl" style="left:2250px;top:478px;width:200px;text-align:right"><b>rents compute</b></div>
      <div class="lbl" style="left:2780px;top:818px;width:200px;text-align:center"><b>buys GPUs</b></div>
      {stickman_svg("cloud", cloud[0] - 207, cloud[1] - 110, 0.9, "Cloud")}
      {stickman_svg("lab", lab[0] - 207, lab[1] - 110, 0.9, "AI Lab")}
      {stickman_svg("chip", chip[0] - 9, chip[1] - 110, 0.9, "Chipmaker")}
      {"".join(f'<div class="trail bill-tr"></div>' for _ in range(4))}
      <div class="packet hide" id="bill">$1B</div>
"""

js = RIG_JS + f"""
      const CX = {CX}, CY = {CY}, RX = {RX}, RY = {RY};
      // ---- camera: slow push on the chart, pan right to the loop, slow push again
      const cam = camera("test", {{ x: 0, y: 0, s: 1 }});
      cam.to(0.1, {{ s: 1.05, x: 40 }}, 4.6, "sine.inOut")
         .to(4.8, {{ x: 1920, s: 1.0 }}, 1.3, "power2.inOut")
         .to(6.15, {{ s: 1.045 }}, 3.85, "sine.inOut");
      tl.fromTo("#chart", {{ rotationY: 14, rotationX: 3 }}, {{ rotationY: 5, rotationX: 1, duration: 4.7, ease: "sine.inOut" }}, 0);

      // ---- bars grow; the red one spikes
      const bar = (i) => {{ const b = document.getElementById("bar" + i), v = document.getElementById("bv" + i);
        return val(0, (h) => {{ b.style.clipPath = "inset(" + (440 - h).toFixed(1) + "px 0 0 0 round 10px)";
                                v.style.transform = "translateY(" + (-h - 56).toFixed(1) + "px)"; }}); }};
      bar(0).to(0.3, 130, 0.5, "expo.out"); inn("#bv0", 0.55);
      bar(1).to(0.6, 170, 0.5, "expo.out"); inn("#bv1", 0.85);
      const b2 = bar(2); b2.to(1.4, 210, 0.5, "expo.out"); inn("#bv2", 1.65);
      b2.to(2.0, 430, 0.45, "power4.out");
      const v2 = document.getElementById("bv2");
      const money = val(61, (k) => v2.textContent = "$" + Math.round(k) + "k");
      money.to(2.0, 180, 0.45, "power4.out");

      // ---- the host
      const H = rig("host");
      H.pose(1.0, {{ aA: [100, -12], aB: [-18, 8] }}, 0.5).face(1.0, "confident");
      H.face(2.05, "shocked").pose(2.05, {{ aA: [140, -30], aB: [-140, 30], lean: 8, x: 24 }}, 0.25, "back.out(2)");
      H.face(2.7, "sweating").sweat(2.7, 4.9);
      H.pose(2.85, {{ aA: [130, 61], aB: [-130, -61] }}, 0.35, "power2.out");
      H.shake(3.2, 1.4, 2.5);

      // ---- the $1B loop: Chipmaker -> AI Lab -> Cloud -> Chipmaker -> AI Lab
      const P = packet("bill", (u) => {{ const a = (30 - 480 * u) * Math.PI / 180; return [CX + RX * Math.cos(a), CY + RY * Math.sin(a)]; }}, 74, 46);
      inn("#bill", 6.2);
      P.to(6.35, 0.25, 0.8).to(7.4, 0.5, 0.8).to(8.45, 0.75, 0.8).to(9.4, 0.92, 0.6, "power1.in");
      const C = rig("cloud"), L = rig("lab"), K = rig("chip");
      K.pose(5.9, {{ aA: [92, 0] }}, 0.4).face(5.9, "confident").pose(6.6, {{ aA: [10, 0] }}, 0.5);
      L.pose(6.85, {{ aB: [-92, 0] }}, 0.4).face(6.85, "confident").pose(7.75, {{ aB: [-8, 0] }}, 0.5);
      C.pose(8.0, {{ aB: [-92, 0] }}, 0.4).face(8.0, "confident").pose(8.75, {{ aB: [-8, 0] }}, 0.5);
      K.pose(9.05, {{ aA: [92, 0] }}, 0.4).face(9.05, "shocked").face(9.4, "confident");
      L.pose(9.55, {{ aB: [-92, 0] }}, 0.4);
"""

SFX = [(0.3, "click"), (0.6, "click2"), (1.4, "click"), (2.0, "thud"), (4.85, "whoosh"),
       (6.2, "pop"), (7.15, "click"), (8.2, "click2"), (9.2, "click")]

open("compositions/test.html", "w").write(scene_doc("test", css, world, js, world_w=3840))
copy_sfx(".")
open("index.html", "w").write(root_doc(TOTAL, [("test", 0, TOTAL)], sfx_tags(SFX)))
print("built")
