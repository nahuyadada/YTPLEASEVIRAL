"""Shared pieces for building a Stack Economics video on the locked template.

Scene files are generated: each scene = CSS + HTML + JS, with a `T` object of
cue times (seconds, scene-local) computed from the narrator's word timestamps.
"""
import json, re

W_, H_ = 1920, 1080


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


class Cues:
    """Word-timestamp lookup for one beat, in scene-local seconds."""

    def __init__(self, words, beat, scene_start):
        self.ws = [w for w in words if w["beat"] == beat and norm(w["word"])]
        self.t0 = scene_start
        self.toks = [norm(w["word"]) for w in self.ws]

    def __call__(self, phrase, n=1, after=0.0, edge="start"):
        q = [norm(p) for p in phrase.split() if norm(p)]
        hits = 0
        for i in range(len(self.toks) - len(q) + 1):
            if self.toks[i:i + len(q)] == q and self.ws[i]["start"] - self.t0 >= after - 1e-6:
                hits += 1
                if hits == n:
                    w = self.ws[i + len(q) - 1] if edge == "end" else self.ws[i]
                    return round(w[edge] - self.t0, 3)
        raise KeyError(f"cue not found: {phrase!r} (n={n}, after={after})")

    def words_of(self, text, after=0.0):
        """Start time of each word of `text`, as spoken in order (for word-synced lines)."""
        q = [norm(w) for w in text.split() if norm(w)]
        for i in range(len(self.toks) - len(q) + 1):
            if self.toks[i:i + len(q)] == q and self.ws[i]["start"] - self.t0 >= after - 1e-6:
                return [round(self.ws[i + k]["start"] - self.t0, 3) for k in range(len(q))]
        raise KeyError(f"line not found: {text!r} (after={after})")

    @property
    def last_end(self):
        return round(self.ws[-1]["end"] - self.t0, 3)


# ---------------------------------------------------------------- CSS / JS

BASE_CSS = r"""
#root { position: absolute; inset: 0; font-family: "Inter", sans-serif; color: #ece8df; }
.sc { position: absolute; inset: 0; }
.w { display: inline-block; }
.h { position: absolute; left: 200px; top: 150px; width: 1520px; font-size: 76px; font-weight: 900;
     line-height: 1.05; letter-spacing: -0.02em; }
.abs { position: absolute; }
.lbl { position: absolute; font-size: 32px; color: #77777b; white-space: nowrap; }
.lbl b { color: #ece8df; font-weight: 700; }
.src { position: absolute; left: 200px; top: 944px; width: 1520px; font-size: 28px; color: #77777b; }
.red { color: #e5484d; } .green { color: #4cc38a; } .grey { color: #77777b; } .ink { color: #ece8df; }
.hero { position: absolute; font-size: 170px; font-weight: 900; line-height: 1; letter-spacing: -0.03em;
        font-variant-numeric: tabular-nums; }
.val { position: absolute; font-size: 56px; font-weight: 900; line-height: 1; font-variant-numeric: tabular-nums;
       white-space: nowrap; }
.node { position: absolute; height: 76px; display: flex; align-items: center; justify-content: center;
        font-size: 32px; font-weight: 700; background: #1a1b1e; border: 3px solid #3a3b3f; border-radius: 10px;
        box-shadow: 0 0 0 0 rgba(236, 232, 223, 0); white-space: nowrap; }
.node small { font-weight: 400; color: #77777b; font-size: 28px; margin-left: 12px; }
.bar { position: absolute; height: 110px; border-radius: 14px; clip-path: inset(0 100% 0 0 round 14px); }
.seg { position: absolute; top: 0; height: 110px; display: flex; align-items: center; padding-left: 24px;
       font-size: 30px; font-weight: 700; color: #111214; white-space: nowrap; overflow: hidden; }
.dash { position: absolute; width: 0; border-left: 3px dashed rgba(236, 232, 223, 0.45);
        clip-path: inset(0 0 100% 0); }
.panel { position: absolute; background: #1a1b1e; border: 3px solid #3a3b3f; border-radius: 10px; }
.hide { opacity: 0; }
"""

