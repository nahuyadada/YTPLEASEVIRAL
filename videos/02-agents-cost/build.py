#!/usr/bin/env python3
"""Build Video #1 ("AI Agents Cost More Than They Save") from the narrator timestamps.

Reads assets/vo_words.json (make_vo.py), writes compositions/s1..s11.html and index.html.
Every cue is a word the narrator says, so re-running after a new voiceover re-syncs all.
Usage: python build.py
"""
import json, re
from build_lib import Cues, scene_file, words_html

VO = json.load(open("assets/vo_words.json"))
WORDS, BEATS = VO["words"], VO["beats"]
END_HOLD = 4.5          # final line + end card after the last word
LEAD_IN = 0.4           # scene starts this long before its first word

starts = [0.0] + [round(b["start"] - LEAD_IN, 3) for b in BEATS[1:]]
total = round(VO["duration"] + END_HOLD, 2)
ends = starts[1:] + [total]
SCENES = []


def scene(n):
    def deco(fn):
        SCENES.append((n, fn))
        return fn
    return deco


def ctx(n):
    s0, s1 = starts[n - 1], ends[n - 1]
    return Cues(WORDS, n, s0), round(s1 - s0, 3)


# ------------------------------------------------------------------ 1 receipt
@scene(1)
def s1(c, dur):
    T = dict(receipt=c("receipt"), fake=c("fake"), published=c("published"), carnegie=c("carnegie"), four=c("four dollars"), thirty=c("thirty"), strike=c("not"),
             thirteen=c("thirteen"), chat=c("chatbot"), cent=c("cent"), thousand=c("thousand"))
    css = """
    #s1-h { width: 760px; }
    .row { position: absolute; left: 1080px; width: 600px; display: flex; justify-content: space-between;
           align-items: baseline; font-size: 38px; font-weight: 700; font-variant-numeric: tabular-nums; }
    .row .v { font-size: 48px; font-weight: 900; }
    .rule { position: absolute; left: 1080px; width: 600px; height: 2px; background: #2a2b2e; }
    """
    html = f"""
      <h1 class="h" id="s1-h">What one AI task really costs</h1>
      <div class="lbl hide" id="s1-co" style="left:200px;top:330px"><b>TheAgentCompany</b> · CMU et al. · 2025</div>
      <div class="lbl hide" id="s1-pub" style="left:200px;top:376px">best published result</div>
      <div class="hero red hide" id="s1-hero" style="left:200px;top:420px">1,000×+</div>
      <div class="lbl hide" id="s1-heroc" style="left:200px;top:610px;font-size:36px">bigger bill · same models · same price list</div>
      <div class="panel" id="s1-rc" style="left:1040px;top:250px;width:680px;height:470px"></div>
      <div class="lbl" style="left:1080px;top:282px;font-size:30px">Receipt · one task, AI agent</div>
      <div class="rule" style="top:340px"></div>
      <div class="row" style="top:372px"><span>Agent attempt</span><span class="v hide" id="s1-v1">$4.20</span></div>
      <div class="abs" data-layout-allow-occlusion id="s1-strike" style="left:1070px;top:400px;width:620px;height:5px;background:#e5484d;clip-path:inset(0 100% 0 0)"></div>
      <div class="row" style="top:462px"><span>Tasks finished</span><span class="v hide" id="s1-v2">30.3%</span></div>
      <div class="rule" style="top:550px"></div>
      <div class="row" style="top:580px"><span>Per finished task</span><span class="v red hide" id="s1-v3" style="font-size:72px">$13.86</span></div>
      <div class="panel hide" id="s1-chat" style="left:1040px;top:770px;width:680px;height:120px"></div>
      <div class="row hide" id="s1-chatrow" style="top:808px"><span>One chat reply</span><span class="v hide" id="s1-v4">&lt; $0.01</span></div>
      <div class="src hide" id="s1-src">TheAgentCompany (Xu et al., CMU, 2025), best published result · Chat reply: our calculation, Claude Sonnet 5.5 list price</div>
    """
    js = """
      flash("#s1-rc", T.receipt);
      inn("#s1-co", T.fake); inn("#s1-src", T.carnegie + 0.4); inn("#s1-pub", T.published);
      out("#s1-pub", T.thousand - 0.3);
      inn("#s1-v1", T.four); inn("#s1-v2", T.thirty);
      tl.fromTo("#s1-strike", { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.4, ease: "power2.inOut" }, T.strike);
      inn("#s1-v3", T.thirteen); light("#s1-rc", T.thirteen, RED);
      inn(["#s1-chat", "#s1-chatrow"], T.chat); inn("#s1-v4", T.cent);
      inn("#s1-hero", T.thousand); inn("#s1-heroc", T.thousand + 0.3);
    """
    return css, html, js, T


# ------------------------------------------------------------------ 2 chat vs agent
GRAPH_CSS = """
    .g-you { left: 1320px; top: 212px; width: 200px; } .g-agent { left: 1270px; top: 382px; width: 300px; }
    .g-search { left: 1070px; top: 552px; width: 200px; } .g-code { left: 1320px; top: 552px; width: 200px; }
    .g-docs { left: 1570px; top: 552px; width: 200px; } .g-check { left: 1320px; top: 722px; width: 200px; }
    .g-answer { left: 1310px; top: 882px; width: 220px; }
    .gsvg { position: absolute; inset: 0; width: 1920px; height: 1080px; }
    .gsvg path { stroke: #55565b; stroke-width: 3; fill: none; }
"""


def graph_html(p):
    return f"""
      <svg class="gsvg" viewBox="0 0 1920 1080">
        <path d="M1420 291 V379"/><path d="M1420 461 L1170 549"/><path d="M1420 461 V549"/>
        <path d="M1420 461 L1670 549"/><path d="M1170 631 L1420 719"/><path d="M1420 631 V719"/>
        <path d="M1670 631 L1420 719"/><path d="M1420 801 V879"/>
      </svg>
      <div class="node g-you" id="{p}-you">You</div>
      <div class="node g-agent" id="{p}-agent">Agent<small>plans</small></div>
      <div class="node g-search" id="{p}-search">Search</div>
      <div class="node g-code" id="{p}-code">Code</div>
      <div class="node g-docs" id="{p}-docs">Docs</div>
      <div class="node g-check" id="{p}-check">Check</div>
      <div class="node g-answer" id="{p}-answer">Answer</div>"""


