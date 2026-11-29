# study-guide

Make university exam study guides and summaries that a student can understand and practise from: one web page per unit, story-first concept cards, past-exam practice under each card, an end-of-unit cheat sheet, true/false, formula drill and shuffled practice, read-along audio and pictures. Agents load **[SKILL.md](SKILL.md)**.

The skill is built around three things the student asked for: **care for the student, no rushing, organization**. Its center is one moment in the SCI201 final guide, when a guide that passed every check but was "very hard to read" became "very good" by being rewritten as a student needs to read it ([reference/core-moment.md](reference/core-moment.md)).

| Folder | What |
|---|---|
| `reference/` | the core moment, the full feedback log, the card, shapes per course, exam analysis, holes check, speech, pictures, writer AIs, companion pages |
| `builder/` | the page builder with its checks (`build.py`, `speech.py`, `course.json`, example unit `wk01.py`, phone and narration tools) |
| `pictures/` | Gemini picture generation and placement, modest clothing built into the prompt |
| `templates/STATE.md` | the per-course progress file |

It works with the [`read-along`](../read-along), [`flooki-exam`](../flooki-exam), [`browser-use`](../browser-use), [`agy-co-developer`](../agy-co-developer) and [`user-writer-in-browser`](../user-writer-in-browser) skills. The guides themselves are in github.com/Y3FAI/y3f under `2026-fall/<course>/`.

## Where it came from

Written on 29 Nov 2026 from:

- the fall 2026 midterm guides (MATH251, STAT101, SCI201, IT241, ENG103; October), which were the `exam-study-guide` skill;
- the IT241 unit summaries (November), which were the `make-study-summary` skill;
- the SCI201 final guide built with agy on 28 Nov (Weeks 9–13), including the core moment, and finished on 29 Nov (Weeks 1–5 and 6);
- the student's own messages throughout.

Both older skills are retired; their content lives on here.
