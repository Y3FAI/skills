---
name: study-guide
description: Make a university exam study guide or study summary (a midterm or final revision web page, one page per unit) that a student can understand and practise from. Care for the student first, never rush, keep everything organized. Work step by step with gates — understand how the exam asks, map and prioritize the material, agree a shape on one sample unit — then build story-first concept cards (an everyday scene, short lines, the formula with a plain line, a worked example that fits any question of its type, past-exam practice under each card), end-of-unit cheat sheet, true/false, formula drill and shuffled full practice, read-along audio and pictures. Every card gets a read-as-a-student pass before the student sees it. Use whenever asked for a study guide, revision guide, study summary, exam sheet, cheat sheet, final prep or midterm prep for a course, a priority or concept map, predicted exam questions, or to improve or fix an existing guide.
---

# Study guide

The result is one web page per unit, which a student studies from before an exam: plain words, one concept at a time, an everyday picture of each idea, the formula and what it means, a worked example, and the real past-exam questions right under it. Read-along narrates it and pictures make it pleasant.

Built and refined on the fall 2026 guides (SCI201, STAT101, IT241, MATH251, ENG103). Every rule here came from the student reacting to a real draft; the full story, in their words, is in [reference/feedback-log.md](reference/feedback-log.md).

## The three things that matter most

### 1. Care for the student

The guide exists for one person: a tired student the night before an exam, meeting some topics for the first time. Everything else serves that.

- **Read every card as that student before they do.** Would they follow each line on the first read? Is anything crammed, vague, or used before it is explained? Do they need an everyday scene to relate to? Fix it before they see it.
- **Understanding first, then the exam.** "If I understand the concept I can deal with any exam question." Then: what the question wants, and which formula to pick.
- **Respect their time.** Short lines, quick explanations, no filler, nothing the exam doesn't ask. High-yield where the exam weight is low.
- **Make it pleasant.** A calm page, a picture of the idea, a voice that reads it clearly. Modest pictures, always: short skirts are a sensitive issue in the student's country.
- **Get it right.** Every number recomputed, every key checked, every quote on its slide. A wrong answer in a study guide costs real marks.

### 2. Don't rush

Each rushed draft in this log was rejected. Each slow, careful one was kept.

- **One step at a time, with gates.** Finish a step, show it in a few lines, wait for the student's input. "Do not rush, lets do each step one by one."
- **One sample unit first,** fully done (cards, practice, audio), and nothing more until the student says they like it.
- **Every card gets your full attention.** "Carefully consider each card, do not rush." Passing the build checks is where review starts, not where it ends.
- **After the first liked unit, don't let quality drift.** Audit every later unit against it ("verify any drop in quality compared to week 9").

### 3. Organization

