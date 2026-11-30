# The card and the unit page

This is the shape the student called "very good" (SCI201 final, Nov 2026) and studied from for every unit. It is the default for **formula and understanding courses** (physics, statistics, math with concepts). Information-heavy courses use a different shape (`shapes.md`). Even here, **every part is optional**: give each card only the parts its content needs.

The builder (`builder/`) renders exactly this. Field names below are the unit module's keys.

## One page per unit, top to bottom

1. **Title, chapter line, a short "how to study this page" note, contents.**
2. **The Big Picture** (`big_picture`): the whole unit as **one everyday story in 2–4 plain parts**, before any formula.
   - Weeks 9–13 used a pot of water on a stove, a car engine, a swing, a stadium wave, sunbeams through a doorway.
   - "Do not memorise formulas yet, just see how the parts fit together."
   - Optional picture (`img`).
3. **One card per concept** (`cards`), in learning order. Each card defines its own words (below).
4. **End of unit:**
   - **Cheat sheet** (`cheat`): every concept on one screen: what the question asks, what to use, what to watch. Voiced.
   - **Key values** (`constants`): constants, prefixes, unit equalities. Voiced.
   - **True or false** (`tf`): 10–16 statements written the way the exam writes them, in topic order, each with a one-line why. Silent. Only if the exam has true/false.
   - **Pick the right formula** (`drill`, `F`): 6–11 questions; the student picks the formula without solving. Choices shuffle. Silent.
   - **Full practice** (`full_practice`): every remaining past-exam question, shuffled on every visit, with "Shuffle & reset". Silent.
5. **A floating formula drawer** with every formula of the unit and its plain line.

## The card, in render order

| Part | Field | What it is for |
|---|---|---|
| Title | `title` | the concept, in words; a combined page adds "(Week N)" |
| Picture | `img_top` | optional anime picture of the story's scene (`pictures.md`) |
| Story | `story` | the everyday scene, then the idea, **one sentence per line** |
| Points | `points` | the 2–4 facts to hold while solving, each with a **bold lead** |
| Memory line | `memory` | one line to remember |
| Diagram | `pic` | optional SVG + a caption that is voiced |
| Formulas | `formula` | `(tex, badge, plain line)` |
| Symbols | `key` | each symbol in words, with its unit |
| Rules | `rules` | at most 3 short guards: units, signs, which value |
| Table | `table` | only for a real side-by-side comparison (electric vs magnetic force) |
| Spot table | `spot_table` | "what the question gives" → "what to use", only where choosing is the skill |
| Trap | `trap_note` | one real mix-up, only where one exists |
| Worked examples | `worked` | the method, then one example solved |
| Definitions | `definitions` (unit level, keyed by card id) | a small box with this card's words, at the end of the card right before Try it |
| Try it | `tries` | 2–5 questions right under the card, silent |

### Story

- **Open on a scene the student has lived:** a spoon and a bowl of water in the sun, a kettle and a phone charger on one socket, holiday lights going dark when one bulb breaks, a fridge magnet and a paper clip.
- **Then name the idea** in the story's terms: "Physics measures this in two ways:".
- **One thought per line,** under ~35 words. No formula inside a sentence unless it is one short symbol.
- **An analogy that relates, not one that decorates.** STAT101 rejected decorative metaphors ("picture a pie", "a bar to clear"): they hid what the thing is. A scene that shows the same behaviour (water flowing in pipes for current) is what worked. When in doubt, say what the thing is, directly.

### Points and memory line

- Points are facts, each with a bold lead: "**Potential is a scalar:** it has a size and a sign, but no direction."
- No arrows anywhere. Write the relation: "becomes", "so", "points from … to …".
- The memory line is one sentence the student can say aloud before the exam: "Series: just add, bigger than the biggest. Parallel: add the reciprocals, smaller than the smallest."

### Formulas

- **Formulas come after the story and the points, never before.**
- **Each formula gets one plain line** saying what it does (student, 28 Nov: "formulas in all guides lack direct explanation … what is this, what it does"). A bare equation forces the reader to translate the math every time.
- **State laws directly as formulas.** When a law has a formula form, show it, even if the slides state it in words (student, 29 Nov: "i still did not see clear formula that state both laws as direct"). Example: First Law \(\Delta E_{\text{int}} = Q + W\); Second Law \(W_{\text{eng}} < |Q_h|\), \(e < 100\%\); "cold to hot needs \(W > 0\)".
- **Badges:** only `memorise`, on formulas the exam's sheet does not print. The student removed every "likely on sheet" tag as noise.
- Rearranged forms go in the same box, split with `\qquad` so they wrap on a phone.