@scene(2)
def s2(c, dur):
    T = dict(chat=c("chatbot"), one=c("one model"), loop=c("loop"), plans=c("plans"), tool=c("calls a tool"),
             reads=c("reads"), decides=c("decides"), checks=c("checks"), billed=c("billed"),
             anth=c("anthropic"), four=c("four"), fifteen=c("fifteen"))
    css = GRAPH_CSS + """
    #s2-hA { width: 760px; }
    """
    html = f"""
      <h1 class="h" id="s2-hA">A chat is one call.<br>An agent is a loop.</h1>
      <h1 class="h hide" id="s2-hB">Tokens used, compared with one chat</h1>
      <div id="s2-p1">
        <div class="lbl hide" id="s2-cap" style="left:200px;top:432px;font-size:44px">Model calls</div>
        <div class="hero hide" id="s2-num" style="left:200px;top:490px">0</div>
        <div id="s2-mini" class="hide">
          <svg class="gsvg" viewBox="0 0 1920 1080"><path d="M1203 458 H1277"/><path d="M1483 458 H1557"/></svg>
          <div class="node" style="left:1040px;top:420px;width:160px">You</div>
          <div class="node" id="s2-model" style="left:1280px;top:420px;width:200px">Model</div>
          <div class="node" style="left:1560px;top:420px;width:200px">Answer</div>
        </div>
        <div id="s2-graph" class="hide">{graph_html("s2")}</div>
      </div>
      <div id="s2-p2">
        <div class="lbl hide" id="s2-l1" style="left:200px;top:330px">One chat reply</div>
        <div class="bar" id="s2-b1" style="left:200px;top:372px;width:80px;background:#ece8df"></div>
        <div class="val hide" id="s2-v1" style="left:230px;top:399px">1×</div>
        <div class="lbl hide" id="s2-l2" style="left:200px;top:510px">One agent</div>
        <div class="bar" id="s2-b2" style="left:200px;top:552px;width:320px;background:#ece8df"></div>
        <div class="val hide" id="s2-v2" style="left:230px;top:579px">≈ 4×</div>
        <div class="lbl hide" id="s2-l3" style="left:200px;top:690px">A multi-agent system</div>
        <div class="bar" id="s2-b3" style="left:200px;top:732px;width:1200px;background:#e5484d"></div>
        <div class="val red hide" id="s2-v3" style="left:230px;top:759px">≈ 15×</div>
      </div>
      <div class="src hide" id="s2-src">Anthropic Engineering, “How we built our multi-agent research system”, June 2025</div>
    """
    js = """
      inn("#s2-mini", T.chat);
      const num = document.getElementById("s2-num");
      const calls = val(0, (v) => num.textContent = Math.round(v));
      inn(["#s2-cap", "#s2-num"], T.one - 0.2); calls.to(T.one, 1, 0.25); flash("#s2-model", T.one);
      out("#s2-mini", T.loop); inn("#s2-graph", T.loop + 0.25);
      calls.to(T.loop + 0.25, 0, 0.2);
      calls.to(T.plans, 1, 0.25); flash("#s2-agent", T.plans);
      calls.to(T.tool, 2, 0.25); flash(["#s2-search", "#s2-code", "#s2-docs"], T.tool);
      calls.to(T.reads, 3, 0.25); flash("#s2-agent", T.reads);
      calls.to(T.decides, 4, 0.25); flash("#s2-agent", T.decides);
      calls.to(T.checks, 5, 0.25); flash("#s2-check", T.checks);
      tint("#s2-num", T.billed, INK, RED);
      out(["#s2-p1", "#s2-hA"], T.anth); inn("#s2-hB", T.anth + 0.3);
      inn(["#s2-l1", "#s2-v1"], T.anth + 0.5);
      grower("#s2-b1", 80, "#s2-v1").to(T.anth + 0.5, 80, 0.6, "expo.out");
      inn(["#s2-l2", "#s2-v2"], T.four); grower("#s2-b2", 320, "#s2-v2").to(T.four, 320, 0.7, "expo.out");
      inn(["#s2-l3", "#s2-v3"], T.fifteen); grower("#s2-b3", 1200, "#s2-v3").to(T.fifteen, 1200, 1.1, "power2.inOut");
      inn("#s2-src", T.anth + 0.6);
    """
    return css, html, js, T


# ------------------------------------------------------------------ 3 context bloat
@scene(3)
def s3(c, dur):
    T = dict(mem=c("memory"), instr=c("every instruction"), tres=c("every tool result"), every=c("everything it"),
             s50b=c("by step fifty"), step1=c("step one"), step50=c("step fifty"), f49=c("forty-nine"), tools=c("tool calls"),
             hundred=c("one hundred"), tenk=c("ten thousand"), twok=c("two thousand"), h108=c("hundred and eight"),
             addup=c("add up"), million=c("million", edge="end"), wrong=c("wrong number"), outp=c("output tokens"),
             five=c("five times"), most=c("input is most"))
    bars = []
    for i in range(50):
        h = round((10 + 2 * i) / 108 * 440, 1)
        x = round(200 + i * 30.4, 1)
        cap = h if i == 0 else round(2 / 108 * 440, 1)
        bars.append(f'<div class="st hide" id="s3-b{i}" style="left:{x}px;top:{round(860 - h, 1)}px;height:{h}px">'
                    f'<div class="cap" style="height:{cap}px"></div></div>')
    css = """
    .st { position: absolute; width: 24px; background: #4a4b50; border-radius: 3px 3px 0 0; }
    .st .cap { position: absolute; left: 0; top: 0; width: 24px; background: #ece8df; border-radius: 3px 3px 0 0; }
    .stat { position: absolute; font-size: 40px; font-weight: 700; }
    .chip { position: absolute; height: 110px; padding: 0 32px; display: flex; align-items: center; gap: 20px;
            font-size: 36px; font-weight: 700; }
    .chip .v { font-size: 56px; font-weight: 900; font-variant-numeric: tabular-nums; }
    """
    html = f"""
      <h1 class="h" id="s3-hA">Every step re-reads everything.</h1>
      <h1 class="h hide" id="s3-hB">Input is most of the bill.</h1>
      <div id="s3-pre">
        <div class="lbl hide" id="s3-mem" style="left:200px;top:262px"><b>no memory between calls</b> · so every step re-sends:</div>
        <div class="node hide" id="s3-k1" style="left:200px;top:310px;width:300px">Instructions</div>
        <div class="node hide" id="s3-k2" style="left:540px;top:310px;width:300px">Tool results</div>
        <div class="node hide" id="s3-k3" style="left:880px;top:310px;width:380px">Everything so far</div>
      </div>
      <div id="s3-pA">
        {"".join(bars)}
        <div class="lbl hide" id="s3-l1" style="left:200px;top:872px"><b>step 1</b> · the task · 10k tokens</div>
        <div class="lbl hide" id="s3-l50" style="left:1300px;top:372px;width:420px;text-align:right"><b>step 50</b> · reads all 49 before it · 108k</div>
        <div class="lbl hide" id="s3-l2k" style="left:900px;top:570px">+2k new tokens every step</div>
        <div class="stat hide" id="s3-st1" style="left:200px;top:262px">≈ 50 tool calls per task</div>
        <div class="stat hide" id="s3-st2" style="left:200px;top:318px">reads ≈ 100 tokens for every 1 it writes</div>
        <div class="lbl hide" id="s3-tc" style="left:1100px;top:262px">Total read, one task</div>
        <div class="val hide" id="s3-tot" style="left:1100px;top:302px">0</div>
        <div class="src hide" id="s3-srcA">Manus, “Context Engineering for AI Agents”, July 2025 · Our calculation: 10k start, +2k per step</div>
      </div>
      <div id="s3-pD">
        <div class="chip panel hide" id="s3-c1" style="left:200px;top:320px"><span>Output</span><span class="v red">$10</span><span class="grey" style="font-weight:400">per million tokens</span></div>
        <div class="chip panel hide" id="s3-c2" style="left:960px;top:320px"><span>Input</span><span class="v">$2</span><span class="grey" style="font-weight:400">per million tokens</span></div>
        <div class="lbl hide" id="s3-bl" style="left:200px;top:560px">This task’s bill, uncached: <b>2.95M tokens in · 30k out</b></div>
        <div class="bar" id="s3-bar" style="left:200px;top:602px;width:1300px">
          <div class="seg" style="left:0;width:1233px;background:#ece8df">Input  $5.90</div>
          <div class="seg" style="left:1237px;width:63px;background:#e5484d;padding:0"></div>
        </div>
        <div class="val red hide" id="s3-ov" style="left:1530px;top:629px">$0.30</div>
        <div class="lbl hide" id="s3-ol" style="left:1530px;top:700px">output</div>
        <div class="src hide" id="s3-srcD">Claude Sonnet 5.5 list price, Dec 2026 · Our calculation: output = input ÷ 100 (Manus, 2025)</div>
      </div>
    """
    js = """
      inn("#s3-mem", T.mem); inn("#s3-k1", T.instr); flash("#s3-k1", T.instr + 0.1);
      inn("#s3-k2", T.tres); flash("#s3-k2", T.tres + 0.1); inn("#s3-k3", T.every); flash("#s3-k3", T.every + 0.1);
      out("#s3-pre", T.tools - 0.4);
      inn(["#s3-b0", "#s3-l1"], T.step1);
      inn(["#s3-b49", "#s3-l50"], T.step50);
      inn(Array.from({ length: 48 }, (_, i) => "#s3-b" + (i + 1)), T.f49, 0.025);
      inn("#s3-st1", T.tools); inn("#s3-st2", T.hundred); inn("#s3-srcA", T.tools + 0.3);
      inn("#s3-l2k", T.twok); tint("#s3-l50", T.s50b, GREY, INK);
      const tot = document.getElementById("s3-tot");
      inn(["#s3-tc", "#s3-tot"], T.addup);
      val(0, (v) => tot.textContent = (v / 1e6).toFixed(2) + "M tokens").to(T.addup, 2.95e6, Math.max(1.0, T.million - T.addup), "power2.out");
      out(["#s3-pA", "#s3-hA"], T.wrong); inn("#s3-hB", T.wrong + 0.3);
      inn("#s3-c1", T.outp); inn("#s3-c2", T.five); inn("#s3-srcD", T.outp + 0.3);
      inn("#s3-bl", T.most - 0.4); wipe("#s3-bar", T.most, 0.9); inn(["#s3-ov", "#s3-ol"], T.most + 0.8);
    """
    return css, html, js, T


