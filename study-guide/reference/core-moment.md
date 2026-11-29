# The core moment: content, not CSS

This is the single most important lesson in this skill. Read it before writing any card.

## What happened

SCI201 final guide, Week 9, built with agy (Gemini) on 28 Nov 2026.

1. **First build.** The checks passed: every past-exam question was placed, every number was recomputed. The student said: "the issue is, its very hard to read."
2. **The CSS pass.** The student asked for the look of a summary they liked. agy restyled the page: same fonts, spacing and colours as the template. **It did not help.** The text was the problem, not the style.
3. **The turn.** The student wrote this (shortened):

   > never use → its hard to understand and its confusing … review [this Big Picture paragraph] as a student, this overload information, does it look easy to read and understand … you should have broken it into something like minimal paragraph broken line by line for ease of reading … is the wording clear, do we need to give student example or analogy so [they] can relate to the concepts and understand them deeply, carefully consider each card, do not rush

4. **The rewrite.** agy went back to a page the student already liked (the STAT101 Final Exam Study Summary: hypothesis testing explained with a car's fuel mileage). Then it rewrote every card's *content model*, not its styling.
5. The student's next message: **"very good"**. Every later unit copied that shape. The student's later fixes were small ("How to solve" after the question, a plain line under each formula, no filler "How to spot it" lines).

## Before and after, one card

**Before** (step 155). One dense paragraph, then rules:

```python
idea=(
    "Different objects take different amounts of heat to warm up by 1 °C. **Heat capacity** describes one whole sample "
    "all at once. **Specific heat** divides out the mass so it describes the **material itself** — water has a huge "
    "specific heat (4186 J/kg·°C), so it heats up and cools down much more slowly than metals like gold or lead."
),
keep=[
    "**Whole object given (J/K or J/°C)?** Use heat capacity: no mass needed.",
    "**Mass + material given (g or kg)?** Use specific heat with mass.",
    ...
```

**After** (step 222). An everyday scene first, one thought per line, then the facts, then one line to remember:

```python
story=[
    "Leave a **metal spoon** and a **bowl of water** out in the summer sun.",
    "After ten minutes, the metal spoon is burning hot while the water is barely warm. Why? **Water needs much more energy** to raise its temperature by 1 °C than metal does.",
    "Physics measures this resistance to warming up in two closely related ways:",
],
points=[
    "**Heat capacity (C)** describes **one whole sample** at once. You do not need the mass.",
    "**Specific heat (c)** divides out the mass so it describes **the material itself** (per kg or per g).",
    "**Water** has the highest specific heat of any common material: **4186 J/(kg·°C)**.",
],
memory="No mass given? Use C. Mass given? Use m and c.",
spot_table=[
    ["Gives **heat capacity** in J/K and no mass", "Pick Q = CΔT."],
    ["Gives **mass**, **specific heat**, and temperatures", "Pick Q = mcΔT."],
],
```

The facts are almost the same. What changed is the **order** and the **load per line**:

| Before | After |
|---|---|
| The definition comes first, in one paragraph | An everyday scene the student has lived comes first |
| Three ideas in one sentence | One thought per line, under ~35 words |
| Formulas mixed into prose | Formulas only after the story and the points |
| "Spot" bullets with arrows | A two-column table: what the question gives, what to pick |
| A Big Picture of three formula-packed bullets | A pot-of-water story in three plain parts ("do not memorise formulas yet") |

## Why it worked

- **A first-time reader cannot hold a definition, a number and a formula at once.** The story gives them something to hold first, so the definition lands on something.
- **An everyday scene makes the idea theirs.** A spoon in the sun, an ambulance siren, a kettle: they already know what happens; the physics only names it.
- **Short lines are calm.** The student called the dense version "crammed". Line breaks did more for reading than any CSS.
- **Arrows are not words.** "A → B" makes the reader guess the relation (causes? becomes? implies?). Write the relation out.

## How to apply it every time

1. **Never stop at "the checks pass".** Checks find wrong numbers and missing questions. They cannot tell whether a tired student can follow a line.
2. **Do a separate read-as-a-student pass on every card**, after the first draft, as its own step:
   - read each line as someone meeting the topic for the first time;
   - is any line crammed (two ideas, a formula inside a sentence, over ~35 words)? split it;
   - is the wording plain and direct? would a student need to re-read it?
   - does the card need an everyday scene or analogy to relate to? (most formula and concept cards do; a pure fact card may not);
   - is there an arrow, a symbol or a term used before it is explained?
3. **Start from a page the student already liked.** Re-read it first and match its voice. The liked page is the standard, not the template.
4. **Fix the content, not the CSS,** when the student says "hard to read". Restyling is the tempting fix and it does not work.
5. **Take your time.** The turning prompt ended "carefully consider each card, do not rush". The rushed first build was the one that failed.
