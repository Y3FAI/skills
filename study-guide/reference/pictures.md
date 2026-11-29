# Pictures

Two kinds, for two jobs.

- **SVG diagrams** explain geometry and mechanism: field lines between plates, series vs parallel paths, a charge's circular orbit, a heat engine's flows. They are part of the card (`pic`).
- **Anime pictures** make the story's everyday scene concrete and the page enjoyable: a spoon and a bowl of water in the sun, a car engine with heat in and waste out, an ambulance siren. One per card (`img_top`) and one for the Big Picture. The student loved them ("so good"), and asked for a **modern anime style**.

Pictures only add. They never replace text, and the guide must be complete without them. Content quality comes first: once, mid-build, the student stopped picture generation entirely ("lets focus on making the study guide in high quality and use svg when need") and only brought it back later.

## Modest clothing, always

The student asked for this explicitly (29 Nov 2026): short skirts are a sensitive issue in their country.

- Every prompt says it (it is built into `pictures/jobs_template.py`'s STYLE): women and girls wear long skirts or full-length trousers with long sleeves, full-length home clothes, or a lab coat. No short skirts, shorts or sleeveless tops.
- **Check every image for it,** like any other error. Regenerate any picture that breaks it, including older guides' pictures.

## SVG diagrams

- Inline `<svg class="pic" viewBox=…>` with `role="img"` and an `aria-label` that states the idea.
- Colours only through the page's CSS variables (`var(--accent)`, `var(--bad)`, `var(--good)`, `var(--soft)`, `var(--note-bg)`…), so light and dark both work.
- **Text size:** at 390 px a 600-wide viewBox scales to about half, so 12 px labels end up near 6 px. Use about 14–16 px in the viewBox, or a narrower viewBox.
- Labels never sit on top of other marks (a "v" label over a field cross was a real miss). Leave clear space.
- **Check the physics in the drawing:** direction of force (q v × B), which plate is positive, which way current flows.
- The caption is narrated: say the idea in plain words, not "this diagram shows".
- Screenshot every SVG at phone width in light and dark (`builder/tools/phone.mjs`), and look at each one.

## Anime pictures with Gemini

Made with Gemini in a logged-in Firefox-family browser through the browser-use skill's BiDi driver (`gemini.sh` and `gen.py` work with any of them).

- **Prefer plain Firefox** (student, 29 Nov: "can you use firefox"). It is signed in to Gemini and is not the student's main browser, so it can be opened with `open -a Firefox --args --remote-debugging-port 9222` without closing anything they are using. Zen, their main browser, would have to be quit and reopened.
- **Ask first** anyway before launching or restarting a browser with remote control on.
- Write the jobs in the course's folder (copy `pictures/jobs_template.py` to `<course>/final-prep/tools/pictures/jobs.py`): unit key, file, card id, scene, labels, caption, alt.
  - **Scene** = the card's own story scene, described concretely: side view, what moves where, which way arrows point, counts ("exactly 12 rungs").
  - **Labels:** few and short, spelled exactly.
- Run `python3 pictures/gen.py <that folder>`: one new chat per unit, the Gemini tab brought to the front before every send (or typing silently fails), the picture taken through a canvas, up to 4 tries, saved as JPEG.
- Gemini often errors or refuses ("having a hard time fulfilling"): retry; then simplify the prompt (drop insets, fewer labels).
- **Look at every picture before placing it.** Real rejects: a two-headed arrow on a one-way wave; the normal drawn along the boundary; Doppler waves bunched behind the vehicle; ladder rungs numbered skipping 4; a "2r" arrow starting at r; mass and length labels contradicting the text; a stereotyped body (heavier rider drawn as an adult beside a child); short skirts.
- Place them with `python3 pictures/place.py <pictures folder> <guide folder>`: it copies into `wkNN/img/` and adds `img_top=(file, caption, alt)` to the card (or `img=` to the Big Picture). Then rebuild, re-plan and voice the new captions.
