#!/usr/bin/env python3
"""Build one study-guide page per unit (Easy Study Summary look + interactive practice + read-along markup).

Copy this folder into the course's guide folder, fill course.json, write one module per unit (see wk01.py).

    python3 build.py 9          # wk09.py -> local preview ./wk09/index.html
    python3 build.py 9 y3f      # the same page into the site repo (course.json "site_out"), plus img/
    python3 build.py wk01_05    # any module name; a module may set slug= and label= (a combined "Weeks 1-5" page)

Read-along: narrated elements carry class "say" + data-say (speech.py turns math and units into words; speech_fix.json
overrides single lines). A y3f rebuild drops the player: re-run the read-along publish printed at the end of the build.

Automated checks on every build:
- Every past-exam question for the week is placed exactly once (no missing, no duplicates).
- Every numeric worked example and question key with a `check` lambda is recomputed in Python.
- Every formula is pre-rendered with static KaTeX 0.19 (throwOnError: true).
- Refuses any → or ↔ arrows in text, any 'flooki' label, any raw markdown, or broken anchors.
"""
import html, json, pathlib, random, re, subprocess, sys, importlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
COURSE = json.loads((HERE / "course.json").read_text())   # course code, bank file pattern, output paths, constants

KATEX = pathlib.Path.home() / ".cache/y3f-katex-0.19/node_modules/katex"
NODE = r"""
const katex = require(process.argv[1]);
const items = JSON.parse(require('fs').readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(items.map(([t, d]) => katex.renderToString(t, {displayMode: d, throwOnError: true, strict: 'ignore'}))));
"""
PAT = re.compile(r"\\\[(.+?)\\\]|\\\((.+?)\\\)", re.S)
TF = ["True", "False"]
LET = "ABCD"

esc = lambda s: html.escape(s, quote=False)


def md(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(s))
    s = re.sub(r"`([^`\n]+?)`", r"<code>\1</code>", s)
    return re.sub(r"\*([^*\n]+?)\*", r"<em>\1</em>", s)


# ---------- read-along: every narrated element gets class "say", data-say (words only) and data-role ----------
# Narrated: headings, plain words, captions, formulas, symbol/table rows, rules, notes, worked examples, cheat sheet.
# Silent: the intro note, contents, badges, pictures without captions, every practice set, the drill, the formula drawer.
import speech

SAY_ERRS = []


def say(frag, role="body", prefix="", where="", tex=False):   # role None: the tag decides (h1 title, h2 heading, h3 subheading)
    """data-say / data-role for one narrated element. frag is the on-screen HTML, math still written as \\( \\)."""
    said = prefix + (speech.tex_say(frag) if tex else speech.say_html(frag))
    said = speech.FIX.get(said, said)
    if speech.bad(said) or not re.search(r"[A-Za-z]", said):
        SAY_ERRS.append(f"{where}: cannot be spoken {speech.bad(said)}: {said[:120]!r}")
    return f' data-say="{html.escape(said, quote=True)}"' + (f' data-role="{role}"' if role else "")


def row_say(cells, where):
    """A table row read as shown: first cell, then the rest ("Joule (J): The SI unit of heat.")."""
    cells = [c for c in cells if re.sub(r"<[^>]+>", "", c).strip()]
    frag = cells[0] + ": " + ". ".join(cells[1:]) if len(cells) > 1 else cells[0]
    return say(frag + ".", where=where)


def verify_week(wk):
    errs = []
    recomp = 0
    seen_sources = []
    seen_stems = []

    expected_sources = set()
    if not wk.get("curated"):
        bank_file = (HERE / COURSE["bank"].format(num=wk["num"])).resolve() if COURSE.get("bank") else None
        if bank_file and bank_file.exists():
            bdata = json.loads(bank_file.read_text())
            for q in bdata["questions"]:
                expected_sources.add(q["source"])

    for c in wk["cards"]:
        cid = c["id"]
        if not c.get("story"):
            errs.append(f"{cid}: missing plain-words story/paragraphs")
        if not c.get("worked"):
            errs.append(f"{cid}: missing worked example")
        for w in c["worked"]:
            if "check" in w:
                recomp += 1
                if w["check"]() is not True:
                    errs.append(f"{cid}: worked check failed: {w['ask'][:60]}")
        if not 2 <= len(c["tries"]) <= 5:
            errs.append(f"{cid}: {len(c['tries'])} tries (want 2-5)")
        for q in c["tries"]:
            errs += check_q(cid, q)
            if "check" in q:
                recomp += 1
            if q.get("bank_source"):
                seen_sources.append(q["bank_source"])
            seen_stems.append(q["stem"])

    card_ids = {c["id"] for c in wk["cards"]}
    terms = []
    for cid, items in wk.get("definitions") or []:          # Definitions: one box per card, at its end before Practice
        if cid not in card_ids:
            errs.append(f"definitions: unknown card id {cid!r}")
        if not items:
            errs.append(f"definitions: empty group {cid!r}")
        for t, m in items:
            if not t.strip() or not m.strip():
                errs.append(f"definitions: empty term or meaning in {cid!r}")
            terms.append(t.lower())
    gids = [cid for cid, _ in wk.get("definitions") or []]
    if len(gids) != len(set(gids)):
        errs.append(f"definitions: a card has two groups: {sorted({g for g in gids if gids.count(g) > 1})}")
    if len(terms) != len(set(terms)):
        errs.append(f"definitions: term listed twice: {sorted({t for t in terms if terms.count(t) > 1})}")

    for d in wk["drill"]:
        if not 0 <= d["ans"] < len(d["f"]) or len(set(d["f"])) != len(d["f"]):
            errs.append(f"drill bad options: {d['stem'][:60]}")
        for k in d["f"]:
            if k not in wk["F"]:
                errs.append(f"drill key {k!r} not in F")

    for q in wk["full_practice"]:
        errs += check_q("full_practice", q)
        if "check" in q:
            recomp += 1
        if q.get("bank_source"):
            seen_sources.append(q["bank_source"])
        seen_stems.append(q["stem"])

    for q in tf_questions(wk):
        errs += check_q("true-false", q)
        seen_stems.append(q["stem"])

    for s in sorted({x for x in seen_sources if seen_sources.count(x) > 1}):
        errs.append(f"Past-exam question used twice: {s}")
    for s in sorted({x for x in seen_stems if seen_stems.count(x) > 1}):
        errs.append(f"Question stem used twice: {s[:60]}")

    if expected_sources:
        missing = sorted(expected_sources - set(seen_sources))
        extra = sorted(set(seen_sources) - expected_sources)
        if missing:
            errs.append(f"Missing past-exam questions ({len(missing)}): {missing}")
        if extra:
            errs.append(f"Unknown bank sources: {extra}")

    if errs:
        raise SystemExit("VERIFY FAILED:\n  " + "\n  ".join(errs))

    total_qs = sum(len(c["tries"]) for c in wk["cards"]) + len(wk["drill"]) + len(wk["full_practice"])
    lbl = wk.get("label") or f"Week {wk['num']:02d}"
    bank_msg = f"{len(seen_sources)}/{len(expected_sources)} past-exam Qs" if expected_sources else f"{len(seen_sources)} curated past-exam Qs"
    print(f"{lbl}: {len(wk['cards'])} topics, {total_qs} interactive Qs "
          f"({bank_msg}, 0 dupes), {recomp} numeric checks passed")


