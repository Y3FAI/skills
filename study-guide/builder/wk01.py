"""Example unit: shows every field the builder knows. Replace it with the course's own units (wk02.py, wk03.py, ...).

Run it:  python3 build.py 1      -> ./wk01/index.html

Card shape (the one the student liked, see reference/core-moment.md):
  story   one everyday scene the student already knows, one short sentence per line (under ~35 words), then the idea
  points  the 2-4 facts to hold while solving, each with a bold lead
  memory  one line to remember
  formula only after the story: (tex, "" or "memorise", one plain-words line that says what it does)
  key     each symbol in words with its unit
  rules   at most 3 short guards (units, signs, which value to use)
  spot_table / trap_note   only where a real exam trap exists, never on every card
  worked  general steps that work for ANY question of this type, the question, what we know, short working lines, answer, trap
  tries   2-5 questions right under the card; past-exam ones carry bank_source (the build checks each is placed once)
Every numeric answer gets a check= lambda: the build recomputes it and refuses to write the page if it fails.
"""
TF = ["True", "False"]

SVG_SPEED = """
<svg class="pic" viewBox="0 0 600 170" role="img" aria-label="A car drives 120 kilometres in 2 hours along a straight road, so its average speed is 60 kilometres per hour.">
  <line x1="60" y1="100" x2="540" y2="100" stroke="var(--soft)" stroke-width="3"/>
  <circle cx="60" cy="100" r="8" fill="var(--accent)"/>
  <circle cx="540" cy="100" r="8" fill="var(--accent)"/>
  <text x="60" y="80" text-anchor="middle" font-size="15" font-weight="700" fill="var(--accent-dark)">start</text>
  <text x="540" y="80" text-anchor="middle" font-size="15" font-weight="700" fill="var(--accent-dark)">2 hours later</text>
  <text x="300" y="128" text-anchor="middle" font-size="15" font-weight="700" fill="var(--good)">distance 120 km</text>
  <rect x="150" y="138" width="300" height="28" rx="8" fill="var(--note-bg)" stroke="var(--note-border)" stroke-width="1.5"/>
  <text x="300" y="157" text-anchor="middle" font-size="14" font-weight="700" fill="var(--accent-dark)">speed = 120 km / 2 h = 60 km/h</text>
</svg>
"""

TF_CHECK = [
    ("Speed", "Average speed is the total distance divided by the total time.", True,
     "**True.** \\(v = d/t\\) uses the whole trip, not one part of it."),
    ("Density", "Cutting a block of iron in half halves its density.", False,
     "**False.** Mass and volume both halve, so their ratio stays the same. Density belongs to the material."),
]


# Definitions: every word the cards use, grouped under the card that uses it, shown as a box at the end of that card.
# Slide definitions stay close to the slide's wording; a word the slides use without defining gets one plain line.
DEFS = [
    ("u1-speed", [
        ("Distance", r"How far something travels along its path, in metres or kilometres."),
        ("Average speed", r"\(v = d/t\), the total distance divided by the total time."),
    ]),
    ("u1-density", [
        ("Mass", r"How much matter an object has, in kilograms."),
        ("Volume", r"How much space an object takes up, in cubic metres."),
        ("Density", r"\(\rho = m/V\), the mass in each cubic metre of a material."),
    ]),
]


