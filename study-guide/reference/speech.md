# Read-along: what the voice says

Use the `read-along` skill for setup, voicing, rendering and publishing. This page covers what is specific to study guides. The builder's `speech.py` turns each narrated element's math and units into words (`data-say`); `speech_fix.json` overrides single lines.

## What is narrated

- **Voiced, in screen order:** headings, the Big Picture, story, points, memory line, diagram captions, picture captions, formulas and their plain lines, symbol rows, rules, tables, spot tables, traps, worked examples, cheat sheet, key values.
- **Silent:** the how-to-study note, contents, badges, every practice set (Try it, true/false, drill, full practice), the formula drawer.
- **Content only.** Never provenance ("this came from the 2024 exam"), tags or meta-talk.
- **Read what is shown.** `data-say` only turns symbols into words; it never swaps in a different sentence. True/false read aloud (on pages where it is narrated): the statement, then "True." or "False.", then why.

## Spoken forms that worked

- **Units by name, plural after a number or a power of ten:** "20 microcoulombs", "5.5 times 10 to the negative 17 newtons", "1 volt equals 1 joule per coulomb" (singular after 1).
- **Compound units:** "newton metres squared per coulomb squared", "ohm metres", "coulomb metres", "volts per metre", "per degree Celsius" for (°C)⁻¹.
- **Degrees:** "°C" and "°F" with no number before them are "degrees Celsius" and "degrees Fahrenheit", never "degrees C".
- **Greek and operators:** "delta V", "epsilon", "rho", "the sum of", "the square root of …", "sine of theta".
- **Grouping:** "R 1 times R 2, all divided by the quantity R 1 plus R 2".
- **Abbreviations Kokoro mangles:** "emf" is said as one syllable; write the spoken form "E M F". Spell course codes ("S C I 201").
- **Lone letters:** a lowercase variable `a` is read "uh"; a subscript `a` was read "acceleration" (V_a became "V acceleration"). Use capitals (V_A, V_B) or rename.

## Wording that reads badly aloud (fix the page text, not just the voice)

- **A number-unit used as an adjective:** "a 12 V battery" is voiced "a 12 volts battery". Write "a battery of 12 V", "a load of 3 Ω", "a charge of +3 µC".
- **A symbol in brackets after its name:** "in ohms (Ω)" is voiced "in ohms, ohms". Drop the bracket.
- **Abbreviations in prose:** "check m vs mm", "change cm into m". Write the words: "metres against millimetres".
- **"+273.15" in prose** is voiced "positive 273.15". Write "add 273.15".
- **Ending a line on a lone letter** ("… over E."): recognizers miss it. End on a word.

## The process

1. Build, then `plan`, then **read the whole spoken script** (`~/.cache/read-along/<slug>/spoken_script.txt`) as a listener. Grep it for: "acceleration", "volts battery", lone "N", "degrees C", "in in", doubled words, "positive" before a number.
2. Fix wording in the unit module or a rule in `speech.py`.
3. **After any change to `speech.py`, prove the other units did not change:** dump every unit's spoken lines before and after (`builder/tools/says.py`) and diff. Each changed line must be re-voiced, so accept a change in other units only when it is an improvement, and then re-render those units too.
4. `voice` (only new lines), `render`, read `report.json`: separate false alarms (homophones, "W eng" heard as "W and") from real misreadings; fix only the real ones.
5. `publish` (with `--force` when only false alarms remain). A page rebuild drops the player: run `publish` again.
6. Audio goes to R2 (`publish.mode: r2`), never into the repo.
