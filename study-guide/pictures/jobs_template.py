# Copy to <course>/final-prep/tools/pictures/jobs.py, then: python3 gen.py <that folder>   (see reference/pictures.md)
# One picture per card (its story's everyday scene) + one for the Big Picture.
# (unit key, file, card id or "bp", scene, labels, caption, alt)
#   unit key: the module name after "wk": "06" -> wk06.py, "01_05" -> wk01_05.py (page folder wk01-05)
#   caption:  narrated by the read-along, so it says the idea in plain words (no "this picture shows").
#             gen.py also sends it to Gemini as {idea}: the point the picture must teach.
#   scene:    the physics is the subject; start with "No people." unless the story needs a person, and then keep them small
STYLE = """Generate one image, wide 16:9 landscape.
Purpose: this picture teaches one physics idea to a university student. The idea: {idea}
The picture must make that idea obvious at a glance, before anyone reads the caption. The physics is the subject: draw it large, in the centre, exactly as described (arrows, motion lines, before and after, side-by-side comparisons). Leave out anything that does not help the idea.
Scene: {scene}
People: draw only the people the scene names, small and secondary, never the focus. No extra people, no onlookers, no crowds unless named. Anyone shown wears loose full-length clothes: long sleeves, and full-length trousers or an ankle-length skirt.
Style: clean modern anime illustration with crisp line art, cel shading and soft light; a simple, uncluttered background; physically accurate.
Labels: write only these short labels in clean sans-serif English, spelled exactly: {labels}. No other text, no watermark."""

JOBS = [
    ("01", "01-big-picture.jpg", "bp",
     "two small scenes left to right, joined by a gentle glowing arrow. 1) A car on a straight road between two city signs, a clock above it. "
     "2) A student holding a light bag of feathers in one hand and a heavy brick of the same size in the other.",
     '"How far per hour", "How much mass per space"',
     "Both ideas in this unit divide one quantity by another: distance per hour, and mass per cubic metre.",
     "A car between two cities, and a student holding a bag of feathers and a brick of the same size"),
    ("01", "02-speed.jpg", "u1-speed",
     "side view of a small car on a straight road between two city signs 120 km apart, a clock above each sign showing a 2-hour difference.",
     '"120 km", "2 hours", "60 km/h"',
     "The car covers 120 kilometres in 2 hours, so on average it goes 60 kilometres every hour.",
     "A car on a road between two cities with clocks showing a two-hour trip"),
]