# ------------------------------------------------------------------ 4 caching
@scene(4)
def s4(c, dur):
    T = dict(start=c("the start"), reuse=c("reuse"), less=c("far less"), two=c("two dollars"), ten=c("ten cents"), twenty=c("twenty times"), same=c("so that same"),
             six=c("six dollars"), e85=c("eighty-five"), manus=c("manus"), fragile=c("fragile"),
             stamp=c("timestamp"), wipe=c("wipe"), full=c("full price"), seven=c("seven"))
    sq = "".join(f'<div class="sq" id="s4-q{i}" style="left:{round(200 + i * 30.4, 1)}px"></div>' for i in range(50))
    css = """
    .sq { position: absolute; top: 520px; width: 24px; height: 24px; border-radius: 4px; background: #4cc38a; }
    """
    html = f"""
      <h1 class="h" id="s4-hA">One switch: prompt caching.</h1>
      <h1 class="h hide" id="s4-hB">Caching is fragile.</h1>
      <div id="s4-pre">
        <div class="lbl hide" id="s4-pl" style="left:200px;top:330px">Each step’s prompt</div>
        <div class="bar" id="s4-pb" style="left:200px;top:372px;width:1300px">
          <div class="seg" style="left:0;width:1100px;background:#4cc38a">same start as last step</div>
          <div class="seg" style="left:1104px;width:196px;background:#ece8df">new</div></div>
        <div class="abs hide" id="s4-p1" style="left:200px;top:520px;font-size:44px;font-weight:700"><span class="green">reused</span>, not re-processed</div>
        <div class="abs hide" id="s4-p2" style="left:200px;top:590px;font-size:44px;font-weight:700">billed at a fraction of the price</div>
      </div>
      <div id="s4-pA">
        <div class="lbl hide" id="s4-l1" style="left:200px;top:330px">Claude Sonnet 5.5 · <b>input</b>, per million tokens</div>
        <div class="bar" id="s4-b1" style="left:200px;top:372px;width:1000px;background:#ece8df"></div>
        <div class="val hide" id="s4-v1" style="left:230px;top:399px">$2.00</div>
        <div class="lbl hide" id="s4-l2" style="left:200px;top:530px"><b>Cached</b> input</div>
        <div class="bar" id="s4-b2" style="left:200px;top:572px;width:50px;background:#4cc38a"></div>
        <div class="val green hide" id="s4-v2" style="left:230px;top:599px">$0.10</div>
        <div class="val green hide" id="s4-x20" style="left:480px;top:599px">20× cheaper</div>
      </div>
      <div id="s4-pB">
        <div class="lbl hide" id="s4-l3" style="left:200px;top:330px">The same 50-step task · <b>no caching</b></div>
        <div class="bar" id="s4-b3" style="left:200px;top:372px;width:1000px;background:#e5484d"></div>
        <div class="val red hide" id="s4-v3" style="left:230px;top:399px">$6.20</div>
        <div class="lbl hide" id="s4-l4" style="left:200px;top:530px"><b>With caching</b></div>
        <div class="bar" id="s4-b4" style="left:200px;top:572px;width:137px;background:#4cc38a"></div>
        <div class="val green hide" id="s4-v4" style="left:230px;top:599px">$0.85</div>
        <div class="dash" id="s4-d" style="left:335px;top:352px;height:360px"></div>
        <div class="lbl hide" id="s4-q" style="left:200px;top:760px;width:1520px;white-space:normal;font-size:34px;color:#ece8df">“The KV-cache hit rate is the single most important metric for a production-stage AI agent.” <span class="grey">— Manus, 2025</span></div>
      </div>
      <div id="s4-pC">
        <div class="lbl hide" id="s4-ql" style="left:200px;top:470px">Cache hits, step by step</div>
        <div id="s4-row" class="hide">{sq}</div>
        <div class="lbl red hide" id="s4-ts" style="left:200px;top:570px"><b class="red">+ timestamp at the top of the prompt</b></div>
        <div class="lbl red hide" id="s4-fp" style="left:200px;top:620px">every step after it: full price again</div>
        <div class="abs hide" id="s4-7" style="left:200px;top:760px;font-size:44px;font-weight:700">When it holds: $6.20 → $0.85 · <span class="green">7× smaller bill</span></div>
      </div>
      <div class="src hide" id="s4-src">Anthropic Claude price list, Dec 2026 · Manus, July 2025 · Our calculation (same 50-step task)</div>
    """
    js = """
      inn("#s4-pl", T.start - 0.2); wipe("#s4-pb", T.start, 0.9);
      inn("#s4-p1", T.reuse); inn("#s4-p2", T.less);
      out("#s4-pre", T.two - 0.6);
      inn(["#s4-l1", "#s4-v1"], T.two - 0.2); grower("#s4-b1", 1000, "#s4-v1").to(T.two, 1000, 0.8, "expo.out");
      inn("#s4-src", T.two);
      inn(["#s4-l2", "#s4-v2"], T.ten - 0.2); grower("#s4-b2", 50, "#s4-v2").to(T.ten, 50, 0.5, "expo.out");
      inn("#s4-x20", T.twenty);
      out("#s4-pA", T.six - 0.6);
      inn(["#s4-l3", "#s4-v3"], T.six - 0.3); grower("#s4-b3", 1000, "#s4-v3").to(T.six, 1000, 0.8, "expo.out");
      inn(["#s4-l4", "#s4-v4"], T.e85 - 0.3); grower("#s4-b4", 137, "#s4-v4").to(T.e85, 137, 0.5, "expo.out");
      drop("#s4-d", T.e85 + 0.4);
      inn("#s4-q", T.manus);
      out(["#s4-pB", "#s4-hA"], T.fragile); inn("#s4-hB", T.fragile + 0.3);
      inn(["#s4-ql", "#s4-row"], T.fragile + 0.4);
      inn("#s4-ts", T.stamp);
      tl.fromTo(Array.from({ length: 50 }, (_, i) => "#s4-q" + i), { backgroundColor: GREEN },
        { backgroundColor: RED, duration: 0.2, ease: "none", stagger: 0.03, immediateRender: false }, T.wipe);
      inn("#s4-fp", T.full);
      inn("#s4-7", T.seven);
    """
    return css, html, js, T


