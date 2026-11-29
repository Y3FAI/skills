"""Spoken forms for the SCI201 final-guide read-along: on-screen text and TeX -> words the voice can say.

The voice reads what is on screen, in screen order. These functions only turn math, units and symbols into words:

    say_html(fragment)  HTML with \\( .. \\) / \\[ .. \\] math -> one spoken line
    tex_say(tex)        one TeX formula -> words ("Q equals m c delta T")
    text_say(text)      plain text with units and signs -> words ("4186 joules per kilogram degree Celsius")
    FIX                 exact spoken line -> better spoken line (fixes after reading the spoken script), speech_fix.json

    python3 speech.py 'Q = mc\\Delta T'      # try one formula
"""
import html, json, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent
FIXFILE = HERE / "speech_fix.json"
FIX = json.loads(FIXFILE.read_text()) if FIXFILE.exists() else {}
# what the read-along planner refuses, plus symbols the voice would garble
FORBIDDEN = re.compile(r"[⟦⟧$\\^_{}/()\[\]<>=*+`|~→↔←·–−—×≈°±∞§•√…%&#Δσ²³₀-₉]")

# ---------------- units ----------------
UNIT = {"J": "joules", "kJ": "kilojoules", "MJ": "megajoules", "cal": "calories", "kcal": "kilocalories", "Cal": "food Calories",
        "BTU": "B T U", "K": "kelvin", "°C": "degrees Celsius", "°F": "degrees Fahrenheit", "kg": "kilograms", "g": "grams",
        "lb": "pounds", "m": "metres", "cm": "centimetres", "mm": "millimetres", "km": "kilometres", "mL": "millilitres",
        "m³": "cubic metres", "m²": "square metres", "Pa": "pascals", "kPa": "kilopascals", "atm": "atmospheres", "W": "watts",
        "kW": "kilowatts", "s": "seconds", "min": "minutes", "h": "hours", "N": "newtons", "Hz": "hertz", "kHz": "kilohertz", "rad": "radians",
        # electricity and magnetism (Weeks 1-5)
        "V": "volts", "mV": "millivolts", "kV": "kilovolts", "A": "amperes", "mA": "milliamperes", "C": "coulombs",
        "µC": "microcoulombs", "nC": "nanocoulombs", "pC": "picocoulombs", "F": "farads", "mF": "millifarads",
        "µF": "microfarads", "nF": "nanofarads", "pF": "picofarads", "Ω": "ohms", "mΩ": "milliohms", "kΩ": "kilohms",
        "T": "tesla", "mT": "millitesla", "µT": "microtesla", "Wb": "webers"}
PER = {"kg": "kilogram", "g": "gram", "K": "kelvin", "°C": "degree Celsius", "°F": "degree Fahrenheit", "h": "hour", "s": "second",
       "m": "metre", "m²": "square metre", "m³": "cubic metre", "mol": "mole", "lb": "pound", "mL": "millilitre", "s²": "second squared",
       "C": "coulomb", "A": "ampere", "V": "volt"}
ONE = {"joules": "joule", "kilojoules": "kilojoule", "calories": "calorie", "kilocalories": "kilocalorie", "food Calories": "food Calorie",
       "degrees Celsius": "degree Celsius", "degrees Fahrenheit": "degree Fahrenheit", "kilograms": "kilogram", "grams": "gram",
       "pounds": "pound", "metres": "metre", "millilitres": "millilitre", "cubic metres": "cubic metre", "watts": "watt",
       "seconds": "second", "minutes": "minute", "hours": "hour", "newtons": "newton", "pascals": "pascal", "radians": "radian",
       "volts": "volt", "amperes": "ampere", "coulombs": "coulomb", "farads": "farad", "ohms": "ohm", "webers": "weber",
       "millivolts": "millivolt", "kilovolts": "kilovolt", "microcoulombs": "microcoulomb", "nanocoulombs": "nanocoulomb",
       "microfarads": "microfarad", "nanofarads": "nanofarad", "picofarads": "picofarad", "milliohms": "milliohm",
       "kilowatts": "kilowatt", "milliamperes": "milliampere", "kilohms": "kilohm", "millifarads": "millifarad", "picocoulombs": "picocoulomb"}
