# Writing with another AI (agy or Gemini)

The student likes how Gemini writes simple explanations ("agy is good at writing simple explanation … help me ground things when i solve the questions without going too deep"). The SCI201 final guide was drafted by agy (Gemini through the `agy` CLI), and the IT241 summaries by Gemini in the browser. **You own the facts and the review; the writer owns the wording.**

Tools: the `agy-co-developer` skill (agy CLI, one remembered conversation per role, JSON back) or the `user-writer-in-browser` skill (Gemini in the logged-in browser). Send course facts only: no names, IDs or grades.

## The brief

- Who reads it and for which exam; how much of the exam this unit is.
- The approved shape (`card.md` fields, or the summary blocks) and the topic order.
- **The student's rules, quoted** (from `feedback-log.md`): story first, one thought per line, no arrows, plain line under each formula, questions stand alone…
- **A page the student already liked,** as the model of voice and density.
- The checked facts only: slide text, the exact numbers, the past questions with keys. "Add no fact that is not below."
- Output format: JSON (agy) or one code block (browser), so symbols survive.

## Review everything that comes back

Real mistakes writers made:

- **Dropped content** in rewrites: about 25 written questions and a whole calculation type vanished from one summary. Count before and after, topic by topic.
- Question formats the exam doesn't use (yes/no questions for an MCQ-and-written exam).
- A question that doesn't match its answer.
- Definition before the term.
- Lost details: half of a fact, an argument, a unit.
- **Wrong or inconsistent numbers:** recompute every one in code.
- Filler that sounds helpful but repeats the card ("How to spot it" on every question: the student called it "automatic and not deliberate").
- Exclamation marks and hype ("Water is king!"), which the student never asked for. Keep it calm.

## Fix-only rounds

Never ask for the full text again: it is slow and every rewrite drops content. Send numbered issues and ask only for the changes (`REPLACE: … WITH: …`, `ADD TO: …`), then stitch them in yourself. Each REPLACE must match exactly once.

## When the writer is out of quota

Write it yourself in the same shape, and do the read-as-a-student pass with extra care: that pass is what made agy's second Week 9 draft good, not agy itself.