# ------------------------------------------------------------------ 5 reliability
@scene(5)
def s5(c, dur):
    T = dict(half=c("only half"), failure=c("failure"), eight=c("eight times"), n95=c("ninety-five"), s20=c("twenty-step"), third=c("third", edge="end"), s50=c("fifty steps"),
             bench=c("real benchmarks"), web=c("webarena"), fourteen=c("fourteen"), s78=c("seventy-eight"),
             cmu=c("carnegie"), sales=c("salesforce's"), f58=c("fifty-eight"), f35=c("thirty-five"),
             sierra=c("sierra"), s61=c("sixty-one"))
    T["thirty"] = c("thirty", after=T["cmu"])
    T["t25"] = c("twenty-five", after=T["s61"])
    dots1 = "".join(f'<div class="dot" id="s5-d{i}" style="left:{200 + i * 76}px;top:610px"></div>' for i in range(20))
    dots2 = "".join(f'<div class="dot sm" id="s5-e{i}" style="left:{200 + i * 50}px;top:700px"></div>' for i in range(30))
    rows = [("WebArena", "CMU · 2023 · best GPT-4 agent"), ("TheAgentCompany", "CMU et al. · 2025 · best agent"),
            ("CRMArena-Pro", "Salesforce · 2025 · top agents"), ("τ-bench", "Sierra · 2024 · GPT-4o, retail")]
    rh = ""
    for i, (name, rest) in enumerate(rows):
        y = 254 + i * 170
        rh += (f'<div class="lbl hide" id="s5-rl{i}" style="left:200px;top:{y}px"><b>{name}</b> · {rest}</div>'
               f'<div class="track hide" id="s5-tk{i}" style="top:{y + 40}px"></div>'
               f'<div class="bar" id="s5-rb{i}" style="left:200px;top:{y + 40}px;width:1000px;background:{"#ece8df" if i >= 2 else "#e5484d"}"></div>')
    css = """
    .dot { position: absolute; width: 44px; height: 44px; border-radius: 50%; background: #ece8df; }
    .dot.sm { width: 36px; height: 36px; }
    .track { position: absolute; left: 200px; width: 1000px; height: 110px; border-radius: 14px; background: #1d1e21; }
    .vs { position: absolute; font-size: 48px; font-weight: 900; white-space: nowrap; font-variant-numeric: tabular-nums; }
    .vs small { font-size: 30px; font-weight: 700; color: #77777b; margin-left: 10px; }
    """
    html = f"""
      <h1 class="h" id="s5-hA">Errors compound.</h1>
      <h1 class="h hide" id="s5-hB">What the benchmarks show</h1>
      <div id="s5-pre">
        <div class="lbl hide" id="s5-hl" style="left:200px;top:330px">The real bill</div>
        <div class="bar" id="s5-hb" style="left:200px;top:372px;width:1300px">
          <div class="seg" style="left:0;width:648px;background:#ece8df">tokens</div>
          <div class="seg" id="s5-hf" style="left:652px;width:648px;background:#e5484d">failure</div></div>
      </div>
      <div id="s5-pA">
        <div class="hero hide" id="s5-pct" style="left:200px;top:290px">100%</div>
        <div class="lbl hide" id="s5-pl" style="left:200px;top:470px;font-size:36px">chance the whole task is right · <b>each step 95% reliable</b></div>
        <div class="lbl hide" id="s5-r1" style="left:200px;top:560px">steps 1–20</div>
        {dots1}
        <div class="lbl hide" id="s5-r2" style="left:200px;top:752px">steps 21–50</div>
        {dots2}
        <div class="src hide" id="s5-srcA">Our calculation: 0.95 per step, independent steps (0.95²⁰ ≈ 36%, 0.95⁵⁰ ≈ 8%)</div>
      </div>
      <div id="s5-pB">
        {rh}
        <div class="vs hide" id="s5-v0" style="left:374px;top:323px">14.4%</div>
        <div class="dash" id="s5-hd" style="left:980px;top:280px;height:150px"></div>
        <div class="vs hide" id="s5-hv" style="left:1000px;top:323px">78.2%<small>humans</small></div>
        <div class="vs hide" id="s5-v1" style="left:533px;top:493px">30.3%<small>of office tasks finished</small></div>
        <div class="vs hide" id="s5-v2a" style="left:810px;top:663px">58%<small>one-shot</small></div>
        <div class="vs red hide" id="s5-v2b" style="left:580px;top:663px">35%<small>multi-turn</small></div>
        <div class="vs hide" id="s5-v3a" style="left:840px;top:833px">61%<small>one try</small></div>
        <div class="vs red hide" id="s5-v3b" style="left:480px;top:833px">25%<small>8 tries in a row</small></div>
        <div id="s5-8" class="hide">{"".join(f'<div class="dot sm" style="left:{1240 + i * 52}px;top:841px;background:#77777b"></div>' for i in range(8))}</div>
        <div class="src hide" id="s5-srcB">Zhou et al. 2023 · Xu et al. 2025 · Salesforce AI Research 2025 · Yao et al. (Sierra) 2024</div>
      </div>
    """
    js = """
      inn("#s5-hl", T.half - 0.2);
      tl.fromTo("#s5-hb", { clipPath: "inset(0 100% 0 0 round 14px)" }, { clipPath: "inset(0 50% 0 0 round 14px)", duration: 0.6, ease: "expo.out" }, T.half);
      tl.fromTo("#s5-hb", { clipPath: "inset(0 50% 0 0 round 14px)" }, { clipPath: "inset(0 0% 0 0 round 14px)", duration: 0.6, ease: "expo.out", immediateRender: false }, T.failure);
      out("#s5-pre", T.n95 - 0.5);
      const pct = document.getElementById("s5-pct");
      const P = val(100, (v) => pct.textContent = Math.round(v) + "%");
      inn(["#s5-pct", "#s5-pl", "#s5-r1"], T.n95); inn(Array.from({ length: 20 }, (_, i) => "#s5-d" + i), T.n95, 0.02);
      inn("#s5-srcA", T.n95 + 0.3);
      const d1 = Math.max(1.0, T.third - T.s20);
      P.to(T.s20, 36, d1, "power1.inOut");
      tl.fromTo(Array.from({ length: 20 }, (_, i) => "#s5-d" + i), { backgroundColor: INK },
        { backgroundColor: RED, duration: 0.15, ease: "none", stagger: d1 / 20, immediateRender: false }, T.s20);
      tint("#s5-pct", T.s20 + d1 * 0.5, INK, RED, 0.4);
      inn("#s5-r2", T.s50); inn(Array.from({ length: 30 }, (_, i) => "#s5-e" + i), T.s50, 0.025);
      tl.fromTo(Array.from({ length: 30 }, (_, i) => "#s5-e" + i), { backgroundColor: INK },
        { backgroundColor: RED, duration: 0.15, ease: "none", stagger: 0.03, immediateRender: false }, T.s50 + 0.2);
      P.to(T.s50 + 0.2, 8, 1.0, "power1.inOut");
      out(["#s5-pA", "#s5-hA"], T.bench); inn("#s5-hB", T.bench + 0.3); inn("#s5-srcB", T.bench + 0.4);
      // Row 0 WebArena
      inn(["#s5-rl0", "#s5-tk0"], T.web); grower("#s5-rb0", 1000).to(T.fourteen, 144, 0.6, "expo.out");
      inn("#s5-v0", T.fourteen + 0.3);
      drop("#s5-hd", T.s78); inn("#s5-hv", T.s78 + 0.1);
      // Row 1 TheAgentCompany
      inn(["#s5-rl1", "#s5-tk1"], T.cmu); grower("#s5-rb1", 1000).to(T.thirty, 303, 0.6, "expo.out"); inn("#s5-v1", T.thirty + 0.3);
      // Row 2 CRMArena-Pro: 58% -> 35%
      inn(["#s5-rl2", "#s5-tk2"], T.sales);
      const r2 = grower("#s5-rb2", 1000); r2.to(T.f58, 580, 0.6, "expo.out"); inn("#s5-v2a", T.f58 + 0.3);
      out("#s5-v2a", T.f35 - 0.1); r2.to(T.f35, 350, 0.6, "power2.inOut");
      tl.fromTo("#s5-rb2", { backgroundColor: INK }, { backgroundColor: RED, duration: 0.4, ease: "none", immediateRender: false }, T.f35);
      inn("#s5-v2b", T.f35 + 0.5);
      // Row 3 tau-bench: 61% one try -> 25% eight in a row
      inn(["#s5-rl3", "#s5-tk3"], T.sierra);
      const r3 = grower("#s5-rb3", 1000); r3.to(T.s61, 610, 0.6, "expo.out"); inn("#s5-v3a", T.s61 + 0.3);
      out("#s5-v3a", T.t25 - 0.1); r3.to(T.t25, 250, 0.6, "power2.inOut");
      tl.fromTo("#s5-rb3", { backgroundColor: INK }, { backgroundColor: RED, duration: 0.4, ease: "none", immediateRender: false }, T.t25);
      inn("#s5-v3b", T.t25 + 0.5);
      inn("#s5-8", T.eight); out("#s5-8", T.t25 + 0.2);
    """
    return css, html, js, T