U_ATOM = r"(?:mΩ|kΩ|Ω|µC|nC|pC|µF|nF|pF|mF|mV|kV|mA|mT|µT|Wb|kJ|MJ|kcal|cal|Cal|BTU|kg|km|cm|mm|mL|m³|m²|kPa|Pa|atm|kW|kHz|Hz|rad|min|°C|°F|J|K|g|lb|m|W|s|h|N)"
U_DEN = r"(?:kg|g|K|°C|°F|h|s²|s|m³|m²|mL|m|mol|lb|C|A|V)"
# J/(kg·°C), J/(g · °C), cal/(g·°C), J/K, J/°C, J/kg, km/h
U_COMPOUND = re.compile(rf"(?<![\w°])({U_ATOM}|V|A|C|F|T)\s*/\s*(?:\(\s*({U_DEN})\s*[·⋅*]\s*({U_DEN})\s*\)|({U_DEN}))(?![\w])")
NUM = r"[−+-]?\d[\d,]*(?:\.\d+)?"
U_AFTER_NUM = re.compile(rf"({NUM})\s*({U_ATOM})(?![\w/²³])")
U_AFTER_NUM_E = re.compile(r"(?<![\w.,])([−+-]?\d+(?:\.\d+)?)\s*(V|A|C|F|T)(?![\w/²³·])")


def compound(m):
    top = UNIT[m.group(1)]
    den = f"{PER[m.group(2)]} {PER[m.group(3)]}" if m.group(2) else PER[m.group(4)]
    return f"{top} per {den}"


def num_unit(m):
    n, u = m.group(1), UNIT[m.group(2)]
    if re.fullmatch(r"[+-]?1(?:\.0+)?", n.replace("−", "-")):
        u = ONE.get(u, u)
    return f"{n} {u}"


