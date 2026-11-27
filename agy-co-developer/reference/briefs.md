# Briefs that work

Copy one of these, fill in the parts in `<angle brackets>`, and save it as a file for `agy.py ask`. The helper adds the opening line itself: "use no tools", "read only" or "you may edit", plus "JSON only" when you pass a schema.

Each brief keeps to the same few rules:
- one job per ask;
- the material comes with line numbers or ids;
- what is already decided is said up front;
- the output is a fixed format;
- "real problems only".

---

## 1 · Context pack (the first ask of any role)

```
PROJECT
<2–3 lines: what it is, who uses it, what this work is for>

DECIDED (do not argue these again)
- <decision>: <one-line reason>
- ...

CONSTRAINTS
- <language/version, performance budget, style rules, what cannot change>

MATERIAL
<only the excerpts that matter, each with file:line or an id>

YOUR ROLE
<reviewer | advisor | ...>: <what you want from it, one sentence>

OUTPUT
<format; schema given separately, or "at most N bullets">
Report real problems only, each with evidence. Say "nothing found" when it is clean. No style comments unless asked.
```

## 2 · Follow-up in the same conversation

```
DECISIONS ON YOUR LAST ANSWER
1 accepted (fixed in <file:line>). 2 rejected: <reason>. 3 partly: <what was kept>.

WHAT CHANGED
<diff, or the new numbers; nothing else>

NEXT
<the one question or task>
```

---

## 3 · Second opinion / critic (a plan, analysis or decision), fresh conversation

```
Give a critical second opinion on the plan below before I build on it. Be specific and blunt.

PLAN
<the plan>

EVIDENCE IT RESTS ON
<data, counts, sources, test results>

ASK
1. Which parts are wrong or weakly supported by the evidence? Quote the part, and say why.
2. What is missing that would change the plan?
3. What would you do differently? Give numbered changes, each with its evidence and your confidence (high/medium/low).
Do not restate the plan. Do not suggest changes the evidence does not support.
```

## 4 · Code reviewer, fresh per piece (`--schema schemas/findings.json`)

```
INTENT
<what the change is meant to do, and the cases it must handle>

DIFF (with surrounding code; line numbers are the new file's)
<unified diff or the numbered code>

CONTRACT AND CONSTRAINTS
- <inputs it can assume, error handling expected, versions>

REVIEW
Find correctness bugs, edge cases, broken contracts and security problems. For each one, give the smallest input
or sequence that shows it, and the smallest fix. No style, naming or "consider" comments.
```

## 5 · Advisor: architecture or approach (`--schema schemas/advice.json`)

```
DECISION TO MAKE
<one sentence>

OPTIONS I SEE
A. <option>: <what it means here>
B. ...

CONSTRAINTS
<team size, timeline, scale, budget, things already built>

ALREADY DECIDED
<so it does not reopen them>

ASK
Recommend one option for THIS situation. Give the reasons, the risks, what the brief left out that would change your answer,
and what would change your mind.
```

## 6 · Optimizer

```
GOAL
<faster p95 / smaller bundle / fewer tokens / less memory>, target <number>.

CURRENT CODE
<excerpt with line numbers>

MEASUREMENTS
<profile output, timings, sizes; where the time actually goes>

CONSTRAINTS
<what must not change: API, output, dependencies>

ASK
Ranked ideas, biggest expected gain first. For each: what to change, the expected gain with a number or range,
the risk, and how to measure it. Skip ideas the measurements do not support.
```

Before keeping any idea, benchmark it yourself.

## 7 · Developer: a diff you apply (the cheapest and safest way)

```
TASK
<what to build or change, and the acceptance tests>

INTERFACES AND EXCERPTS
<signatures, types, the functions it touches, with line numbers>

RULES
<house style, no new dependencies, error handling, tests required>

OUTPUT
One unified diff against the excerpts above, then at most 5 lines on anything I must check.
No explanations of obvious code.
```

Apply the diff, run the tests, and review it like a pull request. For a bigger task, use `--edit` on a clean worktree instead:

```sh
git worktree add ../wt-agy -b agy/<task>
python3 $A ask dev task.md --edit ../wt-agy
git -C ../wt-agy diff        # review it like a PR; cherry-pick or merge only what passes
```

## 8 · Writer or explainer (text people will read), in one conversation per piece

```
READER
<who reads it, what they know, their language level>

FACTS YOU MAY USE (only these; do not add facts)
<numbered facts from the source>

FORMAT
<JSON shape or line codes; length per part; plain words, short sentences>

TASK
Write <part>. Nothing else.
```

The first turn can ask for understanding only: "Do not write yet. Explain the material back and list what is unclear." This catches misreadings before any text exists. Check every sentence against the facts before you use it.

## 9 · Fresh reader, always in a new conversation

```
You are <persona: a newcomer who knows nothing about X; English is your second language; honest when confused>.
You have ONLY the text below.
Read it sentence by sentence and report:
1. HOLES: where you had to accept something without understanding it. Quote the words, say what is missing,
   and how serious it is (BLOCKS / HARDER / SMALL).
2. WRONG OR MISLEADING statements.
3. HARD SENTENCES: idioms, two ideas in one sentence, sentences that are too long.
4. EXPLAIN BACK: the text in your own words in 5–8 sentences, then the part you could not explain.
Be strict, but do not invent problems.

TEXT
<the text>
```

## 10 · Checker with strict rules (format, consistency, narration, translations)

```
Check the numbered lines below against these rules. Flag a line ONLY when it breaks a rule.
RULES
1. <rule>
2. ...
Do not rewrite for style. For each flagged line, give the whole corrected line.
LINES
1. <line>
2. ...
```

Use a schema such as `{"findings": [{"line": int, "problem": str, "better": str}]}`. Keep every round's answer, and run the next round only on the lines that changed.