# ------------------------------------------------------------------ 6 cost per success
@scene(6)
def s6(c, dur):
    T = dict(failed=c("failed"), three=c("three attempts"), success=c("success", edge="end"),
             thirteen=c("thirteen"), demo=c("demo"))
    T["say"] = c.words_of("The demo shows one pass. Your bill shows every attempt.", after=T["demo"] - 0.6)
    html = f"""
      <h1 class="h" id="s6-hA">Cost per success, not per try.</h1>
      <h1 class="h" id="s6-hB" style="width:1520px">{words_html("The demo shows one pass. Your bill shows every attempt.", "w hide", red=(9,))}</h1>
      <div class="lbl hide" id="s6-l1" style="left:200px;top:340px"><b>One attempt</b></div>
      <div class="bar" id="s6-b1" style="left:200px;top:382px;width:380px">
        <div class="seg" style="left:0;width:380px;background:#ece8df;border-radius:14px">attempt</div></div>
      <div class="val hide" id="s6-v1" style="left:610px;top:409px">$4.20</div>
      <div class="dash" id="s6-d" style="left:578px;top:362px;height:400px"></div>
      <div class="lbl hide" id="s6-l2" style="left:200px;top:570px"><b>Attempts per finished task</b> · at 30.3% success ≈ 3.3</div>
      <div class="bar" id="s6-b2" style="left:200px;top:612px;width:1254px">
        <div class="seg" style="left:0;width:376px;background:#ece8df">attempt 1</div>
        <div class="seg" style="left:380px;width:376px;background:#e5484d">retry</div>
        <div class="seg" style="left:760px;width:376px;background:#e5484d">retry</div>
        <div class="seg" style="left:1140px;width:114px;background:#e5484d"></div></div>
      <div class="val red hide" id="s6-v2" style="left:230px;top:639px">$0.00</div>
      <div class="src hide" id="s6-src">TheAgentCompany (Xu et al., CMU, 2025): $4.20 per task, 30.3% success · Our calculation: $4.20 ÷ 0.303</div>
    """
    js = """
      inn("#s6-l1", T.failed - 0.3); wipe("#s6-b1", T.failed); inn("#s6-v1", T.failed + 0.4); drop("#s6-d", T.failed + 0.6);
      inn("#s6-src", T.failed + 0.5);
      inn(["#s6-l2", "#s6-v2"], T.three - 0.2);
      const g = grower("#s6-b2", 1254, "#s6-v2", usd2, 13.86 / 1254);
      g.to(T.three, 1140, Math.max(1.2, T.success - T.three), "power2.inOut");
      g.to(T.thirteen, 1254, 0.8, "power2.out");
      out("#s6-hA", T.demo - 0.5); say("#s6-hB .w", T.say);
    """
    css = "#s6-hB { top: 150px; }"
    return css, html, js, T


# ------------------------------------------------------------------ 7/8 scale math + beyond tokens
K = 1300 / 320000          # px per dollar on the shared chart


