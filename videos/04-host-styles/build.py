#!/usr/bin/env python3
"""Three host styles doing the same 6.5 s action: point -> red spike -> panic -> confused shrug."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "hf"))
from v2 import scene_doc, root_doc, sfx_tags, copy_sfx                       # noqa: E402
from stickman import stickman_svg, STICKMAN_CSS, RIG_JS, PILL_RIG_JS, BOIL_JS  # noqa: E402

D = 6.5
STYLES = [
    ("editorial", "1 · Editorial stickman", "thick rounded strokes · big head · red tie"),
    ("sketchy", "2 · Sketchy line-boil", "hand-drawn outline that wobbles every 3 frames"),
    ("pill", "3 · Pill body + floating hands", "no elbows to kink · slick and geometric"),
]
CSS = STICKMAN_CSS + """
.vb { position: absolute; top: 100px; width: 150px; height: 440px; border-radius: 10px; clip-path: inset(100% 0 0 0 round 10px); }
.bv { position: absolute; top: 540px; width: 150px; text-align: center; font-size: 40px; font-weight: 900; }
.bm { position: absolute; top: 556px; width: 150px; text-align: center; font-size: 30px; color: #77777b; }
.sub { position: absolute; font-size: 34px; color: #77777b; }
"""


def scene(i, style, title, sub):
    sid = f"st{i}"
    bars = ""
    for k, (m, v, red) in enumerate([("Jan", "$40k", 0), ("Feb", "$52k", 0), ("Mar", "$61k", 1)]):
        x = 110 + k * 210
        bars += (f'<div class="vb" id="{sid}-bar{k}" style="left:{x}px;background:{"#e5484d" if red else "#ece8df"}"></div>'
                 f'<div class="bv{" red" if red else ""} hide" id="{sid}-bv{k}" style="left:{x}px">{v}</div>'
                 f'<div class="bm" style="left:{x}px">{m}</div>')
    world = f"""
      <h1 class="h" style="left:200px;top:120px">{title}</h1>
      <div class="sub" style="left:200px;top:212px">{sub}</div>
      <div class="persp" style="left:180px;top:300px;width:820px;height:640px">
        <div class="card" id="{sid}-chart" style="left:0;top:0;width:820px;height:640px">
          <div class="lbl" style="left:40px;top:28px"><b>Agent bill per month</b></div>
          <div class="tag" style="left:40px;top:70px">Illustrative</div>
          <div style="position:absolute;left:80px;top:540px;width:680px;height:2px;background:#2a2b2e"></div>
          {bars}
        </div>
      </div>
      {stickman_svg(sid + "-h", 1180, 300, 1.6, style=style)}"""
    if style == "pill":
        host = f'const H = pillRig("{sid}-h");'
        acts = """
      H.pose(0.6, { hA: [-30, 140] }, 0.5).face(0.6, "confident");
      H.face(1.85, "shocked").pose(1.85, { hA: [36, 40], hB: [204, 40], lean: 7, x: 24 }, 0.25, "back.out(2)");
      H.face(2.5, "sweating").sweat(2.5, 4.3).pose(2.6, { hA: [70, 70], hB: [170, 70] }, 0.35, "power2.out");
      H.shake(2.95, 1.3, 2.5);
      H.face(4.4, "confused").pose(4.4, { hA: [46, 176], hB: [194, 176], lean: 0, x: 0 }, 0.5);
      H.pose(5.4, { hA: [-30, 140] }, 0.5).face(5.4, "confident");"""
    else:
        host = f'const H = rig("{sid}-h");' + (f' boil("{sid}-h", {D}, 3);' if style == "sketchy" else "")
        acts = """
      H.pose(0.6, { aA: [100, -12], aB: [-18, 8] }, 0.5).face(0.6, "confident");
      H.face(1.85, "shocked").pose(1.85, { aA: [140, -30], aB: [-140, 30], lean: 8, x: 24 }, 0.25, "back.out(2)");
      H.face(2.5, "sweating").sweat(2.5, 4.3).pose(2.6, { aA: [130, 61], aB: [-130, -61] }, 0.35, "power2.out");
      H.shake(2.95, 1.3, 2.5);
      H.face(4.4, "confused").pose(4.4, { aA: [55, -95], aB: [-55, 95], lean: 0, x: 0 }, 0.5);
      H.pose(5.4, { aA: [100, -12], aB: [-18, 8] }, 0.5).face(5.4, "confident");"""
    js = RIG_JS + PILL_RIG_JS + BOIL_JS + f"""
      const cam = camera("{sid}", {{ x: 0, y: 0, s: 1 }});
      cam.to(0.1, {{ s: 1.04, x: 30 }}, {D - 0.2}, "sine.inOut");
      tl.fromTo("#{sid}-chart", {{ rotationY: 12, rotationX: 3 }}, {{ rotationY: 5, rotationX: 1, duration: {D}, ease: "sine.inOut" }}, 0);
      const bar = (k) => {{ const b = document.getElementById("{sid}-bar" + k), v = document.getElementById("{sid}-bv" + k);
        return val(0, (h) => {{ b.style.clipPath = "inset(" + (440 - h).toFixed(1) + "px 0 0 0 round 10px)";
                                v.style.transform = "translateY(" + (-h - 56).toFixed(1) + "px)"; }}); }};
      bar(0).to(0.2, 130, 0.5, "expo.out"); inn("#{sid}-bv0", 0.45);
      bar(1).to(0.45, 170, 0.5, "expo.out"); inn("#{sid}-bv1", 0.7);
      const b2 = bar(2); b2.to(1.2, 210, 0.5, "expo.out"); inn("#{sid}-bv2", 1.45);
      b2.to(1.8, 430, 0.45, "power4.out");
      const v2 = document.getElementById("{sid}-bv2");
      val(61, (k) => v2.textContent = "$" + Math.round(k) + "k").to(1.8, 180, 0.45, "power4.out");
      {host}{acts}
"""
    return sid, scene_doc(sid, CSS, world, js)


hosts, sfx = [], []
for i, (style, title, sub) in enumerate(STYLES):
    sid, doc = scene(i + 1, style, title, sub)
    open(f"compositions/{sid}.html", "w").write(doc)
    t0 = i * D
    hosts.append((sid, t0, D))
    sfx += [(t0 + 0.2, "click"), (t0 + 0.45, "click2"), (t0 + 1.2, "click"), (t0 + 1.8, "thud")]
copy_sfx(".")
open("index.html", "w").write(root_doc(D * 3, hosts, sfx_tags(sfx)))
print("built", len(hosts), "styles,", D * 3, "s")