PRELUDE = r"""
const tl = gsap.timeline({ paused: true });
const Q = (s) => Array.from(document.querySelectorAll(s));
const INK = "#ece8df", GREY = "#77777b", RED = "#e5484d", GREEN = "#4cc38a", EDGE = "#3a3b3f";
const NOGLOW = "0 0 0 0 rgba(236, 232, 223, 0)";
const GLOW = { [INK]: "0 0 28px 2px rgba(236, 232, 223, 0.22)", [RED]: "0 0 28px 2px rgba(229, 72, 77, 0.30)",
               [GREEN]: "0 0 28px 2px rgba(76, 195, 138, 0.30)" };
const inn = (sel, t, gap) => tl.fromTo(sel, { opacity: 0, filter: "blur(6px)" },
  { opacity: 1, filter: "blur(0px)", duration: 0.15, ease: "power4.out", stagger: gap || 0 }, t);
const out = (sel, t, gap) => tl.fromTo(sel, { opacity: 1, filter: "blur(0px)" },
  { opacity: 0, filter: "blur(6px)", duration: 0.18, ease: "power3.in", stagger: gap || 0, immediateRender: false }, t);
const fade = (sel, t, to, d) => tl.fromTo(sel, { opacity: 1 }, { opacity: to, duration: d || 0.3, ease: "power2.inOut", immediateRender: false }, t);
// Words of a line appear as the narrator says them
const say = (sel, times) => Q(sel).forEach((el, i) => inn(el, times[Math.min(i, times.length - 1)]));
// Reveal left to right (never scaleX: labels stay crisp)
const wipe = (sel, t, d) => tl.fromTo(sel, { clipPath: "inset(0 100% 0 0 round 14px)" },
  { clipPath: "inset(0 0% 0 0 round 14px)", duration: d || 0.6, ease: "expo.out" }, t);
const drop = (sel, t, d) => tl.fromTo(sel, { clipPath: "inset(0 0 100% 0)" },
  { clipPath: "inset(0 0 0% 0)", duration: d || 0.4, ease: "power2.inOut" }, t);
// A value animated through several states; paint(v) draws it
function val(init, paint) {
  const o = { v: init }; let prev = init, first = true; paint(init);
  return { to(t, v, d, ease) {
    tl.fromTo(o, { v: prev }, { v, duration: d, ease: ease || "power2.inOut", immediateRender: first,
      onUpdate: () => paint(o.v) }, t);
    prev = v; first = false; return this; } };
}
// Bar of full width W (px) revealed to w px; optional label riding the edge
function grower(barSel, W, labelSel, fmt, perPx) {
  const b = document.querySelector(barSel), l = labelSel ? document.querySelector(labelSel) : null;
  return val(0, (w) => {
    b.style.clipPath = "inset(0 " + Math.max(0, W - w).toFixed(1) + "px 0 0 round 14px)";
    if (l) { l.style.transform = "translateX(" + w.toFixed(1) + "px)"; if (fmt) l.textContent = fmt(w * perPx); }
  });
}
const light = (sel, t, color, from) => { const f = from || EDGE;
  tl.fromTo(sel, { borderColor: f, boxShadow: f === EDGE ? NOGLOW : GLOW[f] },
    { borderColor: color, boxShadow: GLOW[color], duration: 0.12, ease: "none", immediateRender: false }, t); };
const unlight = (sel, t, from) => tl.fromTo(sel, { borderColor: from, boxShadow: GLOW[from] },
  { borderColor: EDGE, boxShadow: NOGLOW, duration: 0.45, ease: "power2.out", immediateRender: false }, t);
const flash = (sel, t) => { light(sel, t, INK); unlight(sel, t + 0.3, INK); };
const tint = (sel, t, from, to, d) => tl.fromTo(sel, { color: from }, { color: to, duration: d || 0.3, ease: "power2.inOut", immediateRender: false }, t);
const usd = (v) => "$" + Math.round(v).toLocaleString("en-US");
const usd2 = (v) => "$" + v.toFixed(2);
"""


def words_html(text, cls="w", red=(), green=()):
    out = []
    for i, wd in enumerate(text.split()):
        c = cls
        if i in red: c += " red"
        if i in green: c += " green"
        out.append(f'<span class="{c}">{wd}</span>')
    return " ".join(out)


def scene_file(sid, css, html, js, cues, exit_at=None, exit_sel=None):
    """One sub-composition. Everything sits in #<sid> so the scene can exit as one."""
    exit_js = ""
    if exit_at is not None:
        sel = exit_sel or f"#{sid}"
        exit_js = (f'tl.to({json.dumps(sel)}, {{ opacity: 0, filter: "blur(8px)", duration: 0.22, '
                   f'ease: "power3.in" }}, {exit_at});')
    return f"""<template>
  <style>{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W_}" data-height="{H_}">
    <div class="sc" id="{sid}">
{html}
    </div>
  </div>
  <script>
    (function () {{
      const T = {json.dumps(cues)};
{PRELUDE}
{js}
      {exit_js}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""