def chart_html(p, static=False):
    a, b, cc = round(42000 * K, 1), round(138614 * K, 1), round(161100 * K, 1)
    full_b = round(315842 * K, 1)
    hide = "" if static else " hide"
    return f"""
      <div id="{p}-chart">
        <div class="lbl{hide}" id="{p}-la" style="left:200px;top:290px"><b>Budgeted at the demo price</b> · 10,000 × $4.20</div>
        <div class="bar" id="{p}-ba" style="left:200px;top:330px;width:{a}px;background:#ece8df"></div>
        <div class="val{hide}" id="{p}-va" style="left:230px;top:357px">$42,000</div>
        <div class="lbl{hide}" id="{p}-lb" style="left:200px;top:470px"><b>Actual token bill</b> · ≈33,000 attempts</div>
        <div class="lbl hide" id="{p}-lb2" style="left:200px;top:470px"><b>Token bill + human review</b> · 2 min per attempt</div>
        <div class="lbl hide" id="{p}-lb5" style="left:200px;top:470px"><b>Token bill + human review</b> · 5 min per attempt</div>
        <div class="bar" id="{p}-bb" style="left:200px;top:510px;width:{full_b}px">
          <div class="seg" style="left:0;width:{b}px;background:#e5484d">tokens</div>
          <div class="seg" style="left:{b + 4}px;width:{round(full_b - b - 4, 1)}px;background:#77777b">human review</div></div>
        <div class="val red{hide}" id="{p}-vb" style="left:230px;top:537px">$0</div>
        <div class="lbl{hide}" id="{p}-lc" style="left:200px;top:650px"><b>Assumed savings</b></div>
        <div class="bar" id="{p}-bc" style="left:200px;top:690px;width:{cc}px;background:#4cc38a"></div>
        <div class="val green{hide}" id="{p}-vc" style="left:230px;top:717px">$0</div>
        <div class="dash" id="{p}-d" style="left:{round(200 + cc - 1.5, 1)}px;top:505px;height:310px{';clip-path:inset(0 0 0% 0)' if static else ''}"></div>
      </div>"""


def money_fmt():
    return "(v) => '$' + (Math.round(v / 100) * 100).toLocaleString('en-US')"


@scene(7)
def s7(c, dur):
    T = dict(tenk=c("ten thousand"), pay=c("sixty-four"), fifteen=c("fifteen"), budget=c("budget"), f42=c("forty-two"), finish=c("but to finish"), t33=c("thirty-three"),
             t139=c("thirty-nine", edge="end"), sav=c("savings side"), s16=c("sixteen dollars"),
             s161=c("sixty-one", edge="end"), s60=c("sixty percent"), s17=c("seventeen"),
             s70=c("seventy thousand", edge="end"), back=c("at thirty percent"))
    html = f"""
      <h1 class="h" id="s7-h">10,000 tasks a month</h1>
      {chart_html("s7")}
      <div class="abs" id="s7-math" style="left:200px;top:838px;font-size:36px;font-weight:700">
        <span class="w hide" id="s7-m1">$64.44 an hour</span> <span class="w hide" id="s7-m2">× 15 minutes</span> <span class="w green hide" id="s7-m3">≈ $16.11 saved per task</span></div>
      <div class="abs hide" id="s7-tag" style="left:1250px;top:538px;font-size:40px;font-weight:700">if success were <span class="green">60%</span></div>
      <div class="src hide" id="s7-src" style="top:905px;line-height:1.2">Our calculation · assumed: 10,000 tasks/month, 15 min saved per task · Pay: BLS, May 2025 (software developers, QA &amp; testers, $64.44/hr) · $4.20/attempt: TheAgentCompany 2025</div>
    """
    js = f"""
      const M = {money_fmt()}, PX = 1 / {K};
      inn("#s7-m1", T.pay); inn("#s7-m2", T.fifteen); inn("#s7-m3", T.s16);
      inn(["#s7-la", "#s7-va"], T.budget); grower("#s7-ba", {round(42000 * K, 1)}, "#s7-va").to(T.f42 - 0.2, {round(42000 * K, 1)}, 0.6, "expo.out");
      inn("#s7-src", T.budget + 0.3);
      inn(["#s7-lb", "#s7-vb"], T.finish);
      const B = grower("#s7-bb", {round(315842 * K, 1)}, "#s7-vb", M, PX);
      B.to(T.t33, {round(138614 * K, 1)}, Math.max(1.0, T.t139 - T.t33), "power2.inOut");
      inn(["#s7-lc", "#s7-vc"], T.sav);
      grower("#s7-bc", {round(161100 * K, 1)}, "#s7-vc", M, PX).to(T.s16, {round(161100 * K, 1)}, Math.max(1.0, T.s161 - T.s16), "power2.inOut");
      drop("#s7-d", T.s161);
      inn("#s7-tag", T.s60); B.to(T.s17, {round(70000 * K, 1)}, Math.max(0.8, T.s70 - T.s17), "power2.inOut");
      out("#s7-tag", T.back); B.to(T.back, {round(138614 * K, 1)}, 0.7, "power2.inOut");
    """
    return "", html, js, T


