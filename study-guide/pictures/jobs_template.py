# Copy to <course>/final-prep/tools/pictures/jobs.py, then: python3 gen.py <that folder>   (see reference/pictures.md)
# One picture per card (its story's everyday scene) + one for the Big Picture.
# (unit key, file, card id or "bp", scene, labels, caption, alt)
#   unit key: the module name after "wk": "06" -> wk06.py, "01_05" -> wk01_05.py (page folder wk01-05)
#   caption:  narrated by the read-along, so it says the idea in plain words (no "this picture shows")
STYLE = """Generate one image, wide 16:9 landscape.
Style: modern anime illustration, like a still from a high-quality anime film: crisp clean line art, cel shading, soft glowing light, vivid but gentle colours, a light and airy background. Keep the physics accurate. Any person is a friendly young anime-style student.
Clothing: everyone is dressed modestly. Women and girls wear long skirts or full-length trousers with long sleeves, everyday full-length home clothes, or a lab coat. No short skirts, no shorts, no sleeveless tops.
Scene: {scene}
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