def week():
    cards = [
        dict(
            id="u1-speed",
            title="Average Speed",
            story=[
                r"A car drives from one city to the next, 120 km away, in 2 hours.",
                r"Some of the way it is fast, some of the way it is slow.",
                r"Its **average speed** asks one simple thing: how far did it go for each hour of driving?",
            ],
            points=[
                r"**Average speed** is the total distance divided by the total time.",
                r"**Units:** metres per second, or kilometres per hour. Keep distance and time in matching units.",
            ],
            memory=r"Speed is distance per unit of time: \(v = d/t\).",
            pic=(SVG_SPEED, r"The car covers 120 kilometres in 2 hours, so it averages 60 kilometres every hour."),
            formula=[
                (r"v = \frac{d}{t} \qquad d = vt \qquad t = \frac{d}{v}", "",
                 "Speed is distance divided by time. Rearrange for whichever one is missing."),
            ],
            key=[
                (r"v", r"Average speed, in metres per second."),
                (r"d", r"Total distance, in metres."),
                (r"t", r"Total time, in seconds."),
            ],
            rules=[r"**Minutes into seconds:** multiply by 60 before dividing."],
            worked=[
                dict(
                    steps=["Change the time into seconds.", r"Divide: \(v = d/t\)."],
                    ask=r"A runner covers \(1500\text{ m}\) in \(5\) minutes. Find the average speed.",
                    given=r"\(d = 1500\text{ m}\), \(t = 5 \times 60 = 300\text{ s}\).",
                    work=[r"\[v = \frac{d}{t} = \frac{1500}{300} = 5\text{ m/s}\]"],
                    trap="Dividing by 5 instead of 300 seconds gives 300, sixty times too big.",
                    answer=r"\(v = 5\text{ m/s}\).",
                    check=lambda: 1500 / 300 == 5,
                ),
            ],
            tries=[
                dict(stem=r"A bus travels \(90\text{ km}\) in \(1.5\text{ h}\). What is its average speed?",
                     opts=[r"\(60\text{ km/h}\)", r"\(135\text{ km/h}\)", r"\(45\text{ km/h}\)", r"\(90\text{ km/h}\)"], ans=0,
                     why=r"\(v = 90/1.5 = 60\text{ km/h}\).", fu=r"v = \frac{90}{1.5} = 60\text{ km/h}", src="Practice",
                     check=lambda: 90 / 1.5 == 60),
                dict(stem="Average speed uses the total distance and the total time of the whole trip.", opts=TF, ans=0,
                     why="**True.** Not the speed at one moment.", src="Practice"),
            ],
        ),
        dict(
            id="u1-density",
            title="Density",
            story=[
                r"Pick up a bag of feathers and a brick of the same size.",
                r"The brick is far heavier, because more mass is packed into the same space.",
                r"**Density** measures that packing: how many kilograms sit in each cubic metre.",
            ],
            points=[
                r"**Density belongs to the material,** not to the size of the piece.",
                r"**Units:** kilograms per cubic metre. Water is about \(1000\text{ kg/m}^3\).",
            ],
            memory=r"Density is mass per volume: \(\rho = m/V\).",
            formula=[
                (r"\rho = \frac{m}{V} \qquad m = \rho V", "memorise",
                 "Density is mass divided by volume. Multiply density by volume to get the mass."),
            ],
            key=[
                (r"\rho", r"Density, in kilograms per cubic metre."),
                (r"m", r"Mass, in kilograms."),
                (r"V", r"Volume, in cubic metres."),
            ],
            trap_note=r"Halving a block halves its mass **and** its volume, so the density does not change.",
            worked=[
                dict(
                    steps=["Write down the mass and the volume.", r"Divide: \(\rho = m/V\)."],
                    ask=r"A block has a mass of \(5.4\text{ kg}\) and a volume of \(0.002\text{ m}^3\). Find its density.",
                    given=r"\(m = 5.4\text{ kg}\), \(V = 0.002\text{ m}^3\).",
                    work=[r"\[\rho = \frac{m}{V} = \frac{5.4}{0.002} = 2700\text{ kg/m}^3\]"],
                    trap="Do not multiply. Mass divided by volume gives density.",
                    answer=r"\(\rho = 2700\text{ kg/m}^3\).",
                    check=lambda: abs(5.4 / 0.002 - 2700) < 1e-9,
                ),
            ],
            tries=[
                dict(stem=r"A stone of mass \(3\text{ kg}\) has a volume of \(0.001\text{ m}^3\). What is its density?",
                     opts=[r"\(3000\text{ kg/m}^3\)", r"\(0.003\text{ kg/m}^3\)", r"\(300\text{ kg/m}^3\)", r"\(3\text{ kg/m}^3\)"], ans=0,
                     why=r"\(\rho = 3/0.001 = 3000\text{ kg/m}^3\).", src="Practice", check=lambda: abs(3 / 0.001 - 3000) < 1e-9),
                dict(stem="Cutting a block of wood in half halves its density.", opts=TF, ans=1,
                     why="**False.** Mass and volume both halve, so the density stays the same.", src="Practice"),
            ],
        ),
    ]
    F = dict(v=r"v = \frac{d}{t}", rho=r"\rho = \frac{m}{V}", d=r"d = vt", m=r"m = \rho V")
    drill = [
        dict(stem=r"A train goes \(200\text{ km}\) in \(2.5\text{ h}\). Find its **speed**.", f=["v", "rho", "d", "m"], ans=0,
             clue="Distance and time are given.", why=r"Use \(v = d/t\)."),
        dict(stem=r"A tank holds \(2\text{ m}^3\) of oil of density \(900\text{ kg/m}^3\). Find the **mass**.", f=["rho", "m", "v", "d"], ans=1,
             clue="Density and volume are given; the mass is missing.", why=r"Use \(m = \rho V\)."),
    ]
    cheat = [
        dict(ask="Speed", use=r"\(v = d/t\)", watch="Time in seconds."),
        dict(ask="Density", use=r"\(\rho = m/V\)", watch="Belongs to the material, not the size."),
    ]
    constants = [("Water density", r"\(1000\text{ kg/m}^3\)")]
    full_practice = [
        dict(stem=r"A cyclist rides \(12\text{ km}\) in \(0.5\text{ h}\). Average speed?", opts=[r"\(24\text{ km/h}\)", r"\(6\text{ km/h}\)", r"\(12\text{ km/h}\)", r"\(0.04\text{ km/h}\)"],
             ans=0, why=r"\(12/0.5 = 24\text{ km/h}\).", src="Practice", check=lambda: 12 / 0.5 == 24),
    ]
    return dict(
        num=1,
        title="Speed and Density",
        chapter="Example unit",
        big_picture=dict(
            title="Two Ways of Asking 'How Much per One?'",
            intro=[r"Both ideas in this unit divide one quantity by another."],
            parts=[("Part 1", "Speed", r"How far for each second."), ("Part 2", "Density", r"How much mass in each cubic metre.")],
            closing=r"**That is the whole unit.** Each topic below starts from an everyday scene, then the formula, a worked example and practice.",
        ),
        cards=cards, F=F, drill=drill, cheat=cheat, constants=constants, full_practice=full_practice, tf=TF_CHECK, definitions=DEFS,
    )