@scene(8)
def s8(c, dur):
    T = dict(catch=c("catch"), check=c("check the output"), forty=c("forty"), two=c("two minutes"), s71=c("seventy-one"), t210=c("two hundred and ten", edge="end"),
             five=c("five minutes"), s316=c("sixteen thousand", edge="end"), double=c("double"),
             more=c("there's more"), evals=c("evals"), mon=c("monitoring"), call=c("call"), upd=c("updated"),
             none=c("none"))
    T["say"] = c.words_of("None of that is a token. All of it is cost.", after=T["none"] - 0.01)
    nodes = [("Evals", "test suite for every change"), ("Monitoring", "is it still working?"),
             ("On-call", "someone when it breaks"), ("Re-tuning", "after every model update")]
    nh = ""
    for i, (a, b) in enumerate(nodes):
        x = 200 + i * 390
        nh += (f'<div class="node hide" id="s8-n{i}" style="left:{x}px;top:470px;width:340px">{a}</div>'
               f'<div class="lbl hide" id="s8-m{i}" style="left:{x}px;top:566px;width:340px;text-align:center;white-space:normal">{b}</div>')
    arrows = "".join(f'<path class="hide" id="s8-a{i + 1}" d="M{200 + i * 390 + 344} 508 H{200 + (i + 1) * 390 - 4}"/>' for i in range(3))
    html = f"""
      <h1 class="h" id="s8-hA">What the invoice leaves out</h1>
      <h1 class="h" id="s8-hB">{words_html("None of that is a token. All of it is cost.", "w hide", red=(9, 10))}</h1>
      {chart_html("s8", static=True)}
      <div class="abs hide" id="s8-c1" style="left:1100px;top:296px;font-size:36px;font-weight:700">Someone has to catch the failures</div>
      <div class="abs hide" id="s8-c2" style="left:1100px;top:346px;font-size:36px;font-weight:700" ><span class="grey">→</span> a person checks every output</div>
      <div class="abs hide" id="s8-fail" style="left:1100px;top:466px;font-size:36px;font-weight:700" ><span class="red">agents fail ≈ 40–70% of attempts</span></div>
      <div class="abs hide" id="s8-2x" style="left:1100px;top:720px;font-size:44px;font-weight:900;color:#e5484d">≈ 2× the savings</div>
      <div id="s8-flow" class="hide">
        <svg class="gsvg" viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:1920px;height:1080px">
          <g stroke="#55565b" stroke-width="3" fill="none">{arrows}</g></svg>
        {nh}
        <div class="abs hide" id="s8-not" style="left:200px;top:700px;font-size:44px;font-weight:700">None of it is on the API invoice.</div>
      </div>
      <div class="src" id="s8-src" style="top:905px;line-height:1.2">Failure rates: TheAgentCompany 2025, CRMArena-Pro 2025, τ-bench 2024 · Our calculation: review minutes × 33,003 attempts × $64.44/hr (BLS, May 2025)</div>
    """
    js = f"""
      const M = {money_fmt()}, PX = 1 / {K};
      // Chart arrives already drawn (continuous with scene 7)
      grower("#s8-ba", {round(42000 * K, 1)}, "#s8-va").to(0, {round(42000 * K, 1)}, 0.01);
      grower("#s8-bc", {round(161100 * K, 1)}, "#s8-vc", M, PX).to(0, {round(161100 * K, 1)}, 0.01);
      const B = grower("#s8-bb", {round(315842 * K, 1)}, "#s8-vb", M, PX);
      B.to(0, {round(138614 * K, 1)}, 0.01);
      fade(["#s8-la", "#s8-ba", "#s8-va"], 0.4, 0.3, 0.5);
      inn("#s8-c1", T.catch); inn("#s8-fail", T.forty); inn("#s8-c2", T.check);
      out("#s8-lb", T.two); inn("#s8-lb2", T.two + 0.2);
      B.to(T.s71, {round(209505 * K, 1)}, Math.max(1.2, T.t210 - T.s71), "power2.inOut");
      out("#s8-lb2", T.five); inn("#s8-lb5", T.five + 0.2);
      B.to(T.five + 0.3, {round(315842 * K, 1)}, Math.max(1.2, T.s316 - T.five - 0.3), "power2.inOut");
      inn("#s8-2x", T.double);
      out(["#s8-chart", "#s8-fail", "#s8-2x", "#s8-src", "#s8-lb5", "#s8-c1", "#s8-c2"], T.more);
      inn("#s8-flow", T.more + 0.2);
      inn(["#s8-n0", "#s8-m0"], T.evals); light("#s8-n0", T.evals, INK);
      inn(["#s8-n1", "#s8-m1", "#s8-a1"], T.mon); light("#s8-n1", T.mon, INK);
      inn(["#s8-n2", "#s8-m2", "#s8-a2"], T.call); light("#s8-n2", T.call, INK);
      inn(["#s8-n3", "#s8-m3", "#s8-a3"], T.upd); light("#s8-n3", T.upd, INK);
      inn("#s8-not", T.none - 0.1);
      out("#s8-hA", T.none - 0.45); say("#s8-hB .w", T.say);
    """
    css = ".gsvg { position: absolute; inset: 0; }"
    return css, html, js, T


# ------------------------------------------------------------------ 9 METR
@scene(9)
def s9(c, dur):
    T = dict(metr=c("metr"), exp=c("expected"), t24=c("twenty-four"), real=c("reality"), n19=c("nineteen"),
             after=c("afterwards"))
    T["t20"] = c("twenty", after=T["n19"])
    T["say"] = c.words_of("If the people using the tools can't feel the cost, it won't show up in the budget either.", after=T["t20"])
    css = """
    .arrow { position: absolute; height: 28px; border-radius: 14px; }
    .rl { position: absolute; left: 200px; font-size: 36px; font-weight: 700; }
    .av { position: absolute; font-size: 44px; font-weight: 900; white-space: nowrap; }
    """
    html = f"""
      <h1 class="h" id="s9-h">We don’t feel the cost.</h1>
      <h1 class="h" id="s9-hB" style="font-size:56px">{words_html("If the people using the tools can’t feel the cost, it won’t show up in the budget either.", "w hide", red=(9,))}</h1>
      <div class="lbl hide" id="s9-m" style="left:200px;top:262px"><b>METR</b> · randomized trial · 2025 · experienced open-source developers</div>
      <div class="dash" id="s9-z" style="left:1059px;top:350px;height:480px"></div>
      <div class="lbl hide" id="s9-zl" style="left:990px;top:842px">no change</div>
      <div class="rl hide" id="s9-r1" style="top:400px">Expected</div>
      <div class="arrow" id="s9-a1" style="left:580px;top:456px;width:480px;background:#4cc38a;clip-path:inset(0 0 0 100% round 14px)"></div>
      <div class="av green hide" id="s9-v1" style="left:580px;top:392px">24% faster</div>
      <div class="rl hide" id="s9-r2" style="top:560px">Measured</div>
      <div class="arrow" id="s9-a2" style="left:1060px;top:616px;width:380px;background:#e5484d;clip-path:inset(0 100% 0 0 round 14px)"></div>
      <div class="av red hide" id="s9-v2" style="left:1460px;top:604px">19% slower</div>
      <div class="rl hide" id="s9-r3" style="top:720px">Felt afterwards</div>
      <div class="arrow" id="s9-a3" style="left:660px;top:776px;width:400px;border:3px dashed #4cc38a;clip-path:inset(0 0 0 100% round 14px)"></div>
      <div class="av green hide" id="s9-v3" style="left:660px;top:712px">20% faster</div>
      <div class="src hide" id="s9-src">METR randomized controlled trial, July 2025 · 16 developers, 246 tasks, early-2025 AI tools, large familiar codebases</div>
    """
    js = """
      inn("#s9-m", T.metr); inn("#s9-src", T.metr + 0.3); drop("#s9-z", T.metr + 0.3); inn("#s9-zl", T.metr + 0.5);
      const left = (sel, t) => tl.fromTo(sel, { clipPath: "inset(0 0 0 100% round 14px)" },
        { clipPath: "inset(0 0 0 0% round 14px)", duration: 0.7, ease: "expo.out" }, t);
      inn("#s9-r1", T.exp); left("#s9-a1", T.t24); inn("#s9-v1", T.t24 + 0.3);
      inn("#s9-r2", T.real); wipe("#s9-a2", T.n19, 0.7); inn("#s9-v2", T.n19 + 0.3);
      inn("#s9-r3", T.after); left("#s9-a3", T.t20); inn("#s9-v3", T.t20 + 0.3);
      out(["#s9-h", "#s9-m"], T.say[0] - 0.45); say("#s9-hB .w", T.say);
    """
    return css, html, js, T