# ---------------- plain text ----------------
def text_say(s):
    s = html.unescape(s)
    s = s.replace("\u00a0", " ").replace("’", "'").replace("‘", "'").replace("“", "").replace("”", "").replace('"', "")
    s = re.sub(r"(\d)\s*[–-]\s*(\d)(?![\d.]*\s*[A-Za-z]*\s*=)", r"\1 to \2", s) if "–" in s else s
    s = re.sub(r"(\d+(?:\.\d+)?\s*(?:K|°C|J|kJ|kg|g))\s+/\s+(?=\d)", r"\1 and ", s)              # a 500 K / 300 K engine
    s = re.sub(r"(?<=[A-Za-z*])\s+/\s+(?=[A-Za-z*])", " or ", s)                               # electricity / a compressor
    s = s.replace("—", ", ").replace("–", ", ")
    s = re.sub(r"°\s*([CF])\b", r"°\1", s)
    s = re.sub(r"m\^?3\b", "m³", s); s = re.sub(r"m\^2\b", "m²", s)
    s = re.sub(r"°C\s+(and|or)\s+K\b", r"°C \1 kelvin", s)
    s = re.sub(r"(?<!\d)(?<!\d\s)(?<!per )(?<![·⋅/])°F\b", "degrees Fahrenheit", s)                                   # (°C, °F, K): no number before it
    s = re.sub(r"(?<!\d)(?<!\d\s)(?<!per )(?<![·⋅/])°C\b", "degrees Celsius", s)
    s = s.replace("μ", "µ")
    s = re.sub(r"\b[Ee][Mm][Ff]\b", "E M F", s)                                              # Kokoro says "emf" as one syllable
    s = re.sub(r"N\s*[·⋅]\s*m²\s*/\s*C²", "newton metres squared per coulomb squared", s)
    s = re.sub(r"(?<![\w])Ω\s*[·⋅]\s*m\b", "ohm metres", s)
    s = re.sub(r"(?<![\w])C\s*[·⋅]\s*m\b", "coulomb metres", s)
    s = re.sub(r"(?<![\w])N\s*/\s*\(\s*A\s*[·⋅]\s*m\s*\)", "newtons per ampere metre", s)
    s = U_COMPOUND.sub(compound, s)
    s = re.sub(r"(?<![\d.])1 (volts|coulombs|amperes|ohms|webers) per\b", lambda m: "1 " + ONE[m.group(1)] + " per", s)   # 1 V/m
    s = re.sub(r"(?<![\d.])1 (joules|newtons|coulombs) per (coulomb|second)\b", lambda m: "1 " + ONE[m.group(1)] + " per " + m.group(2), s)       # 1 J/C, 1 N/C
    s = U_AFTER_NUM_E.sub(num_unit, s)
    s = U_AFTER_NUM.sub(num_unit, s)
    s = re.sub(r"\b(grams|kilograms|metres|joules) (piece|block|sample|bar|cube|chunk|ball|lump|bottle)\b",
               lambda m: ONE.get(m.group(1), m.group(1)) + " " + m.group(2), s)                       # a 59.7 gram piece
    s = re.sub(r"\b(volts|amperes|ohms|watts|microfarads|kilovolts) (battery|resistor|bulb|light bulb|heater|source|line|"
               r"power supply|supply|toaster|kettle|generator|cell|capacitor|lamp|current|charge)\b",
               lambda m: ONE.get(m.group(1), m.group(1)) + " " + m.group(2), s)                       # a 12 volt battery
    s = re.sub(r"(?<![\w])Ω(?![\w])", " ohms ", s)
    s = s.replace("µ", "micro")
    pair = r"(kg|g|kJ|J|kcal|cal|mL|°C|K)"
    s = re.sub(rf"(?<![\w°]){pair} or {pair}(?![\w/])", lambda m: f"{UNIT[m.group(1)]} or {UNIT[m.group(2)]}", s)   # (g or kg)
    s = re.sub(rf"\bper ({U_DEN})(?![\w/])", lambda m: "per " + PER[m.group(1)], s)                 # per kg
    s = re.sub(r"(?<![\w/])(kJ|kcal|mL)(?![\w/])", lambda m: UNIT[m.group(1)], s)                   # lone kJ, mL
    s = re.sub(r"\b(in|into|to) J\b(?!/)", r"\1 joules", s)
    s = re.sub(r"\b(in|into|to|of|from) K\b(?![\w/])", r"\1 kelvin", s)                         # convert T to K
    s = re.sub(rf"\bin ({U_ATOM})(?=\s+or\b|[\s,.;)]|$)", lambda m: "in " + UNIT[m.group(1)], s)        # "in J or cal"
    s = re.sub(rf"\bor ({U_ATOM})(?=[\s,.;)]|$)", lambda m: "or " + UNIT[m.group(1)], s) if re.search(r"\bin \w", s) else s
    s = re.sub(r"#(\d+)", r"number \1", s)
    s = re.sub(r"\|([^|]+)\|", r"\1", s)
    s = re.sub(r"10([⁻]?)([²³⁴⁵⁶⁷⁸⁹])", lambda m: "10 to the " + ("negative " if m.group(1) else "") + ORD[SUP[m.group(2)]], s)   # 10⁵
    s = re.sub(r"\b([A-Za-z])_\{?([A-Za-z0-9]+)\}?", r"\1 \2", s)                                  # T_c, L_f, c_w
    s = s.replace("•", ", ")
    s = re.sub(r"\bfood Cal\b", "food Calorie", s)
    s = re.sub(r"\b(ON|BY|NOT|ONLY|NEVER|ALWAYS|OUT|AND|OR|NO|IN|ALL|IS|ARE|MUST|BOTH|DOES|CAN|CANNOT|ZERO|EVERY|ANY|NONE|MORE|LESS)\b",
               lambda m: m.group(1).lower(), s)                                                     # caps for emphasis
    s = re.sub(r"\b(SI|US|PV|IR|SHM|ID|LN)\b", lambda m: " ".join(m.group(1)), s)
    s = re.sub(r"\bbase-10\b", "base 10", s)
    if re.search(r"\bconvert", s, re.I):                                                       # convert cm to m, kHz to Hz
        s = re.sub(r"\b(to|and|from|convert|Convert|between)\s+(cm|mm|km|kg|g|kHz|Hz|m)(?=[\s!,.;)]|$)",
                   lambda m: f"{m.group(1)} {UNIT[m.group(2)]}", s)
        s = re.sub(r"(?<![\w/])(cm|mm|km|kHz)\s+to\b", lambda m: f"{UNIT[m.group(1)]} to", s)
    family = {"cm": "L", "mm": "L", "km": "L", "m": "L", "g": "M", "kg": "M", "Hz": "F", "kHz": "F"}
    s = re.sub(r"(?<![\w/])(cm|mm|km|kg|g|kHz|Hz|m)\s+(to|and|or)\s+(cm|mm|km|kg|g|kHz|Hz|m)(?![\w/])",          # cm to m, g and kg
               lambda m: f"{UNIT[m.group(1)]} {m.group(2)} {UNIT[m.group(3)]}" if family[m.group(1)] == family[m.group(3)] else m.group(0), s)
    s = re.sub(r"(?<![\w/])(kHz|Hz)(?![\w/])", lambda m: UNIT[m.group(1)], s)                   # lone Hz
    s = re.sub(r"(?<![\w)])\+\s*(?=[A-Za-z]\b)", "positive ", s)                                     # (+W)
    s = re.sub(r"(?<![\w)])[−-](?=[A-Za-z]\b)", "negative ", s)                                       # (−W), −P
    s = re.sub(r"(?<![\w.])[−-](?=\d)", "negative ", s)
    s = re.sub(r"(?<![\w.)])\+(?=\d)", "positive ", s)
    s = re.sub(r"Δ\s*", "delta ", s)
    s = s.replace("×", " times ").replace("÷", " divided by ").replace("≈", " about ").replace("±", " plus or minus ").replace("∓", " minus or plus ")
    s = s.replace("≫", " much larger than ").replace("≪", " much smaller than ")
    s = re.sub(r"\s+·\s+", "; ", s)                                                          # a separator between items
    s = re.sub(r"\s*·\s*", ", ", s)
    s = s.replace("°", " degrees ")
    s = s.replace("²", " squared ").replace("³", " cubed ")
    s = re.sub(r"\bE_?int\b", "E int", s)
    s = re.sub(r"\bvs\.?(?=\s)", "versus", s)
    s = re.sub(r"\be\.g\.,?", "for example,", s); s = re.sub(r"\bi\.e\.,?", "that is,", s)
    s = re.sub(r"\bkm/h\b", "kilometres per hour", s)
    s = re.sub(r"(?<=[A-Za-z])/(?=[A-Za-z])", " or ", s)                                   # heat/work
    s = s.replace("&", " and ").replace("%", " percent")
    s = s.replace("=", " equals ").replace("+", " plus ").replace("<", " less than ").replace(">", " greater than ")
    s = s.replace("−", " minus ").replace(" - ", " minus ")
    s = re.sub(r"\s*\(\s*", ", ", s); s = re.sub(r"\s*\)\s*", ", ", s)
    s = re.sub(r"\s*\[\s*", ", ", s); s = re.sub(r"\s*\]\s*", ", ", s)
    s = s.replace("…", ", and so on").replace("/", " per ")
    return re.sub(r"[ \t]+", " ", s)