### Symbols and rules

- Each symbol in words with its unit: "**d:** gap between the plates, in metres: change centimetres or millimetres first."
- Don't put the unit's symbol in brackets after its name ("in ohms (Ω)"): the voice reads both, "in ohms, ohms".
- Rules: at most 3, each a guard that loses marks when missed ("Change the gap into metres first", "Never add 273.15 to a temperature change").

### Spot table and trap

- **Only where they are real.** The student removed 97 automatic "How to spot it" lines: "some just about knowing the thing, this feels automatic and not deliberate". Keep spot tables where picking the formula is the skill, and clues only on questions with a hidden trap.
- A trap note names one mix-up the exam actually exploits ("Kinetic energy is never negative, so an option like −10⁻² J is a trap").

### Worked examples

The order the student asked for (28 Nov: "we should see question first than get How to solve"):

1. **The question,** standing alone like an exam question.
2. **"How to solve any question like this":** 2–4 general steps that work for **any** question of this type, not just this one (STAT101: "do not over optimize for this question").
3. **What we know:** the given values, converted (5.0 mm = 0.005 m).
4. **Working:** short display lines with units. A line too wide for a phone is split: the substitution on one line, the result on the next.
5. **Answer.**
6. **Watch out:** the one-line trap for this type.

Every numeric example has `check=lambda: …`; the build recomputes it. Use the slide's own examples where they are correct; when a slide example is wrong (it states α = 0.004 but computes with 0.0043), write your own clean one instead.

### Try it (questions)

- 2–5 per card, right under it; every past-exam question for that concept goes on the card or in full practice, **exactly once** (the build checks).
- Questions stand alone: never "the slide's example", "the figure", "section 1.12".
- Explanations are quick: the reason in one or two lines, the working as one formula (`fu`). Label sources "Past exam" or "Homework", never a tool or bank name.
- Keep the past exam's own numbers and choices; recompute every key in code (`check`). Fix a broken key minimally and tell the student.


### Definitions inside the card

- `definitions=[(card_id, [(term, meaning), …]), …]` in the unit module. Each card shows its own group in a box at its end, after the worked examples and right before Try it; each line is voiced "term: meaning".
- **What the slides define, in the slides' own words.** A word the slides *use* without defining (reservoir, isothermal, medium, normal) gets one plain line that fits how the slides use it. Units, symbols and laws count too. One or two sentences each.
- **Not one list at the top of the page.** The first version (29 Nov) put every group in a Definitions section after the Big Picture; the student: "why is Definitions placed on top of the study guide, they should be part of each related section when needed, this bad".
- **Not in the middle of the card either.** The second version (30 Nov) put the box after the story, before the points and formulas; the student: "placing dif in middle of card some times rune the flow of card, we should place them at end before practice". The story, points, formulas and worked example read as one flow; the box closes the card as a lookup, before the student practises.
- The build stops on an unknown card id, a card with two groups, an empty group or meaning, or a term listed twice.
## Combined pages (several units on one page)

When only part of the exam comes from some units (SCI201: about 30% of the final from Weeks 1–5), make one **high-yield** page:

- only the concepts with evidence (priority SS and S, plus what they depend on); say what was left out and why;
- one concept per card, titled "(Week N)", in week order;
- `curated=True`, `label="Weeks 1–5"`, `slug="wk01-05"`; questions pulled from the bank by key with a small helper, so stems and options are copied, not retyped;
- past questions chosen for the concepts kept (SCI201 Weeks 1–5: 73 of 139), each placed once; `curated=True` tells the build not to demand the whole bank. The full bank stays available as practice exams elsewhere.

## Look and reading

- Easy Study Summary look: light page, generous line height and vertical space, dark mode, a wide calm column.
- Formula boxes stand out (the student asked for bold red formulas on another guide; the SCI201 look uses the accent box).
- **Phone first:** check at 390 px wide. The page must never scroll sideways; a formula wider than its box gets split.
- Few labels: the card's sub-headings are only "In plain words", "The formula", "Important rules" and "How to spot this on an exam" (when a spot table exists). No extra labels such as "The idea" or "Symbol / Means".
- Diagrams: inline SVG with CSS variables so they work in light and dark; labels at least ~14 px at phone width; check every one in both themes.
