"""Stack Economics signature host: a rigged white-line SVG stickman.

stickman_svg(pid, x, y, scale) -> SVG markup (absolutely positioned; feet at y + 356*scale)
RIG_JS                         -> JS helpers, include once per scene AFTER the v2 prelude:
    const A = rig("pid");
    A.pose(t, { aA: [shoulder, elbow], aB: [...], lA: [hip, knee], lB: [...], lean, x, y }, dur, ease)
    A.face(t, "neutral" | "confident" | "confused" | "sweating" | "shocked")
    A.sweat(t0, t1)            // drops fall from the head while sweating
    A.shake(t, dur, deg)       // nervous tremble
    A.prop(t, "bill" | "laptop" | "gpu" | null)
Angles are degrees, clockwise; 0 = limb hanging straight down.
Arm A is on screen-left, arm B on screen-right. aA ≈ +100 points left, aB ≈ -100 points right.

Joint pivots (local SVG units, viewBox 0 0 240 380):
  shoulder (120,122) · elbow (120,178) · hand (120,232)
  hip (120,228)      · knee (120,292)  · foot (120,356)
"""

INK, GREEN, RED, GROUND = "#ece8df", "#4cc38a", "#e5484d", "#111214"
FACES = ("neutral", "confident", "confused", "sweating", "shocked")


def _faces(p):
    eyes = f'<circle cx="107" cy="58" r="4.5" fill="{INK}"/><circle cx="133" cy="58" r="4.5" fill="{INK}"/>'
    s = f'stroke="{INK}" stroke-width="4" stroke-linecap="round" fill="none"'
    f = {
        "neutral": eyes + f'<path d="M108 80 H132" {s}/>',
        "confident": eyes + f'<path d="M104 76 Q120 92 136 76" {s}/><path d="M125 45 L141 42" {s}/>',
        "confused": eyes + f'<path d="M126 42 L141 37" {s}/><path d="M100 47 L114 48" {s}/>'
                           f'<path d="M106 81 Q113 75 120 81 T134 81" {s}/>',
        "sweating": eyes + f'<path d="M99 50 L114 44" {s}/><path d="M126 44 L141 50" {s}/>'
                           f'<path d="M105 84 Q112 77 120 84 T135 84" {s}/>'
                           f'<g id="{p}-drops">'
                           f'<path id="{p}-d1" d="M156 36 q-6 10 0 14 q6 -4 0 -14z" fill="{INK}" opacity="0.75"/>'
                           f'<path id="{p}-d2" d="M86 50 q-5 8 0 11 q5 -3 0 -11z" fill="{INK}" opacity="0.6"/></g>',
        "shocked": f'<circle cx="106" cy="56" r="8" {s}/><circle cx="134" cy="56" r="8" {s}/>'
                   f'<circle cx="106" cy="57" r="2.5" fill="{INK}"/><circle cx="134" cy="57" r="2.5" fill="{INK}"/>'
                   f'<ellipse cx="120" cy="84" rx="8" ry="11" {s}/><path d="M97 40 L113 36" {s}/><path d="M127 36 L143 40" {s}/>',
    }
    return "".join(f'<g id="{p}-f-{k}" opacity="{1 if k == "neutral" else 0}">{v}</g>' for k, v in f.items())


def _props(p):
    return (
        f'<g id="{p}-p-bill" opacity="0"><rect x="84" y="226" width="72" height="38" rx="5" fill="{GREEN}"/>'
        f'<text x="120" y="252" text-anchor="middle" font-family="Inter" font-weight="900" font-size="20" fill="{GROUND}">$1B</text></g>'
        f'<g id="{p}-p-laptop" opacity="0"><rect x="88" y="218" width="64" height="40" rx="4" fill="{GROUND}" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M80 262 H160" stroke="{INK}" stroke-width="5" stroke-linecap="round"/></g>'
        f'<g id="{p}-p-gpu" opacity="0"><rect x="78" y="222" width="84" height="40" rx="5" fill="{GROUND}" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="101" cy="242" r="11" fill="none" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="139" cy="242" r="11" fill="none" stroke="{INK}" stroke-width="3"/></g>'
    )


def stickman_svg(pid, x, y, scale=1.0, label=None):
    """A stickman at page position (x, y) = top-left of its 240x380 box, times scale."""
    w, h = round(240 * scale, 1), round(380 * scale, 1)
    ln = f'stroke="{INK}" stroke-width="7" stroke-linecap="round" fill="none"'
    lab = ""
    if label:
        lab = (f'<div class="sm-label" id="{pid}-label" style="left:{x}px;top:{round(y + h + 6, 1)}px;'
               f'width:{w}px">{label}</div>')
    return f"""<svg class="sm" id="{pid}-svg" viewBox="0 0 240 380" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" data-layout-allow-overflow>
  <g id="{pid}">
    <g id="{pid}-lA"><path d="M120 228 V292" {ln}/><g id="{pid}-kA"><path d="M120 292 V356" {ln}/></g></g>
    <g id="{pid}-lB"><path d="M120 228 V292" {ln}/><g id="{pid}-kB"><path d="M120 292 V356" {ln}/></g></g>
    <g id="{pid}-torso">
      <path d="M120 96 V228" {ln}/>
      <g id="{pid}-aA"><path d="M120 122 V178" {ln}/><g id="{pid}-eA"><path d="M120 178 V232" {ln}/></g></g>
      <g id="{pid}-aB"><path d="M120 122 V178" {ln}/><g id="{pid}-eB"><path d="M120 178 V232" {ln}/>{_props(pid)}</g></g>
      <g id="{pid}-head"><circle cx="120" cy="62" r="34" fill="{GROUND}" stroke="{INK}" stroke-width="7"/>{_faces(pid)}</g>
    </g>
  </g>
</svg>{lab}"""