def tf_questions(wk):
    # end-of-week true/false check: (topic, statement, True/False, why) in topic order
    return [dict(stem=s, opts=TF, ans=0 if v else 1, why=w, src=topic) for topic, s, v, w in wk.get("tf") or []]


def check_q(where, q):
    e = []
    if not 0 <= q["ans"] < len(q["opts"]):
        e.append(f"{where}: ans out of range: {q['stem'][:50]}")
    if len(set(q["opts"])) != len(q["opts"]):
        e.append(f"{where}: duplicate options: {q['stem'][:50]}")
    if not q.get("why"):
        e.append(f"{where}: missing explanation: {q['stem'][:50]}")
    if "check" in q and q["check"]() is not True:
        e.append(f"{where}: check() failed: {q['stem'][:50]}")
    return e


def render_katex(src):
    i = src.index("<body")
    head, body = src[:i], src[i:]
    body = re.sub(r"(\\\((?:(?!\\\)).)+?\\\))([.,;:])", r'<span class="nw">\1\2</span>', body, flags=re.S)
    found = [(m.group(1) if m.group(1) is not None else m.group(2), m.group(1) is not None) for m in PAT.finditer(body)]
    tex = [(t.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"), d) for t, d in found]
    # v_{\max}: KaTeX's MathML for \max in a subscript is invalid (Firefox logs an error); upright "max" looks the same
    tex = [(re.sub(r"(_\{[^{}]*?)\\max\b", r"\1\\mathrm{max}", t), d) for t, d in tex]
    res = subprocess.run(["node", "-e", NODE, str(KATEX)], input=json.dumps(tex), capture_output=True, text=True)
    if res.returncode:
        raise SystemExit("KaTeX error:\n" + res.stderr)
    it = iter(json.loads(res.stdout))
    out = head + PAT.sub(lambda m: next(it), body)
    return out, len(found)


def fparts(t):
    parts = [p.strip().rstrip(",").strip() for p in re.split(r"\\qquad", t)] if "\\begin" not in t else [t]
    if len(parts) == 1:
        return f"\\[{t}\\]"
    return '<div class="fwrap">' + "".join(f'<span>\\(\\displaystyle {p}\\)</span>' for p in parts) + "</div>"


def question_html(q, num, kind=None, hide_src=False):
    tf = q["opts"] == TF
    btns = "".join(
        f'<button type="button" data-i="{i}">{"" if tf else f"<b>{LET[i]}.</b> "}{o}</button>'
        for i, o in enumerate(q["opts"])
    )
    tag_text = q.get("src", "")
    tag_html = f'<span class="qtag{" hide-until" if hide_src else ""}">{esc(tag_text)}</span>' if tag_text else ""
    clue = f'<p class="qclue"><strong>How to spot it:</strong> {md(q["clue"])}</p>' if q.get("clue") else ""
    fu = f'<div class="qfu">\\[{q["fu"]}\\]</div>' if q.get("fu") else ""
    return (
        f'<div class="pq{" tfq" if tf else ""}" data-ans="{q["ans"]}">'
        f'<div class="qmeta"><span>Q{num}{f" · {kind}" if kind else ""}</span>{tag_html}</div>'
        f'<p class="qt">{md(q["stem"])}</p>'
        f'<div class="opts">{btns}</div>'
        f'<div class="why"><p class="verdict"></p>{clue}{fu}<p>{md(q["why"])}</p></div>'
        f'</div>'
    )


def practice_block(qs, label, open_=True, hide_src=False, kind=None, shuffle=False):
    body = "".join(question_html(q, i + 1, kind=kind, hide_src=hide_src) for i, q in enumerate(qs))
    reset_lbl = "Shuffle &amp; reset" if shuffle else "Reset set"
    shuf = ' data-shuffle="1"' if shuffle else ""
    return (
        f'<div class="practice"{shuf}><details{" open" if open_ else ""}>'
        f'<summary>{esc(label)}</summary>'
        f'<div class="pbody">{body}'
        f'<p class="pscore"><span class="score-txt"></span>'
        f'<button class="reset retry-missed" type="button">Retry missed</button>'
        f'<button class="reset reset-set" type="button">{reset_lbl}</button></p>'
        f'</div></details></div>'
    )


def worked_html(ws, where=""):
    blocks = []
    for k, w in enumerate(ws):
        wh = f"{where} worked {k + 1}"
        steps = ""
        if w.get("steps"):
            head = "How to solve any question like this:"
            steps = (
                f'<p class="step-head say"{say(head, "label", where=wh)}><strong>{head}</strong></p>'
                '<ol class="steps">' + "".join(f'<li class="say"{say(md(s), "step", prefix=f"Step {i + 1}. ", where=wh + " step")}>{md(s)}</li>'
                                               for i, s in enumerate(w["steps"])) + "</ol>"
            )
        # no "Worked Example:" label: the heading above already says it, and the voice said it before every question (user, 28 Nov)
        ask = f'<p class="qt say"{say(md(w["ask"]), "question", where=wh + " ask")}>{md(w["ask"])}</p>'
        given = (f'<p class="given say"{say(md(w["given"]), prefix="What we know: ", where=wh + " given")}><strong>What we know:</strong> {md(w["given"])}</p>'
                 if w.get("given") else "")
        work = "".join(f'<div class="work-eq say"{say(x[2:-2], "equation", where=wh + " work", tex=True)}>{x}</div>' if x.startswith("\\[")
                       else f'<p class="say"{say(md(x), "step", where=wh + " work")}>{md(x)}</p>' for x in w["work"])
        trap = (f'<div class="note ex-trap say"{say(md(w["trap"]), prefix="Watch out: ", where=wh + " trap")}><strong>Watch out:</strong> {md(w["trap"])}</div>'
                if w.get("trap") else "")
        ans = f'<p class="ex-ans say"{say(md(w["answer"]), prefix="Answer: ", where=wh + " answer")}><strong>Answer:</strong> {md(w["answer"])}</p>'
        blocks.append(f'<div class="example">{ask}{steps}{given}{work}{ans}{trap}</div>')
    return "".join(blocks)


def table_html(headers, rows, where=""):
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    tr = "".join(f'<tr class="say"{row_say([md(c) for c in row], where)}>' + "".join(f"<td>{md(cell)}</td>" for cell in row) + "</tr>"
                 for row in rows)
    return f"<table><tr>{th}</tr>{tr}</table>"


def fig_html(img_spec):
    src, cap, alt = img_spec
    cap_html = f'<figcaption class="say"{say(md(cap), where="caption " + src)}>{md(cap)}</figcaption>' if cap else ""
    return f'<figure class="fig"><img src="img/{esc(src)}" alt="{esc(alt)}" loading="lazy">{cap_html}</figure>'


def svg_fig_html(spec):
    if isinstance(spec, tuple):
        svg, cap = spec
        cap_html = f'<figcaption class="say"{say(md(cap), where="caption")}>{md(cap)}</figcaption>' if cap else ""
        return f'<figure class="fig fig-svg"><div class="svg-inner">{svg}</div>{cap_html}</figure>'
    return f'<div class="picwrap">{spec}</div>'


def topic_html(c, wk, n):
    cid = c["id"]

    def h3(t):
        return f'<h3 class="say"{say(esc(t), None, where=cid + " h3")}>{esc(t)}</h3>'

    def p_(x, role="body", tag="p", cls=""):
        return f'<{tag} class="{(cls + " say").strip()}"{say(md(x), role, where=cid)}>{md(x)}</{tag}>'

    out = [f'<h2 id="{cid}" class="say"{say(f"Topic {n}. " + esc(c["title"]), None, where=cid + " h2")}>{n}. {esc(c["title"])}</h2>']

    # 1. Plain-words story + analogy (with optional opening or mid-section visual)
    out.append(h3("In plain words"))
    if c.get("img_top"):
        out.append(fig_html(c["img_top"]))
    elif c.get("pic_top"):
        out.append(svg_fig_html(c["pic_top"]))

    for idx, p in enumerate(c["story"]):
        out.append(p_(p))
        if idx == 1 and c.get("img_mid"):
            out.append(fig_html(c["img_mid"]))

    if c.get("points"):
        out.append("<ul>" + "".join(p_(pt, tag="li") for pt in c["points"]) + "</ul>")

    if c.get("img"):
        out.append(fig_html(c["img"]))

    if c.get("memory"):
        out.append(f'<div class="memory say"{say(md(c["memory"]), prefix="Memory line: ", where=cid + " memory")}><strong>Memory line:</strong> {md(c["memory"])}</div>')

    if c.get("pic"):
        out.append(svg_fig_html(c["pic"]))

    # 2. Formula & symbols table + rules (each short & breathable)
    if c.get("formula"):
        out.append(h3("The formula"))
        for item in c["formula"]:
            t, tag = item[0], item[1]
            meaning = item[2] if len(item) > 2 else ""
            # only "memorise" is shown: "likely on sheet" was noise (user, 28 Nov)
            badge = '<span class="fbadge mem">memorise</span>' if tag == "memorise" else ""
            mean_html = f'<p class="fmean say"{say(md(meaning), where=cid + " formula meaning")}>{md(meaning)}</p>' if meaning else ""
            out.append(f'<div class="formula"><div class="say"{say(t, "equation", where=cid + " formula", tex=True)}>{fparts(t)}</div>{mean_html}{badge}</div>')
        if c.get("key"):
            sym_tex = lambda sym: "\\(" + sym + "\\)"
            rows = "".join(f'<tr class="say"{row_say([sym_tex(sym), md(desc)], cid + " key")}><td>{sym_tex(sym)}</td><td>{md(desc)}</td></tr>'
                           for sym, desc in c["key"])
            out.append(f'<table><tr><th>Symbol</th><th>What it means (and unit)</th></tr>{rows}</table>')
        if c.get("rules"):
            out.append(h3("Important rules"))
            out.append("<ul>" + "".join(p_(r, tag="li") for r in c["rules"]) + "</ul>")

    # 3. Optional extra lookup / comparison table
    if c.get("table"):
        t_title, t_head, t_rows = c["table"]
        out.append(h3(t_title))
        out.append(table_html(t_head, t_rows, where=cid + " table"))

    # 4. How to spot this question (clean 2-column table OR calm yellow callout)
    if c.get("spot_table"):
        out.append(h3("How to spot this on an exam"))
        out.append(table_html(["What the question says", "What you should pick"], c["spot_table"], where=cid + " spot"))
    elif c.get("spot"):
        lbl = "How to spot this on an exam:"
        spot_li = "".join(p_(s_, tag="li") for s_ in c["spot"])
        out.append(f'<div class="note"><strong class="say"{say(lbl, "label", where=cid + " spot")}>{lbl}</strong><ul>{spot_li}</ul></div>')

    if c.get("trap_note"):
        out.append(f'<div class="note say"{say(md(c["trap_note"]), prefix="Common trap: ", where=cid + " trap")}><strong>Common trap:</strong> {md(c["trap_note"])}</div>')

    # 5. Worked example(s)
    out.append(h3("Worked example" + ("s" if len(c["worked"]) > 1 else "")))
    out.append(worked_html(c["worked"], where=cid))

    # Definitions: this card's words, at the end of the card right before Practice (student, 30 Nov: in the
    # middle of the card they break its flow; earlier the same day: part of each card, never one list at the top)
    defs = dict(wk.get("definitions") or []).get(cid)
    if defs:
        out.append(f'<div class="defs-box"><p class="defs-h say"{say("Definitions", "label", where=cid + " definitions")}>Definitions</p><dl class="defs">'
                   + "".join(f'<div class="say"{say(esc(t) + ": " + md(m), "term", where=cid + " definitions")}><dt>{esc(t)}</dt><dd>{md(m)}</dd></div>'
                             for t, m in defs)
                   + "</dl></div>")

    # 6. Interactive practice right after each topic (silent in the read-along)
    out.append(practice_block(c["tries"], f"Practice · {len(c['tries'])} interactive questions", open_=True))

    return "\n".join(out)


def build_page(wk, katex_css):
    wlbl = wk.get("label") or f"Week {wk['num']}"
    toc_items = "".join(f'<li><a href="#{c["id"]}">{esc(c["title"])}</a></li>' for c in wk["cards"])
    tf_toc = '<li><a href="#true-false"><strong>End of chapter:</strong> True or false (check your understanding)</a></li>' if wk.get("tf") else ""
    toc = f"""
<div class="toc">
  <h3>In this {esc(wlbl)} summary</h3>
  <ol>
    <li><a href="#big-picture"><strong>Start here:</strong> The big picture</a></li>
    {toc_items}
    <li><a href="#cheatsheet"><strong>End of chapter:</strong> Cheat sheet (all concepts together)</a></li>
    {tf_toc}
    <li><a href="#formula-drill"><strong>End of chapter:</strong> Pick the right formula</a></li>
    <li><a href="#full-practice"><strong>End of chapter:</strong> Full {esc(wlbl)} practice</a></li>
  </ol>
</div>"""

    # Big picture section (calm, story-first, zero formula overload!)
    bp = wk["big_picture"]
    bp_paras = "".join(f'<p class="say"{say(md(p), where="big picture")}>{md(p)}</p>' for p in bp["intro"])
    bp_parts = "".join(
        f'<div class="bp-step say"{say(esc(num) + ". " + esc(title) + ". " + md(desc), where="big picture part")}>'
        f'<p class="bp-label">{esc(num)}</p><p class="bp-title">{esc(title)}</p><p>{md(desc)}</p></div>'
        for num, title, desc in bp["parts"]
    )
    bp_visual = (
        fig_html(bp["img"])
        if bp.get("img")
        else (svg_fig_html(bp["svg"]) if bp.get("svg") else "")
    )
    big_pic = f"""
<h2 id="big-picture" class="say"{say("The Big Picture — " + esc(bp['title']), None, where="big picture h2")}>The Big Picture — {esc(bp['title'])}</h2>
{bp_paras}
{bp_visual}
<div class="bp-grid">{bp_parts}</div>
<p>{md(bp['closing'])}</p>
<hr>"""

    # each part sits in its own <section>: the read-along player names its chapters by section
    topics_html = "\n<hr>\n".join(f"<section>{topic_html(c, wk, i + 1)}</section>" for i, c in enumerate(wk["cards"]))

    # End of chapter 1: All-together Cheat Sheet
    cheat_rows = "".join(
        f'<tr class="say"{say(md(r["ask"]) + ". " + r["use"] + ". Trap: " + md(r["watch"]), where="cheat")}>'
        f'<td><strong>{md(r["ask"])}</strong></td><td>{r["use"]}</td><td>{md(r["watch"])}</td></tr>'
        for r in wk["cheat"]
    )
    const_rows = "".join(f'<tr class="say"{row_say([esc(k), v], "constants")}><td><strong>{esc(k)}</strong></td><td>{v}</td></tr>'
                         for k, v in wk["constants"])
    cheat_h2 = f"Cheat Sheet — All of {wlbl} Together"
    cheat_sec = f"""
<hr>
<h2 id="cheatsheet" class="say"{say(cheat_h2, None, where="cheat h2")}>{cheat_h2}</h2>
<p>Read any question from left to right. Match what the question describes, pick the formula or rule in the middle, and check the trap on the right before you calculate.</p>
<table>
  <tr><th>What the question describes</th><th>Formula or rule</th><th>Trap to watch</th></tr>
  {cheat_rows}
</table>
<h3 class="say"{say("Key values and quick shortcuts", None, where="cheat h3")}>Key values and quick shortcuts</h3>
<table>
  <tr><th>Quantity</th><th>Value or shortcut</th></tr>
  {const_rows}
</table>"""

    # End of chapter 1b: True or false, exam-style statements in topic order (silent, like all practice)
    tf_qs = tf_questions(wk)
    tf_sec = f"""
<hr>
<h2 id="true-false">True or False — Check Your Understanding</h2>
<p>Statements written the way the exam writes them, in topic order. Decide true or false, then read the reason: each one pins down an idea that is easy to mix up.</p>
{practice_block(tf_qs, f"True or false · {len(tf_qs)} statements", open_=True)}""" if tf_qs else ""

    # End of chapter 2: Pick the Formula Drill
    drill_qs = [
        dict(
            stem=d["stem"],
            opts=[f"\\(\\displaystyle {wk['F'][k]}\\)" for k in d["f"]],
            ans=d["ans"],
            why=d["why"],
            clue=d.get("clue"),
            src="",
        )
        for d in wk["drill"]
    ]
    drill_sec = f"""
<hr>
<h2 id="formula-drill">Pick the Right Formula — Do Not Solve</h2>
<p>{esc(COURSE.get("drill_intro", "Choosing the right formula is half the mark. Read what each question gives you, ignore the numbers, and tap the formula that fits."))} Questions and choices shuffle on every visit.</p>
{practice_block(drill_qs, f"Formula selection drill · {len(drill_qs)} questions", open_=True, kind="Pick the formula", shuffle=True)}"""

    # End of chapter 3: Full Mixed Practice
    full_qs = list(wk["full_practice"])
    random.Random(909).shuffle(full_qs)
    full_sec = f"""
<hr>
<h2 id="full-practice">Full {esc(wlbl)} Practice (Mixed &amp; Randomized)</h2>
<p>All {len(full_qs)} remaining past-exam and practice questions shuffled randomly across every topic (both question order and answer choices). Tap <strong>Shuffle &amp; reset</strong> anytime for a fresh run.</p>
{practice_block(full_qs, f"Full practice · {len(full_qs)} mixed questions", open_=True, hide_src=True, shuffle=True)}"""

    # Floating Formula Sheet drawer
    fs_items = []
    for c in wk["cards"]:
        for item in c.get("formula") or []:
            t = item[0]
            meaning = item[2] if len(item) > 2 else ""
            mean_html = f'<div class="fs-mean">{md(meaning)}</div>' if meaning else ""
            fs_items.append(f'<div class="fs-item"><div class="fs-lbl">{esc(c["title"])}</div>{fparts(t)}{mean_html}</div>')
    fs_const = wk.get("fs_const") or COURSE.get("fs_const", "")
    sheet_html = f'<div class="fs-grid">{"".join(fs_items)}</div><p class="fs-const">{fs_const}</p>'

    return TEMPLATE.format(
        footer=COURSE.get("footer_html", ""),          # e.g. a small "by …" link to the site
        title=f"{COURSE['code']} — {wlbl} Easy Study Summary",
        katex=katex_css,
        style=STYLE,
        script=SCRIPT,
        h1=f"{esc(COURSE['code'])} — {esc(wlbl)}: {esc(wk['title'])}<br>Easy Study Summary",
        h1_say=say(f"{esc(COURSE.get('code_say', COURSE['code']))}, {esc(wlbl)}: {esc(wk['title'])}. Easy Study Summary.", None, where="h1"),
        subtitle=f"{esc(wk['chapter'])} &nbsp;•&nbsp; Plain-English concepts, choosing the right formula, past exams &amp; full practice",
        intro_note=(
            f'<strong>How to study this page:</strong> Read <strong>The Big Picture</strong> first so the whole chapter feels like one simple story. '
            f'Then go topic by topic and try the short practice right under each topic. Finish with the <strong>Cheat Sheet</strong>, the <strong>Formula Drill</strong>, and the <strong>Full Practice</strong> at the bottom.'
        ),
        toc=toc,
        body="".join(f"<section>{x}</section>" if x is not topics_html else x for x in (big_pic, topics_html, cheat_sec, tf_sec, drill_sec, full_sec) if x),
        sheet=sheet_html,
        fs_title=f"{wlbl} · Formula Sheet",
    )


def anchors_ok(out):
    ids = set(re.findall(r'\sid="([^"]+)"', out))
    bad = sorted({h for h in re.findall(r'href="#([^"]+)"', out) if h not in ids})
    return [f"broken anchor #{h}" for h in bad]


def main():
    args = [a for a in sys.argv[1:] if a != "y3f"]
    if not args:
        raise SystemExit("usage: python3 build.py <unit number or module name> [y3f]")
    if args[0].isdigit():
        mod_name = f"wk{int(args[0]):02d}"
    else:
        mod_name = args[0]
    wk = importlib.import_module(mod_name).week()
    verify_week(wk)
    mode = "y3f" if "y3f" in sys.argv[1:] else "local"
    slug = wk.get("slug") or f"wk{wk['num']:02d}"
    if mode == "y3f":
        out_path = pathlib.Path(COURSE["site_out"].format(slug=slug)).expanduser()
        katex_css = COURSE["katex_css_site"]
    else:
        out_path = HERE / f"{slug}/index.html"
        katex_css = COURSE["katex_css_local"]

    src = build_page(wk, katex_css)
    out, nf = render_katex(src)

    errs = anchors_ok(out) + SAY_ERRS
    body_html = out.split('<div class="page">', 1)[1]
    body_txt = re.sub(r"<[^>]+>", " ", body_html)
    for word in COURSE.get("banned_words", ["flooki"]):              # tool and bank names never reach the student
        if re.search(rf"\b{re.escape(word)}\b", body_txt, re.I):
            errs.append(f"Found word {word!r} in visible page text (say 'Past exam')")
    for arrow in ("→", "↔", "←"):
        if arrow in body_txt:
            hits = re.findall(rf".{{0,25}}{re.escape(arrow)}.{{0,25}}", body_txt)
            errs.append(f"Found forbidden arrow {arrow!r} in page text: {hits[:4]}")
    if "**" in body_txt or "`" in body_txt:
        errs.append("Unrendered ** or ` markdown found in page text")
    # Guard: catch unrendered raw-underscore math symbols (like Q_h, T_c, W_eng, ΔE_int, L_f) outside KaTeX/SVG
    from html.parser import HTMLParser
    class _Plain(HTMLParser):
        def __init__(self):
            super().__init__()
            self.skip = 0
            self.parts = []
        def handle_starttag(self, tag, attrs):
            cls = dict(attrs).get("class", "").split()
            if self.skip > 0 or tag in ("script", "style", "svg", "math", "annotation") or "katex" in cls:
                self.skip += 1
        def handle_endtag(self, tag):
            if self.skip > 0:
                self.skip -= 1
        def handle_data(self, data):
            if self.skip == 0:
                self.parts.append(data)
    _p = _Plain()
    _p.feed(body_html)
    plain_txt = " ".join(_p.parts)
    raw_math = sorted(set(re.findall(r"\S*_\S*", plain_txt)))
    if raw_math:
        errs.append(f"Raw underscore math symbols outside KaTeX (wrap in \\\\(...\\\\)): {raw_math[:10]}")
    dbl = re.findall(r".{0,30}&amp;(?:lt|gt|amp);.{0,20}", out)
    if dbl:
        errs.append("double-escaped HTML: " + " | ".join(dbl[:4]))
    if errs:
        raise SystemExit("OUTPUT CHECK FAILED:\n  " + "\n  ".join(errs))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out)
    img_src = HERE / slug / "img"
    if mode == "y3f" and img_src.is_dir():
        import shutil
        shutil.copytree(img_src, out_path.parent / "img", dirs_exist_ok=True)
    print(f"Wrote {out_path} ({nf} KaTeX formulas, {out.count(' data-say=')} narrated lines, {len(out) // 1024} KB)")
    if mode == "y3f" and (out_path.parent / "readalong.json").exists():
        print(f"  the rebuild dropped the player: run  ~/.cache/read-along/venv/bin/python ~/.claude/skills/read-along/tools/readalong.py "
              f"{out_path.parent / 'readalong.json'} publish  (plan/status/voice/render first if the narration changed)")


STYLE = r"""
  :root {
    color-scheme: light;
    --accent: #1f6feb;
    --accent-dark: #0b3d91;
    --bg: #fbfbf9;
    --card: #ffffff;
    --ink: #1a1a1a;
    --soft: #5a5a5a;
    --line: #e3e3df;
    --code-bg: #f4f6f8;
    --note-bg: #fff8e1;
    --note-border: #f0c000;
    --table-stripe: #f6f7f9;
    --inline-code: #b3261e;
    --good: #1a7f37;
    --good-bg: #e6f4ea;
    --bad: #c62828;
    --bad-bg: #fdecea;
    --cool-bg: #e8f1fd;
    --cool-ink: #0b3d91;
  }

  [data-theme="dark"] {
    color-scheme: dark;
    --accent: #2aa198;
    --accent-dark: #eee8d5;
    --bg: #002b36;
    --card: #073642;
    --ink: #93a1a1;
    --soft: #6c8289;
    --line: #0b3d49;
    --code-bg: #073642;
    --note-bg: #073642;
    --note-border: #b58900;
    --table-stripe: #0b3d49;
    --inline-code: #859900;
    --good: #8fd19e;
    --good-bg: #0b3d2a;
    --bad: #ff9b9b;
    --bad-bg: #3d1216;
    --cool-bg: #0b3545;
    --cool-ink: #7fd4e6;
  }

  #dark-toggle {
    display: block;
    margin: 28px auto 0;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    border: 2px solid var(--line);
    background: var(--card);
    color: var(--ink);
    font-size: 1.3rem;
    cursor: pointer;
    transition: background 0.25s, border-color 0.25s, color 0.25s;
  }
  #dark-toggle:hover { border-color: var(--accent); color: var(--accent); }

  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }

  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 18.5px;
    line-height: 2.25;
  }

  .page {
    max-width: 860px;
    margin: 0 auto;
    padding: 48px 42px 180px;
  }

  /* ---- Headlines ---- */
  h1 {
    font-size: 2.35rem;
    text-align: center;
    color: var(--accent-dark);
    line-height: 1.4;
    margin: 0 0 14px;
  }

  .subtitle {
    text-align: center;
    color: var(--soft);
    font-size: 1.04rem;
    line-height: 1.8;
    margin: 0 0 58px;
  }

  h2 {
    font-size: 1.65rem;
    color: #fff;
    background: var(--accent);
    padding: 22px 30px;
    border-radius: 10px;
    margin: 112px 0 46px;
    line-height: 1.55;
  }

  h3 {
    font-size: 1.28rem;
    color: var(--accent-dark);
    margin: 64px 0 26px;
    padding-bottom: 12px;
    border-bottom: 2px solid var(--line);
  }

  /* ---- Generous, calm vertical rhythm ---- */
  p { margin: 28px 0; }
  ul, ol { margin: 28px 0; padding-left: 30px; }
  li { margin: 20px 0; }
  li > ul, li > ol { margin: 16px 0; }
  strong { color: var(--accent-dark); }
  code {
    font-family: "SF Mono", "Consolas", "Monaco", monospace;
    font-size: 0.88em;
    background: var(--code-bg);
    padding: 2px 7px;
    border-radius: 5px;
    color: var(--inline-code);
  }
  .nw { white-space: nowrap; }

  /* ---- Big-picture 3-part stack ---- */
  .bp-grid {
    display: grid;
    gap: 20px;
    margin: 34px 0 40px;
  }
  .bp-step {
    background: var(--card);
    border: 1px solid var(--line);
    border-left: 5px solid var(--accent);
    border-radius: 10px;
    padding: 20px 26px;
  }
  .bp-step p { margin: 8px 0; }
  .bp-step p:last-child { margin-bottom: 0; }
  .bp-label {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--accent);
    margin: 0 0 4px !important;
  }
  .bp-title {
    font-size: 1.12rem;
    font-weight: 700;
    color: var(--accent-dark);
    margin: 0 0 10px !important;
  }

  /* ---- Memory line ---- */
  .memory {
    background: var(--code-bg);
    border-left: 5px solid var(--accent);
    padding: 18px 26px;
    border-radius: 8px;
    margin: 36px 0;
    line-height: 2.05;
  }

  /* ---- KaTeX & Formulas ---- */
  .katex { font-size: 1.06em; }
  .katex-display { margin: 0.45em 0; overflow-x: auto; overflow-y: hidden; }
  .formula {
    text-align: center;
    font-size: 1.24rem;
    background: var(--code-bg);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 20px 24px;
    margin: 32px 0;
    line-height: 1.8;
    color: var(--accent-dark);
  }
  .fwrap { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px 28px; }
  .fbadge {
    display: inline-block;
    margin-top: 10px;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--soft);
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 999px;
    padding: 3px 12px;
  }
  .fbadge.mem { color: var(--inline-code); border-color: var(--inline-code); }
  .fmean {
    margin: 12px auto 6px;
    max-width: 620px;
    font-size: 0.96rem;
    line-height: 1.75;
    color: var(--soft);
  }
  .fs-mean {
    margin-top: 6px;
    font-size: 0.84rem;
    line-height: 1.5;
    color: var(--soft);
    text-align: center;
  }

  /* ---- Tables ---- */
  table {
    width: 100%;
    border-collapse: collapse;
    margin: 38px 0;
    font-size: 0.96rem;
  }
  th, td {
    border: 1px solid var(--line);
    padding: 18px 20px;
    text-align: left;
    line-height: 1.9;
    vertical-align: top;
  }
  th { background: var(--accent); color: #fff; }
  tr:nth-child(even) td { background: var(--table-stripe); }
  @media (max-width: 600px) {           /* 3–4 column tables fit a phone */
    table { font-size: 0.88rem; }
    th, td { padding: 10px 8px; line-height: 1.6; overflow-wrap: anywhere; hyphens: auto; }
  }

  /* ---- Callout note ---- */
  .note {
    background: var(--note-bg);
    border-left: 6px solid var(--note-border);
    padding: 24px 30px;
    border-radius: 8px;
    margin: 40px 0;
    line-height: 2.1;
  }
  .note ul { margin: 14px 0 4px; }
  .note li { margin: 14px 0; }

  /* ---- Divider ---- */
  hr {
    border: none;
    border-top: 1px solid var(--line);
    margin: 96px 0;
  }

  /* ---- Table of contents ---- */
  .defs-box { border: 1px solid var(--line); border-left: 5px solid var(--accent-dark); background: var(--card); border-radius: 8px; padding: 14px 22px; margin: 26px 0; }
  .defs-h { font-weight: 700; color: var(--accent-dark); margin: 0 0 8px; }
  .defs { margin: 0; }
  .defs > div { margin: 0 0 12px; }
  .defs > div:last-child { margin-bottom: 0; }
  .defs dt { font-weight: 700; color: var(--accent-dark); }
  .defs dd { margin: 3px 0 0; }
  .toc {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 32px 42px;
    margin-bottom: 56px;
  }
  .toc h3 { margin-top: 0; border: none; padding-bottom: 0; }
  .toc ol { padding-left: 26px; margin-bottom: 6px; }
  .toc li { margin: 14px 0; }
  .toc a { color: var(--accent-dark); text-decoration: none; }
  .toc a:hover { text-decoration: underline; }

  /* ---- Illustrations & SVG diagrams ---- */
  .fig {
    margin: 36px 0 42px;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 4px 18px rgba(0,0,0,0.04);
  }
  .fig img {
    display: block;
    width: 100%;
    height: auto;
  }
  [data-theme="dark"] .fig img {
    filter: brightness(0.92);
  }
  .fig figcaption {
    padding: 14px 22px;
    font-size: 0.92rem;
    line-height: 1.75;
    color: var(--soft);
    border-top: 1px solid var(--line);
    background: var(--card);
  }
  .fig-svg .svg-inner {
    padding: 20px 18px 14px;
    background: var(--card);
  }
  .fig-svg svg.pic {
    display: block;
    width: 100%;
    max-width: 660px;
    height: auto;
    margin: 0 auto;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  }
  .picwrap {
    margin: 40px 0;
    padding: 20px;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow-x: auto;
  }
  .pic {
    display: block;
    width: 100%;
    max-width: 660px;
    height: auto;
    margin: 0 auto;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  }

  /* ---- Worked examples ---- */
  .example {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 28px 32px 18px;
    margin: 36px 0;
  }
  .example > .qt:first-child {
    margin: 0 0 22px;
    padding-bottom: 20px;
    border-bottom: 1px solid var(--line);
  }
  .step-head { margin: 20px 0 10px; }
  .example ol.steps {
    margin: 10px 0 24px;
    padding-bottom: 18px;
    border-bottom: 1px solid var(--line);
  }
  .example ol.steps li { margin: 14px 0; line-height: 1.95; }
  .given {
    background: var(--code-bg);
    border-radius: 8px;
    padding: 14px 18px;
    margin: 22px 0;
    line-height: 1.95;
  }
  .work-eq { margin: 20px 0; }
  .ex-ans { color: var(--good); margin: 24px 0 14px; }
  .ex-ans strong { color: var(--good); }
  .ex-trap { margin: 22px 0 10px; padding: 16px 22px; }

  /* ---- Interactive Practice ---- */
  .practice {
    background: #f1f2f4;
    border-radius: 12px;
    margin: 48px 0;
  }
  [data-theme="dark"] .practice { background: #0b3d49; }
  .practice > details > summary {
    cursor: pointer;
    list-style: none;
    padding: 20px 26px;
    font-weight: 700;
    color: var(--accent-dark);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .practice > details > summary::-webkit-details-marker { display: none; }
  .practice > details > summary::after { content: "▾"; font-size: 1.2rem; transition: transform 0.2s; }
  .practice > details[open] > summary::after { transform: rotate(180deg); }
  .pbody { padding: 0 24px 24px; }
  .pq {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 24px 26px;
    margin: 0 0 22px;
  }
  .qmeta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--soft);
    margin-bottom: 12px;
  }
  .qtag {
    font-weight: 600;
    background: var(--code-bg);
    padding: 3px 11px;
    border-radius: 999px;
    letter-spacing: 0.04em;
  }
  .pq:not([data-done]) .hide-until { visibility: hidden; }
  .qt { margin: 0 0 18px; line-height: 1.95; font-weight: 500; }
  .opts { display: grid; gap: 12px; }
  .tfq .opts { grid-template-columns: 1fr 1fr; }
  .opts button {
    font: inherit;
    font-size: 1rem;
    line-height: 1.65;
    text-align: left;
    min-height: 50px;
    padding: 12px 18px;
    border-radius: 8px;
    border: 1.5px solid var(--line);
    background: var(--card);
    color: var(--ink);
    cursor: pointer;
    overflow-x: auto;
  }
  .opts button:hover:not(:disabled) { border-color: var(--accent); }
  .opts button:disabled { cursor: default; }
  .opts .right { border-color: var(--good) !important; background: var(--good-bg) !important; color: var(--good) !important; font-weight: 600; }
  .opts .wrong { border-color: var(--bad) !important; background: var(--bad-bg) !important; color: var(--bad) !important; }
  .why {
    display: none;
    margin-top: 18px;
    padding: 16px 20px;
    border-radius: 8px;
    background: var(--note-bg);
    border-left: 5px solid var(--note-border);
    line-height: 1.95;
  }
  .why.show { display: block; }
  .why p { margin: 10px 0; }
  .why p:first-child { margin-top: 0; }
  .why p:last-child { margin-bottom: 0; }
  .verdict { font-weight: 700; }
  .verdict.ok { color: var(--good); }
  .verdict.no { color: var(--bad); }
  .qclue { font-size: 0.96rem; }
  .qfu { background: var(--card); border-radius: 6px; padding: 8px 14px; margin: 12px 0; }
  .pscore {
    margin: 12px 4px 0;
    color: var(--soft);
    font-size: 0.95rem;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
  }
  .score-txt { margin-right: auto; font-weight: 600; }
  .reset {
    font: inherit;
    font-size: 0.88rem;
    padding: 6px 14px;
    border-radius: 8px;
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--ink);
    cursor: pointer;
  }
  .reset:hover { border-color: var(--accent); color: var(--accent); }

  /* ---- Floating Formula Sheet ---- */
  .fs-btn {
    position: fixed;
    top: 16px;
    right: 16px;
    z-index: 30;
    font: 600 0.9rem "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    border: 1.5px solid var(--line);
    border-radius: 999px;
    padding: 8px 16px;
    background: var(--card);
    color: var(--accent-dark);
    cursor: pointer;
    box-shadow: 0 3px 12px rgba(0,0,0,0.08);
  }
  .fs-btn:hover { border-color: var(--accent); }
  .fs-panel {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 25;
    max-height: 55vh;
    overflow: auto;
    background: var(--card);
    border-top: 3px solid var(--accent);
    box-shadow: 0 -8px 24px rgba(0,0,0,0.14);
    padding: 0 20px 24px;
    transform: translateY(105%);
    transition: transform 0.24s;
    visibility: hidden;
  }
  .fs-panel.open { transform: none; visibility: visible; }
  .fs-head {
    position: sticky;
    top: 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--card);
    padding: 14px 0 10px;
    max-width: 860px;
    margin: 0 auto;
    color: var(--accent-dark);
  }
  .fs-head button {
    font: inherit;
    font-size: 0.88rem;
    border: 1px solid var(--line);
    background: var(--code-bg);
    color: var(--ink);
    border-radius: 999px;
    padding: 5px 14px;
    cursor: pointer;
  }
  .fs-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 10px;
    max-width: 860px;
    margin: 6px auto 12px;
  }
  .fs-item {
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 8px 12px;
    background: var(--code-bg);
    font-size: 0.95rem;
    overflow-x: auto;
  }
  .fs-lbl { font-size: 0.78rem; font-weight: 700; color: var(--soft); margin-bottom: 2px; }
  .fs-const { max-width: 860px; margin: 12px auto 0; font-size: 0.92rem; line-height: 1.85; color: var(--soft); }
  body.fs-open .page { padding-bottom: 60vh; }

  /* ---- Dark mode overrides ---- */
  [data-theme="dark"] h2 {
    background: none;
    color: #eee8d5;
    padding: 0 0 18px;
    border-bottom: 2px solid #0b3d49;
    border-radius: 0;
  }
  [data-theme="dark"] th {
    background: #073642;
    border-bottom: 2px solid #2aa198;
  }

  /* ---- Read-along player: the page's own dark button stays the one switch ---- */
  .ra-switch { display: none !important; }
  html[data-theme="dark"] {
    --ra-ink: #93a1a1; --ra-muted: #6c8289; --ra-line: #0b3d49; --ra-paper: #073642;
    --ra-accent: #2aa198; --ra-accent-ink: #2aa198; --ra-hl: rgba(181, 137, 0, 0.32); --ra-hover: rgba(255, 255, 255, 0.06);
  }
  /* the player is one round play button at the bottom right (user, 28 Nov); tap any line to play from it */
  html body .ra { left: auto; right: 18px; bottom: calc(18px + env(safe-area-inset-bottom)); transform: none; width: auto;
                  padding: 0; border: 0; border-radius: 50%; background: none; box-shadow: none;
                  -webkit-backdrop-filter: none; backdrop-filter: none; }
  html[data-theme="dark"] body .ra { background: none; box-shadow: none; }
  html body .ra .ra-in { padding: 0; gap: 0; }
  html body .ra .ra-skip, html body .ra .ra-mid, html body .ra .ra-rate { display: none; }
  html body .ra .ra-play { width: 56px; height: 56px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25); }
  html body .ra .ra-play svg { transform: scale(1.3); }
  body.ra-ready { padding-bottom: 0; }
  body.ra-ready .fs-panel { padding-bottom: 90px; }

  @media (max-width: 640px) {
    .page { padding: 30px 18px 120px; }
    body { font-size: 17px; line-height: 2.05; }
    h1 { font-size: 1.85rem; }
    h2 { font-size: 1.35rem; padding: 16px 18px; margin: 76px 0 32px; }
    .toc { padding: 22px 22px; }
    .example { padding: 20px 18px 12px; }
    .pbody { padding: 0 14px 16px; }
    .pq { padding: 18px 16px; }
    th, td { padding: 12px 10px; font-size: 0.92rem; }
    .fs-btn { top: 12px; right: 12px; padding: 7px 13px; font-size: 0.84rem; }
  }
"""

SCRIPT = r"""
(function() {
  const btn = document.getElementById('dark-toggle');
  const html = document.documentElement;
  function setDark(d, save) {
    if (d) html.setAttribute('data-theme', 'dark'); else html.removeAttribute('data-theme');
    btn.textContent = d ? '🌙' : '☀️';
    if (save) {
      try { localStorage.setItem('theme', d ? 'dark' : 'light'); localStorage.setItem('y3f-theme', d ? 'dark' : 'light'); } catch (e) {}
    }
  }
  let saved = null;
  try { saved = localStorage.getItem('theme') || localStorage.getItem('y3f-theme'); } catch (e) {}
  if (saved === 'dark') setDark(true, false);
  btn.addEventListener('click', () => setDark(html.getAttribute('data-theme') !== 'dark', true));
  // The read-along player brings its own dark class (ra-dark) with another palette: keep this page's one.
  const dropPlayerDark = () => { if (html.classList.contains('ra-dark')) html.classList.remove('ra-dark'); };
  dropPlayerDark();
  new MutationObserver(dropPlayerDark).observe(html, { attributes: true, attributeFilter: ['class'] });

  const L = 'ABCD';
  function shuffleArr(arr) {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }
  function updateScore(box) {
    const qs = box.querySelectorAll('.pq');
    const done = box.querySelectorAll('.pq[data-done]').length;
    const ok = box.querySelectorAll('.pq[data-done="ok"]').length;
    box.querySelector('.score-txt').textContent = done
      ? ok + ' of ' + done + ' correct' + (done < qs.length ? ' · ' + (qs.length - done) + ' left' : '')
      : '0 of ' + qs.length + ' answered';
  }
  function resetQ(q) {
    q.querySelectorAll('.opts button').forEach(b => { b.disabled = false; b.className = ''; });
    q.querySelector('.why').classList.remove('show');
    delete q.dataset.done;
  }
  function shuffleBox(box) {
    const body = box.querySelector('.pbody');
    const score = body.querySelector('.pscore');
    const qs = shuffleArr(Array.from(body.querySelectorAll(':scope > .pq')));
    qs.forEach((q, idx) => {
      body.insertBefore(q, score);
      const lbl = q.querySelector('.qmeta > span:first-child');
      if (lbl) lbl.textContent = lbl.textContent.replace(/^Q\d+/, 'Q' + (idx + 1));
      if (!q.classList.contains('tfq')) {
        const opts = q.querySelector('.opts');
        const btns = shuffleArr(Array.from(opts.querySelectorAll('button')));
        btns.forEach((b, k) => {
          opts.appendChild(b);
          b.dataset.i = String(k);
          const tag = b.querySelector('b');
          if (tag) tag.textContent = L[k] + '.';
          if (b.dataset.correct === '1') q.dataset.ans = String(k);
        });
      }
    });
  }
  document.querySelectorAll('.practice').forEach(box => {
    box.querySelectorAll('.pq').forEach(q => {
      const initAns = +q.dataset.ans;
      const tf = q.classList.contains('tfq');
      const initBtns = Array.from(q.querySelectorAll('.opts button'));
      if (initBtns[initAns]) initBtns[initAns].dataset.correct = '1';
      initBtns.forEach(b => {
        b.addEventListener('click', () => {
          if (q.dataset.done) return;
          const btns = Array.from(q.querySelectorAll('.opts button'));
          const ans = +q.dataset.ans;
          const i = +b.dataset.i;
          btns.forEach(x => x.disabled = true);
          b.classList.add(i === ans ? 'right' : 'wrong');
          if (btns[ans]) btns[ans].classList.add('right');
          const v = q.querySelector('.verdict');
          const correctLbl = tf ? btns[ans].textContent.trim() : L[ans];
          if (i === ans) {
            v.textContent = 'Correct.';
            v.className = 'verdict ok';
          } else {
            v.textContent = 'Not quite — the answer is ' + correctLbl + '.';
            v.className = 'verdict no';
          }
          q.querySelector('.why').classList.add('show');
          q.dataset.done = i === ans ? 'ok' : 'no';
          updateScore(box);
        });
      });
    });
    if (box.dataset.shuffle === '1') shuffleBox(box);
    box.querySelector('.retry-missed').addEventListener('click', () => {
      box.querySelectorAll('.pq[data-done="no"]').forEach(resetQ);
      updateScore(box);
      const first = box.querySelector('.pq:not([data-done])');
      if (first) first.scrollIntoView({ block: 'center', behavior: 'smooth' });
    });
    box.querySelector('.reset-set').addEventListener('click', () => {
      box.querySelectorAll('.pq').forEach(resetQ);
      if (box.dataset.shuffle === '1') shuffleBox(box);
      updateScore(box);
    });
    updateScore(box);
  });

  const fb = document.getElementById('fs-btn'), fp = document.getElementById('fs-panel');
  function setFs(o) {
    fp.classList.toggle('open', o);
    document.body.classList.toggle('fs-open', o);
    fb.setAttribute('aria-expanded', o);
    fb.textContent = o ? 'Hide formulas' : 'Formulas';
  }
  fb.addEventListener('click', () => setFs(!fp.classList.contains('open')));
  document.getElementById('fs-close').addEventListener('click', () => setFs(false));
})();
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="stylesheet" href="{katex}">
<style>{style}</style>
</head>
<body>

<button id="dark-toggle" title="Toggle dark mode" aria-label="Toggle dark mode">☀️</button>
<button id="fs-btn" class="fs-btn" type="button" aria-controls="fs-panel" aria-expanded="false">Formulas</button>

<div class="page">
<h1 class="say"{h1_say}>{h1}</h1>
<p class="subtitle">{subtitle}</p>
<div class="note">{intro_note}</div>
{toc}
{body}
</div>

<aside id="fs-panel" class="fs-panel" aria-label="Formula sheet">
  <div class="fs-head"><strong>{fs_title}</strong><button id="fs-close" type="button">Close</button></div>
  {sheet}
</aside>

<script>{script}</script>
{footer}
</body>
</html>
"""

if __name__ == "__main__":
    main()