- **One concept per card.** Split a card whose parts are asked separately.
- **Small cards in learning order,** grouped into parts; a Big Picture story first; an end-of-unit block that ties it together.
- **Every word defined where it is needed:** each card ends with a small Definitions box (after the worked examples, right before Practice, so it never breaks the card's flow), with what the slides define plus a plain line for each word they use without defining. Never one list at the top of the page.
- **Every source accounted for:** every slide line mapped, every past-exam question placed exactly once (the build checks it).
- **The right HTML shape for each piece of content:** steps as numbered lists, sets as bullets, a table only for a real side-by-side comparison.
- **Tidy work:** a work folder per course with `STATE.md` ([templates/STATE.md](templates/STATE.md)), source maps, the unit modules and the builder; a later session continues from the files, not from memory.

## The core moment: content, not CSS

The SCI201 Week 9 guide passed every check and was still "very hard to read". A restyle changed nothing. What turned it into "very good" was rewriting each card **as a student would need to read it**: an everyday scene first, one thought per line, the facts as bold-led points, one line to remember, and only then the formula; no arrows; a Big Picture told as a story. Read [reference/core-moment.md](reference/core-moment.md) before writing any card. Do that pass on every card of every unit.

## The path

Adapt it first. Look at the subject (understanding, information-heavy, method, writing), the resources (slides, past papers, bank, formula sheet), the units, the exam's format and share, and the time left. Skip or merge steps when the course calls for it, and say why in one line. When the student's earlier instructions conflict, the latest one wins; aim at what they are trying to achieve, not the literal words.

### 1 · Gather and scope

- List what exists: slides (text and images), past papers, banks, the formula sheet, the course plan, earlier guides, and maps already made (priority, understanding).
- Note how far each paper can be trusted: a real exam, a retyped set, a bank.
- Confirm the scope, the format, the date, and **each unit's share of the exam** (SCI201: about 30% from the midterm weeks). Ask only for what you cannot find.

### 2 · Understand the exam · gate

How the questions are written, which units carry marks, what repeats, what is lifted from the slides, which formulas the sheet prints. Go deeper than counting topics; the student called that "shallow". Methods: [reference/exam-analysis.md](reference/exam-analysis.md). Show the patterns in a short list and ask whether they match the student's experience.

### 3 · Map and prioritize · gate

- Map every concept in the slides' own wording, checked against the slides. Slides first; textbook-only topics go on a separate list.
- Mark what each concept needs first (the understanding map).
- Tag by evidence. The default scale (agree it per course): **SS** on the formula sheet or asked as a written question, **S** asked on a past paper, **A** bank only or needed by an SS/S concept, **B** slides only.
- A tag sets study time and depth; it removes nothing from the map.

### 4 · Shape and one sample · gate

- Choose the shape from what blocks the student in this course ([reference/shapes.md](reference/shapes.md)): understanding → story-first cards ([reference/card.md](reference/card.md)); amount of information → one organizing card + many questions ([reference/card-plus-questions.md](reference/card-plus-questions.md)); applying methods → worked examples and steps.
- Build **one complete unit** (cards, practice, end-of-unit block, phone check, audio) and stop. Wait for the student's reaction. Rework until they like it.

### 5 · Build, unit by unit

For each unit, in this order:

1. **Write the cards** in the agreed shape. Use the slides' facts and the past questions; a writer AI may draft the words ([reference/writers.md](reference/writers.md)), you check every fact.
2. **Build** with the builder (below). Fix every check it raises.
3. **Read it as a student** (the core-moment pass), card by card: crammed lines, unclear wording, a missing everyday scene, arrows, a symbol before its explanation, a worked example that only fits one question, a law with no direct formula.
4. **The holes check:** can every question be answered from the cards alone, does every explanation state its answer, is any step skipped? ([reference/clarity-check.md](reference/clarity-check.md)).
5. **Phone check** at 390 px, light and dark: nothing scrolls sideways; diagrams readable; formulas split where too wide (`builder/tools/phone.mjs`).
6. **Read-along** ([reference/speech.md](reference/speech.md)): read the whole spoken script before voicing.
7. **Publish this unit** so the student can study today; then the next unit.

### 6 · Pictures, when wanted

One modern-anime picture per card showing its story scene, plus one for the Big Picture, made with Gemini; SVG diagrams wherever a picture explains. **Modest clothing in every picture.** Look at every image before using it. [reference/pictures.md](reference/pictures.md).

### 7 · Review and iterate

- Apply the student's feedback **across every unit**, not only where they pointed.
- When a lesson will last, add it to [reference/feedback-log.md](reference/feedback-log.md) with the date, course and the student's words.
- Big changes of direction: build a new version beside the old one and keep the old until the student says to remove it.

### 8 · Extras, if asked

A cheat sheet page, a formula-sheet page, predicted written questions, a true/false sheet, Flooki practice exams (`flooki-exam` skill): [reference/companion-pages.md](reference/companion-pages.md).

## Writing rules, in short

- **Plain, direct words.** One thought per line; paragraphs under ~35 words. No walls of text.
- **An everyday scene the student knows,** before the idea. An analogy that shows the same behaviour, not a decorative metaphor.
- **No arrows** (→ ↔ ←). Write the relation in words.
- **Formulas after the story,** each with one plain line saying what it does. Laws get a direct formula form. Only a "memorise" badge, on formulas the sheet does not print.
- **Symbols in words with units**; at most 3 rules; spot tables and traps only where the exam really sets that trap.
- **Worked examples:** the question first, then "How to solve any question like this" (steps that fit any question of the type), what we know, short working lines, the answer, one trap.
- **Questions stand alone** like exam questions; only the exam's own formats; past-exam numbers and choices kept; every key recomputed; labelled "Past exam", never a tool or bank name.
- **Explanations quick;** model answers complete but minimal, in points.
- **Lists for list-shaped content;** a table only for a real comparison.
- **No section numbers, "the slide", "the figure"** in cards or questions; no provenance in the narration.

## The builder

`builder/` renders the story-first unit page with all of its checks. It is copied into each course's guide folder so later changes to the skill never break an older guide.

```sh
cp -r ~/.claude/skills/study-guide/builder/* <course>/final-prep/final-guide/   # once per course
# edit course.json: course code, bank file pattern, site output path, constants line, banned words, optional footer_html
python3 build.py 1          # wk01.py -> ./wk01/index.html (local preview)
python3 build.py 1 y3f      # into the site repo (course.json site_out), with img/
python3 build.py wk01_05    # any module name: a combined page sets label= and slug=
```

- `wk01.py` is a complete example unit with every field; `reference/card.md` explains each one.
- Tested: with an SCI201 `course.json`, this builder reproduces the SCI201 Week 10 page byte for byte.
- **Checks on every build** (the page is not written if any fails):
  - every bank question for the unit placed exactly once, no unknown bank source, no stem used twice;
  - every `check=` lambda (worked examples and question keys) recomputed;
  - every card has a story and a worked example, and 2–5 questions; every question has a key in range, distinct options and an explanation; every drill choice names a formula in `F`;
  - KaTeX renders every formula (`throwOnError`);
  - no arrows, no banned words (`course.json`), no raw `**`, backticks or underscores outside math, no double-escaped HTML;
  - every narrated line can be spoken (no symbol reaches the voice).
- `speech.py` turns math and units into words; `speech_fix.json` overrides single spoken lines. After changing `speech.py`, diff every other unit's narration with `tools/says.py`.
- Needs Node with KaTeX 0.19 in `~/.cache/y3f-katex-0.19`.

## Publishing

- Pages go on the course site (the y3f repo in this setup: `<term>/<course>/final-prep/…`), linked from the course's `content.json`; never as chat artifacts.
- Audio to R2 through the read-along config, never into the repo.
- Stage only the guide's own files; never `git add -A` in a repo with other people's changes. Ask before committing or pushing unless the student said "push".
- The site is public: no names, IDs, grades or exam-paper scans.

## Files in this skill

| Path | What |
|---|---|
| `reference/core-moment.md` | the turn from "hard to read" to "very good", with a before/after card |
| `reference/feedback-log.md` | every lesson, dated, in the student's words |
| `reference/card.md` | the story-first card and the unit page, part by part |
| `reference/shapes.md` | which shape fits which course, and what each fall 2026 course needed |
| `reference/card-plus-questions.md` | the IT241 card + many questions format |
| `reference/exam-analysis.md` | reading past papers, concept and priority maps, predicting written questions |
| `reference/clarity-check.md` | the holes check: build checks and the fresh-reader review |
| `reference/speech.md` | what the voice reads, spoken forms, wording that reads badly |
| `reference/pictures.md` | SVG diagrams and anime pictures, the modest-clothing rule, the reject list |
| `reference/writers.md` | drafting with agy or Gemini: brief, review, fix-only rounds |
| `reference/companion-pages.md` | cheat sheets, formula sheets, predicted questions, T/F sheets, Flooki exams |
| `builder/` | `build.py`, `speech.py`, `course.json`, example unit `wk01.py`, `tools/phone.mjs`, `tools/says.py` |
| `pictures/` | `gen.py` (Gemini), `place.py`, `jobs_template.py` |
| `templates/STATE.md` | the per-course progress file |