# ---------------- TeX ----------------
GREEK = {"Delta": "delta", "delta": "delta", "sigma": "sigma", "alpha": "alpha", "beta": "beta", "gamma": "gamma", "lambda": "lambda",
         "theta": "theta", "pi": "pi", "rho": "rho", "epsilon": "epsilon", "varepsilon": "epsilon", "mu": "mu", "omega": "omega",
         "phi": "phi", "varphi": "phi", "infty": "infinity"}
FUNCS = {"cos": "cosine of", "sin": "sine of", "tan": "tangent of", "max": "max", "min": "min", "log": "log of", "ln": "natural log of"}
E_UNITS = {"V", "mV", "kV", "A", "mA", "C", "µC", "nC", "pC", "F", "mF", "µF", "nF", "pF", "Ω", "mΩ", "kΩ", "T", "mT", "µT", "Wb"}
LONE_UNIT = {"J": "joule", "kJ": "kilojoule", "cal": "calorie", "kcal": "kilocalorie", "Cal": "Calorie", "K": "kelvin", "°C": "degrees Celsius",
             "kg": "kilogram", "g": "gram", "W": "watt", "Pa": "pascal", "Hz": "hertz", "rad/s": "radians per second", "N/m": "newtons per metre"}
SUP = {"²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
ORD = {"2": "second", "3": "third", "4": "fourth", "5": "fifth", "6": "sixth", "7": "seventh", "8": "eighth", "9": "ninth"}
TOK = re.compile(r"\\text\{[^{}]*\}|\\[a-zA-Z]+|\\.|\d+(?:\.\d+)?|[a-zA-Z]|\S")


def prep(tex):
    t = tex.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac").replace("\\mathrm", "\\text").replace("\\textrm", "\\text")
    t = re.sub(r"\\text\{\s*([^{}]*?)\((kg|g)\}\s*\\cdot\s*\^\\circ\s*\\text\{C\)\}", r"\\text{ \1(\2·°C)}", t)   # \text{ J/(g}\cdot^\circ\text{C)}
    t = re.sub(r"\(\s*\^\{?\\circ\}?\s*\\text\{C\}\s*\)\s*\^\{-1\}", r"\\text{ per °C}", t)                         # (^\circ\text{C})^{-1}
    t = re.sub(r"\^\{?\\circ\}?\s*\\text\{\s*([CF])([^{}]*)\}", r"\\text{ °\1\2}", t)                           # 12^\circ\text{C}
    t = re.sub(r"\\text\{([^{}]*?)\s*m\}\^\{?3\}?", r"\\text{\1 m³}", t)
    t = re.sub(r"\\text\{([^{}]*?)\s*m\}\^\{?2\}?", r"\\text{\1 m²}", t)
    t = re.sub(r"\b([A-Z])\\text\{-\}([A-Z])\b", r"\\text{\1 \2}", t)                              # P\text{-}V → P V, not P times V
    t = re.sub(r"(?<![A-Za-z\\])([A-Za-z])'", r"\1\\text{ prime}", t)                                   # f' → f prime (a lone letter's prime)
    t = re.sub(r"\\q?quad", " , ", t)                                                     # formulas side by side
    t = re.sub(r"\\frac\{1\}\{2\}", r"\\text{one half}", t)                                     # ½ k A² → one half k A squared
    t = re.sub(r"\\sin\^\{-1\}", r"\\text{inverse sine of}", t)                                 # sin⁻¹ → inverse sine of
    t = re.sub(r"(?<![\\a-zA-Z])([a-zA-Z])\(t\)", r"\1 \\text{of t}", t)                          # x(t) → x of t
    t = re.sub(r"(?<![\\a-zA-Z])([a-zA-Z])\(x,\s*t\)", r"\1 \\text{of x and t}", t)               # y(x,t) → y of x and t
    t = re.sub(r"\\[,;:! ]|\\displaystyle|\\left|\\right", " ", t)
    t = re.sub(r"\\frac\s*12(?!\d)", r"\\text{one half}", t)                                     # \tfrac12
    t = re.sub(r"\\sum(?![a-zA-Z])", r"\\text{the sum of}", t)                                    # \sum I = 0
    t = re.sub(r"\\mu\s*\\text\{\s*([A-Za-z]+)\s*\}", r"\\text{ µ\1}", t)                          # 20\,\mu\text{C}
    t = re.sub(r"\\text\{\s*([mk])\s*\}\s*\\Omega", r"\\text{ \1Ω}", t)                            # 5\text{ m}\Omega
    t = re.sub(r"\\Omega(?![a-zA-Z])", r"\\text{ Ω}", t)                                          # 8\,\Omega
    t = re.sub(r"\\text\{\s*C\s*\}\^\{?2\}?", r"\\text{C²}", t)
    for _ in range(3):                                                                             # \text{ C}\cdot\text{m} → C·m
        t = re.sub(r"\\text\{(\s*[^{}]*?)\}\s*\\cdot\s*\\text\{\s*([^{}]*?)\}", r"\\text{\1·\2}", t)
    t = re.sub(r"\\text\{(\s*[^{}]*?)\}\s*/\s*\\text\{\s*([^{}]*?)\}", r"\\text{\1/\2}", t)   # \text{ N}/\text{C²}
    return t


def group(toks, i):
    """One argument starting at toks[i]: {…} or a single token. Returns (tokens, next index)."""
    if i >= len(toks):
        return [], i
    if toks[i] != "{":
        return [toks[i]], i + 1
    depth, j = 1, i + 1
    while j < len(toks) and depth:
        depth += toks[j] == "{"
        depth -= toks[j] == "}"
        j += 1
    return toks[i + 1:j - 1], j


def complex_(w):
    return bool(re.search(r"\b(plus|minus|times|divided|equals)\b", w))


def expr(toks):
    out, prev, eqs, i = [], None, 0, 0
    while i < len(toks):
        tok = toks[i]; i += 1
        name = tok[1:] if tok.startswith("\\") else None
        if tok in ("{", "}"):
            if tok == "{":
                inner, i = group(toks, i - 1)
                w = expr(inner)
                if w:
                    out.append(w); prev = "var"
            continue
        if tok.startswith("\\text{"):
            content = tok[6:-1]
            if (prev == "close" and out and out[-1].startswith("to the ") and re.match(r"\s", content)
                    and re.split(r"[/·\s]", content.strip())[0] in UNIT):                     # 5.5\times10^{-17}\text{ N}: plural unit
                out.append(text_say("2 " + content.strip()).strip()[2:]); prev = "var"; continue
            if prev != "num" and re.match(r"\s", content) and re.split(r"[/·]", content.strip())[0] in E_UNITS:   # 10^{5}\text{ V}
                out.append(text_say("2 " + content.strip()).strip()[2:]); prev = "var"; continue
            if content.strip() in LONE_UNIT and prev != "num":                  # \text{J} on its own: the unit's name
                out.append(LONE_UNIT[content.strip()]); prev = "var"; continue
            if prev == "num" and re.match(r"\s", content):                   # 1\text{ mL of water}: the number and its unit together
                n = out.pop()
                out.append(text_say(f"{n} {content.strip()}").strip())
            else:
                w = text_say(content).strip()
                if w:
                    if prev == "openunit":
                        out.append("in " + w)
                    else:
                        out.append(w)
            prev = None if content.rstrip().endswith(",") else "var"; continue
        if name == "frac":
            a, i = group(toks, i); b, i = group(toks, i)
            a, b = expr(a), expr(b)
            s = (f"{a}, all divided by " if complex_(a) else f"{a} divided by ") + (f"the quantity {b}," if complex_(b) else b)
            if prev in ("num", "close", "sub"):
                out.append("times")
            out.append(s); prev = "close"; continue
        if name == "sqrt":
            a, i = group(toks, i)
            if prev in ("num", "var", "close", "sub"):
                out.append("times")
            out.append(f"the square root of {expr(a)}"); prev = "close"; continue
        if name == "pm":
            out.append("plus or minus"); prev = "op"; continue
        if name == "mp":                                                       # \mp in the Doppler denominator
            out.append("minus or plus"); prev = "op"; continue
        if name in FUNCS:
            if name in ("cos", "sin", "tan", "log", "ln") and prev in ("num", "var", "close", "sub"):
                out.append("times")
            out.append(FUNCS[name]); prev = "func" if name in ("cos", "sin", "tan", "log", "ln") else "var"; continue
        if name in GREEK:
            if prev in ("close", "sub") and name != "Delta":
                out.append("times")
            out.append(GREEK[name]); prev = "func" if name in ("Delta", "delta") else "var"; continue
        if name in ("times", "cdot"):
            out.append("times"); prev = "op"; continue
        if name == "gg":
            out.append("is much larger than"); prev = "rel"; continue
        if name == "ll":
            out.append("is much smaller than"); prev = "rel"; continue
        if name in ("approx",):
            out.append("is about"); prev = "rel"; continue
        if name in ("le", "leq"):
            out.append("is less than or equal to"); prev = "rel"; continue
        if name in ("ge", "geq"):
            out.append("is greater than or equal to"); prev = "rel"; continue
        if tok == "\\%" or tok == "%":
            out.append("percent"); prev = "close"; continue
        if tok == "|":
            # Absolute value / magnitude bars: read inner expression cleanly (e.g. |Q_h| -> Q h)
            continue
        if tok == "/":
            out.append("divided by"); prev = "op"; continue
        if tok == "<":
            out.append("is less than"); prev = "rel"; continue
        if tok == ">":
            out.append("is greater than"); prev = "rel"; continue
        if tok in ("^", "_"):
            arg, i = group(toks, i)
            if tok == "_":
                sub = expr(arg)
                sub = {"e q": "equivalent", "eq": "equivalent", "0": "zero"}.get(sub, sub)   # R_eq → R equivalent, R_0 → R zero
                out.append(sub); prev = "sub"; continue
            a = "".join(arg)
            if a == "\\circ":
                out.append("degrees")
            elif a == "2":
                out.append("squared")
            elif out and out[-1] == "10" and re.fullmatch(r"-?\d+", a):
                out.append(("to the negative " if a.startswith("-") else "to the ") + ORD.get(a.lstrip("-"), a.lstrip("-")))
            elif a == "3":
                out.append("cubed")
            elif False:
                out.append(("to the negative " if a.startswith("-") else "to the ") + ORD[a.lstrip("-")])
            else:
                out.append("to the power " + expr(arg))
            prev = "close"; continue
        if tok == "=":
            eqs += 1
            out.append("equals" if eqs == 1 else ", which equals"); prev = "rel"; continue
        if tok in ("-", "−"):
            out.append("negative" if prev in (None, "rel", "op", "open") else "minus"); prev = "op"; continue
        if tok == "+":
            out.append("positive" if prev in (None, "rel", "op", "open") else "plus"); prev = "op"; continue
        if tok == "(":
            depth, j = 1, i
            while j < len(toks) and depth:
                depth += toks[j] == "("
                depth -= toks[j] == ")"
                j += 1
            inner_t = toks[i:j - 1]; i = j
            unit_only = len(inner_t) == 1 and inner_t[0].startswith("\\text{") and (
                inner_t[0][6:-1].strip() in UNIT or inner_t[0][6:-1].strip() in LONE_UNIT or inner_t[0][6:-1].strip().startswith("°"))
            if inner_t and inner_t[0] in ("^",) or unit_only:                                # ΔT(°C), ΔT(K)
                w = expr(prep_unit(inner_t))
                out.append("in " + w); prev = "close"; continue
            if inner_t and inner_t[0].startswith("\\text{"):                                # (\text{particle speed}), (\text{moving right, } +x)
                out.append(", " + expr(inner_t) + ","); prev = "close"; continue
            w = expr(inner_t)
            if re.search(r"\b(plus|minus)\b", w):
                if prev in ("num", "var", "sub", "close"):
                    out.append("times")
                out.append(f"the quantity {w},")
            else:
                if prev in ("num", "close", "sub") or (prev == "var" and re.match(r"\d", w)):   # 2 pi (50) → 2 pi times 50
                    out.append("times")
                out.append(w)
            prev = "close"; continue
        if tok == ")":
            continue
        if tok == ",":
            out.append(","); prev = None; eqs = 0; continue
        if re.fullmatch(r"\d+(?:\.\d+)?", tok):
            if prev in ("num", "close"):
                out.append("times")
            out.append(tok); prev = "num"; continue
        if re.fullmatch(r"[a-zA-Z]", tok):
            if prev in ("sub", "close"):
                out.append("times")
            elif prev == "var" and tok.isupper() and out and re.fullmatch(r"[A-Z]", out[-1]):
                out.append("times")                                            # P A -> P times A
            out.append("acceleration" if tok == "a" else tok); prev = "var"; continue
        if name:
            continue
        out.append(tok); prev = "var"
    s = " ".join(x for x in out if x)
    s = re.sub(r"\s+([,;:.])", r"\1", s)
    s = re.sub(r",\s*,", ",", s)
    return re.sub(r"\s+", " ", s).strip(" ,")


def prep_unit(toks):
    """(^\\circ\\text{C}) inside brackets: drop the caret so the unit reads as text."""
    t = "".join(toks)
    t = re.sub(r"\^\\circ\\text\{([CF])\}", r"\\text{°\1}", t)
    return TOK.findall(t)


def tex_say(tex):
    t = prep(html.unescape(tex))
    return re.sub(r"\s+of$", "", tidy(expr(TOK.findall(t))))                                   # a bare \log → "log", not "log of"


def punct(s):
    """A run of commas, semicolons and colons -> its strongest mark (colon, then semicolon, then comma)."""
    return re.sub(r"\s*[,;:](?:\s*[,;:])+\s*", lambda m: (":" if ":" in m.group(0) else ";" if ";" in m.group(0) else ",") + " ", s)


def tidy(s):
    s = re.sub(r"\s+([,;:.!?])", r"\1", s)
    s = punct(s)
    s = re.sub(r"\b1 degrees\b", "1 degree", s)
    s = re.sub(r"\bdegrees C\b", "degrees Celsius", s)
    s = re.sub(r"\b(m|metres?) to the power negative 1\b", "per metre", s)
    s = re.sub(r"([!?]):", r"\1", s)
    s = re.sub(r"\b((?:radians|metres|kilograms|joules|newtons) per \w+|hertz), \1\b", r"\1", s)       # rad/s → "radians per second, radians per second"
    s = re.sub(r"\bs to the power negative 1\b", "per second", s)
    s = re.sub(r"\b(up|always|stays?|remains?) is (less|greater) than", r"\1 \2 than", s)
    s = re.sub(r"(?<![\d.,])(\d)(\d\d[1-9]|\d[1-9]\d)(?![\d,])", r"\1,\2", s)     # 1230 -> 1,230, not "twelve thirty" (1200 stays)
    s = re.sub(r"\s+", " ", s)
    return s.strip(" ,;")


# ---------------- HTML fragment ----------------
def say_html(frag):
    """An HTML fragment as it reads on screen -> one spoken line."""
    frag = re.sub(r"<svg[\s\S]*?</svg>", " ", frag)
    frag = re.sub(r"<br\s*/?>", ", ", frag)
    frag = re.sub(r"</(li|p|td|th)>", ". ", frag)
    parts, pos = [], 0
    for m in re.finditer(r"\\\((.+?)\\\)|\\\[(.+?)\\\]", frag, re.S):
        parts.append(text_say(re.sub(r"<[^>]+>", "", frag[pos:m.start()])))
        parts.append(" " + tex_say(m.group(1) or m.group(2)) + " ")
        pos = m.end()
    parts.append(text_say(re.sub(r"<[^>]+>", "", frag[pos:])))
    s = "".join(parts)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,;:.!?])", r"\1", s)
    s = re.sub(r",\s*\.", ".", s)
    s = re.sub(r"\.\s*\.", ".", s)
    s = re.sub(r"([?!:])\s*[.,]", r"\1", s)
    s = punct(s)
    s = re.sub(r"^[\s,;:.]+", "", s)
    return tidy(s).strip()


def bad(s):
    """Characters the read-along planner refuses."""
    return sorted(set(FORBIDDEN.findall(s)))


if __name__ == "__main__":
    import sys
    for t in sys.argv[1:]:
        print(tex_say(t))