STICKMAN_CSS = """
.sm { position: absolute; overflow: visible; }
.sm-label { position: absolute; text-align: center; font-size: 32px; font-weight: 700; color: #ece8df; }
"""

RIG_JS = r"""
function rig(p) {
  const J = { aA: ["#" + p + "-aA", "120 122"], aB: ["#" + p + "-aB", "120 122"],
              eA: ["#" + p + "-eA", "120 178"], eB: ["#" + p + "-eB", "120 178"],
              lA: ["#" + p + "-lA", "120 228"], lB: ["#" + p + "-lB", "120 228"],
              kA: ["#" + p + "-kA", "120 292"], kB: ["#" + p + "-kB", "120 292"],
              lean: ["#" + p, "120 356"] };
  const prev = { aA: 8, aB: -8, eA: 0, eB: 0, lA: 9, lB: -9, kA: 0, kB: 0, lean: 0, x: 0, y: 0 };
  const first = {};
  const rot = (k, v, t, d, e) => {
    const [sel, o] = J[k];
    tl.fromTo(sel, { rotation: prev[k], svgOrigin: o }, { rotation: v, svgOrigin: o, duration: d, ease: e,
      immediateRender: !first[k] }, t);
    first[k] = true; prev[k] = v;
  };
  // Rest pose at time 0
  Object.keys(J).forEach((k) => rot(k, prev[k], 0, 0.001, "none"));
  let face = "neutral";
  const api = {
    pose(t, q, d, e) {
      d = d === undefined ? 0.45 : d; e = e || "power3.out";
      if (q.aA) { rot("aA", q.aA[0], t, d, e); rot("eA", q.aA[1], t, d, e); }
      if (q.aB) { rot("aB", q.aB[0], t, d, e); rot("eB", q.aB[1], t, d, e); }
      if (q.lA) { rot("lA", q.lA[0], t, d, e); rot("kA", q.lA[1], t, d, e); }
      if (q.lB) { rot("lB", q.lB[0], t, d, e); rot("kB", q.lB[1], t, d, e); }
      if (q.lean !== undefined) rot("lean", q.lean, t, d, e);
      if (q.x !== undefined || q.y !== undefined) {
        const nx = q.x === undefined ? prev.x : q.x, ny = q.y === undefined ? prev.y : q.y;
        tl.fromTo("#" + p + "-svg", { x: prev.x, y: prev.y }, { x: nx, y: ny, duration: d, ease: e,
          immediateRender: !first.xy }, t);
        first.xy = true; prev.x = nx; prev.y = ny;
      }
      return api;
    },
    face(t, name) {
      if (name === face) return api;
      tl.fromTo("#" + p + "-f-" + face, { opacity: 1 }, { opacity: 0, duration: 0.08, ease: "none", immediateRender: false }, t);
      tl.fromTo("#" + p + "-f-" + name, { opacity: 0 }, { opacity: 1, duration: 0.08, ease: "none", immediateRender: false }, t);
      face = name; return api;
    },
    sweat(t0, t1) {   // drops slide down and fade, repeating, only between t0 and t1
      for (let t = t0; t < t1 - 0.5; t += 0.7) {
        tl.fromTo("#" + p + "-d1", { y: 0, opacity: 0.75 }, { y: 34, opacity: 0, duration: 0.6, ease: "power1.in", immediateRender: false }, t);
        tl.fromTo("#" + p + "-d2", { y: 0, opacity: 0.6 }, { y: 26, opacity: 0, duration: 0.55, ease: "power1.in", immediateRender: false }, t + 0.3);
      }
      return api;
    },
    shake(t, d, deg) {  // tremble: small alternating lean, ends where it started
      const n = Math.max(2, Math.round(d / 0.07)), base = prev.lean;
      for (let i = 0; i < n; i++) rot("lean", base + (i % 2 ? -deg : deg) * (1 - i / n), t + i * (d / n), d / n, "sine.inOut");
      rot("lean", base, t + d, 0.08, "sine.out");
      return api;
    },
    prop(t, name) {   // swap what the right hand holds (null = empty hand)
      if (api._prop === name) return api;
      if (api._prop) tl.fromTo("#" + p + "-p-" + api._prop, { opacity: 1 }, { opacity: 0, duration: 0.12, ease: "none", immediateRender: false }, t);
      if (name) tl.fromTo("#" + p + "-p-" + name, { opacity: 0 }, { opacity: 1, duration: 0.12, ease: "none", immediateRender: false }, t);
      api._prop = name; return api;
    },
  };
  return api;
}
"""