# ------------------------------------------------------------------ 10 Gartner
@scene(10)
def s10(c, dur):
    T = dict(forty=c("forty"), agentic=c("agentic"), canc=c("cancelled"), esc=c("escalating"),
             unc=c("unclear"), weak=c("weak"))
    blocks = ""
    for i in range(10):
        x, y = 1040 + (i % 5) * 152, 330 + (i // 5) * 152
        blocks += f'<div class="node hide" id="s10-k{i}" style="left:{x}px;top:{y}px;width:120px;height:120px"></div>'
    html = f"""
      <h1 class="h" id="s10-h">Companies are seeing the bill.</h1>
      <div class="hero red hide" id="s10-hero" style="left:200px;top:320px">40%+</div>
      <div class="abs hide" id="s10-cap" style="left:200px;top:510px;width:760px;font-size:40px;font-weight:700;line-height:1.25">of agentic AI projects cancelled by the end of 2027 <span class="grey" style="font-weight:400">(forecast)</span></div>
      {blocks}
      <div class="lbl hide" id="s10-kl" style="left:1040px;top:630px">each block = 10% of projects</div>
      <div class="abs hide" id="s10-r1" style="left:200px;top:700px;font-size:44px;font-weight:700;color:#e5484d">Escalating costs</div>
      <div class="abs hide" id="s10-r2" style="left:200px;top:762px;font-size:44px;font-weight:700">Unclear business value</div>
      <div class="abs hide" id="s10-r3" style="left:200px;top:824px;font-size:44px;font-weight:700">Weak risk controls</div>
      <div class="src hide" id="s10-src">Gartner press release, 25 June 2025 (forecast)</div>
    """
    js = """
      inn(Array.from({ length: 10 }, (_, i) => "#s10-k" + i), T.agentic - 0.3, 0.04); inn("#s10-kl", T.agentic);
      inn("#s10-hero", T.forty); inn("#s10-src", T.forty + 0.3);
      ["#s10-k1", "#s10-k3", "#s10-k6", "#s10-k8"].forEach((s, i) => light(s, T.canc + i * 0.08, RED));
      inn("#s10-cap", T.canc);
      inn("#s10-r1", T.esc); inn("#s10-r2", T.unc); inn("#s10-r3", T.weak);
    """
    return "", html, js, T


# ------------------------------------------------------------------ 11 payoff + close
@scene(11)
def s11(c, dur):
    T = dict(one=c("one"), two=c("two"), three=c("three"), four=c("four", n=2), anth=c("anthropic"),
             e83=c("eighty-three"), six=c("six dollars"), fail=c("every failure"), final=c("agents bill"))
    T["say"] = c.words_of("Agents bill per attempt, not per answer.", after=T["final"] - 0.01)
    T["next"] = round(c.last_end + 1.2, 3)
    T["tag"] = c.words_of("They're a tool with a very specific price tag.")
    T.update(sales=c("salesforce's"), math=c("math"))
    nodes = [("High-value task", "worth far more than the tokens (Anthropic, 2025)"),
             ("Narrow workflow", "83%+ on step-by-step workflows (Salesforce, 2025)"),
             ("Caching built in", "$6.20 → $0.85 on our example task"),
             ("Automatic check", "catches failures before a person has to")]
    nh, keys = "", ["one", "two", "three", "four"]
    for i, (a, b) in enumerate(nodes):
        x = 200 + i * 390
        nh += (f'<div class="node hide" id="s11-n{i}" style="left:{x}px;top:420px;width:340px">{a}</div>'
               f'<div class="lbl hide" id="s11-m{i}" style="left:{x}px;top:526px;width:340px;text-align:center;white-space:normal;line-height:1.3">{b}</div>')
    arrows = "".join(f'<path class="hide" id="s11-a{i + 1}" d="M{200 + i * 390 + 344} 458 H{200 + (i + 1) * 390 - 4}"/>' for i in range(3))
    html = f"""
      <h1 class="h" id="s11-h">When agents pay off</h1>
      <div class="abs" id="s11-tag" style="left:200px;top:262px;font-size:44px;font-weight:700">{words_html("They’re a tool with a very specific price tag.", "w hide")}</div>
      <div class="abs hide" id="s11-math" style="left:200px;top:700px;font-size:44px;font-weight:700"><span class="green">Get those right</span>, and the math can work.</div>
      <div id="s11-flow">
        <svg viewBox="0 0 1920 1080" style="position:absolute;inset:0;width:1920px;height:1080px">
          <g stroke="#55565b" stroke-width="3" fill="none">{arrows}</g></svg>
        {nh}
        <div class="src hide" id="s11-src">Anthropic Engineering 2025 · CRMArena-Pro, Salesforce AI Research 2025 · Our calculation</div>
      </div>
      <div class="abs" id="s11-fin" style="left:200px;top:430px;width:1560px;font-size:96px;font-weight:900;letter-spacing:-0.02em;line-height:1.05">{words_html("Agents bill per attempt, not per answer.", "w hide", red=(3,)).replace('</span> <span class="w hide">not', '</span><br><span class="w hide">not')}</div>
      <div class="lbl hide" id="s11-next" style="left:200px;top:700px;font-size:36px">Next: <b>Who’s actually paying for all these tokens?</b></div>
    """
    js = """
      [T.one, T.two, T.three, T.four].forEach((t, i) => { inn(i ? ["#s11-n" + i, "#s11-a" + i] : "#s11-n0", t); light("#s11-n" + i, t + 0.1, GREEN); });
      inn("#s11-src", T.one + 0.3);
      say("#s11-tag .w", T.tag);
      inn("#s11-m0", T.anth); inn("#s11-m1", T.sales); tint("#s11-m1", T.e83, GREY, INK); inn("#s11-math", T.math - 0.3); inn("#s11-m2", T.six); inn("#s11-m3", T.fail);
      out(["#s11-flow", "#s11-h", "#s11-tag", "#s11-math"], T.final - 0.45);
      say("#s11-fin .w", T.say);
      inn("#s11-next", T.next);
    """
    return "", html, js, T


# ------------------------------------------------------------------ write files
def main():
    hosts = []
    for n, fn in SCENES:
        c, dur = ctx(n)
        css, html, js, T = fn(c, dur)
        if n > 1:  # scene 1 holds its headline on frame 0 (thumbnail); later scenes blur theirs in
            m = re.search(r'<h1 class="h" id="([^"]+)"', html)
            html = html.replace(m.group(0), f'<h1 class="h hide" id="{m.group(1)}"', 1)
            js = f'      inn("#{m.group(1)}", 0.15, 0);\n' + js
        exit_at = None if n == 11 else round(dur - 0.3, 3)
        exit_sel = "#s7-h, #s7-src" if n == 7 else None       # 7 → 8 is a continuous chart
        if n == 7:
            T["_note"] = "chart continues into s8"
        open(f"compositions/s{n}.html", "w").write(scene_file(f"s{n}", css, html, js, T, exit_at, exit_sel))
        hosts.append(f"""      <div
        id="s{n}"
        class="clip"
        data-composition-id="s{n}"
        data-composition-src="compositions/s{n}.html"
        data-start="{starts[n - 1]}"
        data-duration="{round(ends[n - 1] - starts[n - 1], 3)}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>""")
    tpl = open("index.template.txt").read()
    open("index.html", "w").write(tpl.replace("__DURATION__", str(total)).replace("__SCENES__", "\n".join(hosts)))
    print(f"{len(SCENES)} scenes, total {total}s ({total / 60:.2f} min)")
    for n, _ in SCENES:
        print(f"  s{n}: {starts[n - 1]:7.2f} → {ends[n - 1]:7.2f}")


if __name__ == "__main__":
    main()
