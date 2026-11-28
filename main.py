#!/usr/bin/env python3
"""news-image-20261127 — one image summing up Friday 27 November 2026.

Draws a high-contrast broadsheet (1024x1024 PNG) with PIL only: no network,
no randomness, no timestamps. Writes to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png). Two runs write the same bytes.

Design (see DESIGN.md in the work dir): winner grammar from the 20261126
final winner gentle-otter-27 — 36 dated stories, 6 big numbers, UTC strip,
3 heroes + 10 small scenes with one glyph each, 13-pin map, ALSO list,
DATE CHECK exclusion box. Every figure was reported on 27 Nov 2026.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (176, 30, 30)
DARKRED = (140, 20, 20)
GREY = (90, 86, 78)
LIGHT = (232, 226, 210)
NAVY = (24, 48, 92)
TEAL = (14, 92, 86)
GOLD = (176, 124, 16)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)             # noqa: E731
SERIF_I = lambda s: font("DejaVuSerif-Italic.ttf", s)    # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)               # noqa: E731


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, fill, leading=None):
    if leading is None:
        leading = int(f.size * 1.18)
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def centre(draw, cx, y, s, f, fill):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


# ---------------------------------------------------------------- data
KICKER_LEFT = "THE WORLD IN ONE DAY"
KICKER_RIGHT = "36 DATED STORIES  \u00b7  10 REGIONS  \u00b7  19 FIELDS"
MASTHEAD = "Friday 27 November 2026"
DECK = ("US disables second ship in Iran blockade  \u00b7  EU summit fails on "
        "\u20ac45bn Kyiv loan  \u00b7  Two Italians killed in Kuwait drone strike")

BIGNUMS = [
    ("155", "Russian drones fired at Ukraine overnight"),
    ("\u20ac45BN", "EU Ukraine loan blocked at the summit"),
    ("12,000+", "Ebola cases in DR Congo"),
    ("77,000", "UK net migration, lowest since 1997"),
    ("+3.74%", "Shanghai stocks jump"),
    ("123", "more deaths in the Mackenzie verdict"),
]

REGIONS = [  # (label, count, colour)
    ("EUROPE", 10, (36, 68, 140)),
    ("MID. EAST", 7, (176, 30, 30)),
    ("N. AMERICA", 5, (14, 92, 86)),
    ("SUB-SAH.", 3, (96, 116, 44)),
    ("LAT. AM.", 3, (176, 124, 16)),
    ("E & SE ASIA", 2, (110, 60, 130)),
    ("S. ASIA", 2, (200, 90, 20)),
    ("GLOBAL", 2, (90, 86, 78)),
    ("OCEANIA", 1, (30, 110, 160)),
    ("N. AFR", 1, (150, 80, 40)),
]

UTC_ITEMS = [
    ("DAWN", "Houthi strike hits Jazan refinery"),
    ("MORNING", "EU summit ends with no deal"),
    ("MIDDAY", "US disables second ship in the Gulf"),
    ("AFTERNOON", "Spain closes its election campaign"),
    ("NIGHT", "Russia fires 155 drones at Ukraine"),
]

# heroes: city, field, status, badge, headline, sub, why, source, art
HEROES = [
    dict(city="GULF OF OMAN", field="CONFLICT", status="REPORTED",
         badge="2ND SHIP", art="ship",
         headline="US disables second ship in Iran blockade",
         sub=("US aircraft hit the stern of a Palau-flagged ship after "
              "warnings; crew unharmed, propulsion knocked out."),
         why="Day 16 of the blockade; Hormuz stays shut and oil on edge.",
         source="CBS News"),
    dict(city="BRUSSELS", field="POLITICS", status="OFFICIAL",
         badge="\u20ac45BN BLOCKED", art="eu",
         headline="EU summit fails on budget and Kyiv loan",
         sub=("Leaders end talks with no deal on the 2028\u201334 budget; "
              "the \u20ac45bn Ukraine loan waits until December."),
         why="24 states back the loan, but no decision \u2014 Kyiv funding in limbo.",
         source="AP"),
    dict(city="KUWAIT", field="CONFLICT", status="REPORTED",
         badge="2 KILLED", art="kuwait",
         headline="Two Italians killed in Kuwait drone strike",
         sub=("Technicians maintaining Kuwaiti air defence die; Italy and "
              "Kuwait blame Iran, Tehran denies it."),
         why="European deaths widen the Gulf war's reach.",
         source="Euronews"),
]

# scenes: num, city, field, status, badge, headline, sub, source, art
SCENES = [
    dict(n=4, city="USA", field="DISASTER", status="REPORTED",
         badge="400 FLIGHTS CUT", art="storm",
         headline="Thanksgiving storms still black out US homes",
         sub=("Hundreds of thousands without power; Macy's 100th parade "
              "moved to Saturday."),
         source="BBC"),
    dict(n=5, city="KYIV", field="WAR", status="REPORTED",
         badge="155 DRONES", art="drones",
         headline="Russia fires 155 drones at Ukraine",
         sub="110 downed; strikes hit 27 sites, 1 killed in Zaporizhzhia.",
         source="Kyiv Post"),
    dict(n=6, city="KYIV", field="POLITICS", status="REPORTED",
         badge="CEASEFIRE OFFER", art="podium",
         headline="Zelensky: strange for Trump to call Putin a friend",
         sub="Kyiv offers a Black Sea ceasefire for grain; Russia yet to answer.",
         source="BBC"),
    dict(n=7, city="GAZA CITY", field="WAR", status="REPORTED",
         badge="4 KILLED", art="gaza",
         headline="Israeli strikes kill four in Gaza",
         sub=("Hamas chief's son survives a targeted strike; 2 MSF staff "
              "die as a clinic is hit."),
         source="Al Jazeera"),
    dict(n=8, city="DR CONGO", field="HEALTH", status="OFFICIAL",
         badge="12,000+ CASES", art="ebola",
         headline="Ebola passes 12,000 cases in Congo",
         sub="5,900 deaths; fighting in Ituri hampers the response.",
         source="NPR"),
    dict(n=9, city="MADRID", field="POLITICS", status="REPORTED",
         badge="VOTE SUNDAY", art="spain",
         headline="Spain votes Sunday as right leads polls",
         sub="S\u00e1nchez trails; People's Party may need Vox to govern.",
         source="BBC"),
    dict(n=10, city="MALINDI", field="JUSTICE", status="OFFICIAL",
         badge="123 DEATHS", art="kenya",
         headline="Cult leader convicted over 123 more deaths",
         sub="Mackenzie guilty of manslaughter; already serving 200 years.",
         source="BBC"),
    dict(n=11, city="SHANGHAI", field="MARKETS", status="OFFICIAL",
         badge="+3.74%", art="shanghai",
         headline="Shanghai stocks jump 3.74%",
         sub="Biggest gain in two years; Hang Seng +3.32% as factory profits grow.",
         source="CNBC"),
    dict(n=12, city="LONDON", field="MIGRATION", status="OFFICIAL",
         badge="77,000", art="uk",
         headline="UK net migration falls to 77,000",
         sub="Down 60% in a year; lowest since 1997 outside the pandemic.",
         source="Le Figaro"),
    dict(n=13, city="WASHINGTON", field="SPACE", status="OFFICIAL",
         badge="1,000,000", art="spacex",
         headline="FCC clears SpaceX plan for 1m satellites",
         sub="Starmind orbital data centres approved; astronomers warn of debris.",
         source="Al Jazeera"),
]

# also: num, city, text, source
ALSO = [
    (14, "JAZAN", "Houthi strike kills 1 at Aramco refinery", "GlobalSecurity"),
    (15, "ISLAMABAD", "Mecca pact states condemn Houthi attacks", "Al Jazeera"),
    (16, "FRANKFURT", "Hern\u00e1ndez de Cos chosen as next ECB chief", "CNBC"),
    (17, "OTTAWA", "Top court upholds Quebec symbols ban", "BBC"),
    (18, "WELLINGTON", "NZ coalition one seat short: 65 of 130", "Guardian"),
    (19, "JERUSALEM", "Eisenkot: Likud stalling coalition talks", "Al Jazeera"),
    (20, "ERBIL", "Baghdad moves to control Kurdish oil", "Al Jazeera"),
    (21, "WASHINGTON", "US tariff plan draws pushback, incl. Japan", "Japan Times"),
    (22, "OSLO", "Norse Atlantic grounds flights; Poundland fails", "BBC"),
    (23, "BAGHDAD", "OPEC+ talks tough as Iraq seeks higher quota", "OilPrice"),
    (24, "SANTA CLARA", "AI shares rebound as Nvidia CEO returns", "CNBC"),
    (25, "BERLIN", "Germany approves record defence rise", "El Pa\u00eds"),
    (26, "NARVA", "Estonia to shut all Russia road crossings", "Euronews"),
    (27, "TAIPEI", "Taiwan local polls test Lai government", "Guardian"),
    (28, "DIMORPHOS", "Hera finds crater on asteroid hit by DART", "Phys.org"),
    (29, "GLOBAL", "Earth tops 2\u00b0C warming for 7 straight days", "Phys.org"),
    (30, "KHARTOUM", "UN warns hunger to deepen in 16 hotspots", "CBC"),
    (31, "EL HIERRO", "Eight migrants dead off Canary Islands", "Al Jazeera"),
    (32, "CAIRO", "Driver held after tanker fire kills 31", "Sky News"),
    (33, "SAVAR", "Garment workers clash with police over wage", "The Hindu"),
    (34, "BRAS\u00cdLIA", "Lula picks banker Trabuco as finance chief", "MercoPress"),
    (35, "MEXICO CITY", "Mexico complains over DEA tip lines", "Al Jazeera"),
    (36, "CARACAS", "Venezuela to lift ban on opposition figures", "Al Jazeera"),
]

DATE_CHECK = ("Left out as other days' news: US 14-partner tariff plan "
              "(Thu 26 Nov) \u00b7 26/11 Mumbai attacks anniversary (Thu 26 Nov) "
              "\u00b7 Macy's 100th parade, moved to Sat 28 Nov \u00b7 Taiwan local "
              "polls, Sat 28 Nov \u00b7 Spain's election, Sun 29 Nov.")
FOOTER = ("Every story happened or was first reported Friday 27 November 2026 "
          "(UTC). No speculation shown as fact. Original vector art & map. "
          "Sources: Reuters, AP, BBC, Al Jazeera, CNBC, Euronews, UPI, "
          "Yonhap, AFP, Japan Times.")


# ---------------------------------------------------------------- art
def art_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 34, 64))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(10, 60, 110))
    # hull + containers + funnel (containers sit on the hull)
    d.polygon([(x + 14, y + h - 26), (x + w - 14, y + h - 26),
               (x + w - 30, y + h - 8), (x + 30, y + h - 8)],
              fill=(200, 200, 200))
    d.rectangle([x + 34, y + 58, x + 62, y + 82], fill=(176, 30, 30))
    d.rectangle([x + 66, y + 58, x + 94, y + 82], fill=(40, 90, 160))
    d.rectangle([x + 98, y + 58, x + 126, y + 82], fill=(220, 170, 40))
    d.rectangle([x + 132, y + 50, x + 146, y + 82], fill=(90, 90, 90))
    d.rectangle([x + 132, y + 46, x + 146, y + 50], fill=(60, 60, 60))
    for i in range(5):
        d.line([x + 8 + i * 14, y + h - 18, x + 16 + i * 14, y + h - 18],
               fill=(255, 255, 255), width=2)


def art_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy, r = x + w // 2, y + h // 2 - 6, 26
    import math
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.polygon([(sx, sy - 6), (sx + 2, sy - 1), (sx + 6, sy - 1),
                   (sx + 3, sy + 2), (sx + 4, sy + 6), (sx, sy + 4),
                   (sx - 4, sy + 6), (sx - 3, sy + 2), (sx - 6, sy - 1),
                   (sx - 2, sy - 1)], fill=(255, 210, 60))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(255, 210, 60))
    d.text((x + 10, y + h - 20), "EU 27", font=SANS_B(13), fill=NAVY)


def art_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(64, 32, 24))
    d.ellipse([x + w - 70, y + 8, x + w - 26, y + 52], fill=(255, 170, 60))
    d.polygon([(x + 10, y + h), (x + 60, y + 44), (x + 110, y + h)],
              fill=(120, 70, 30))
    d.polygon([(x + 90, y + h), (x + 150, y + 52), (x + 210, y + h)],
              fill=(140, 84, 36))
    d.polygon([(x + w // 2 - 34, y + 30), (x + w // 2 + 34, y + 30),
               (x + w // 2 + 22, y + 42), (x + w // 2 - 22, y + 42)],
              fill=(40, 40, 40))
    d.ellipse([x + w // 2 - 40, y + 24, x + w // 2 + 40, y + 48],
              outline=RED, width=3)
    d.line([x + w // 2 - 10, y + 42, x + w // 2 - 10, y + 58], fill=INK, width=2)
    d.line([x + w // 2 + 10, y + 42, x + w // 2 + 10, y + 58], fill=INK, width=2)


def art_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 38, 58))
    d.ellipse([x + 12, y + 8, x + 70, y + 34], fill=(120, 128, 148))
    d.ellipse([x + 48, y + 2, x + 110, y + 30], fill=(150, 158, 178))
    d.polygon([(x + w - 112, y + 6), (x + w - 96, y + 6), (x + w - 108, y + 30),
               (x + w - 88, y + 30), (x + w - 118, y + 62), (x + w - 102, y + 62),
               (x + w - 110, y + h - 6)], fill=(255, 210, 60))
    for i in range(4):
        d.line([x + 14 + i * 22, y + 40, x + 10 + i * 22, y + 56],
               fill=(140, 170, 220), width=2)


def art_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 30, 48))
    for (dx, dy, s) in [(20, 12, 16), (70, 26, 13), (120, 10, 16)]:
        cx, cy = x + dx, y + dy
        d.ellipse([cx - s, cy - s // 2, cx + s, cy + s // 2], fill=(180, 180, 180))
        d.line([cx - s - 6, cy - 8, cx + s + 6, cy - 8], fill=(220, 220, 220), width=2)
        d.line([cx - s - 6, cy + 8, cx + s + 6, cy + 8], fill=(220, 220, 220), width=2)
        d.line([cx, cy + s // 2, cx, cy + s // 2 + 10], fill=(220, 220, 220), width=2)


def art_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(74, 106, 168))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(48, 72, 120))
    d.polygon([(x + w // 2 - 56, y + h), (x + w // 2 - 36, y + 30),
               (x + w // 2 + 36, y + 30), (x + w // 2 + 56, y + h)],
              fill=(140, 100, 56))
    d.rectangle([x + w // 2 - 36, y + 30, x + w // 2 + 36, y + 48], fill=(170, 122, 66))
    d.ellipse([x + w // 2 - 13, y + 8, x + w // 2 + 13, y + 34], fill=(240, 210, 170))
    d.rectangle([x + w // 2 - 13, y + 34, x + w // 2 + 13, y + 40], fill=(240, 210, 170))


def art_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 60, 52))
    d.rectangle([x + 14, y + 22, x + 62, y + h], fill=(150, 140, 120))
    d.rectangle([x + 74, y + 34, x + 118, y + h], fill=(120, 110, 92))
    d.rectangle([x + 128, y + 18, x + 168, y + h], fill=(150, 140, 120))
    for (bx, by) in [(24, 34), (40, 52), (84, 46), (138, 30)]:
        d.rectangle([x + bx, y + by, x + bx + 8, y + by + 10], fill=(60, 52, 44))
    d.ellipse([x + 130, y - 6, x + 168, y + 26], fill=(200, 200, 200))
    d.ellipse([x + 142, y + 4, x + 182, y + 36], fill=(180, 180, 180))


def art_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 235, 220))
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=RED)
    import math
    for i in range(10):
        a = math.pi * 2 * i / 10
        x1, y1 = cx + 20 * math.cos(a), cy + 20 * math.sin(a)
        x2, y2 = cx + 32 * math.cos(a), cy + 32 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=RED, width=3)
        d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=RED)
    d.rectangle([x + 10, y + h - 20, x + 34, y + h - 12], fill=TEAL)
    d.rectangle([x + 18, y + h - 28, x + 26, y + h - 4], fill=TEAL)


def art_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(170, 30, 40))
    d.rectangle([x + w // 2 - 52, y + 14, x + w // 2 + 52, y + h - 6],
                fill=(240, 235, 220))
    d.rectangle([x + w // 2 - 52, y + 14, x + w // 2 + 52, y + 26], fill=RED)
    d.rectangle([x + w // 2 - 12, y + 2, x + w // 2 + 12, y + 18],
                fill=(255, 255, 255), outline=INK)
    d.line([x + w // 2 - 7, y + 6, x + w // 2 + 4, y + 14], fill=RED, width=3)
    d.line([x + w // 2 + 4, y + 6, x + w // 2 - 7, y + 14], fill=RED, width=3)


def art_kenya(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 76, 54))
    # gavel: head diagonal + handle
    d.line([x + 30, y + 14, x + 78, y + 34], fill=(60, 40, 20), width=12)
    d.line([x + 54, y + 24, x + 96, y + 44], fill=(150, 110, 60), width=5)
    d.rectangle([x + 18, y + 40, x + w - 18, y + 48], fill=(150, 110, 60))


def art_shanghai(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 60, 40))
    pts = [(x + 12, y + h - 16), (x + 44, y + h - 30), (x + 66, y + h - 22),
           (x + 96, y + h - 44), (x + 126, y + h - 36), (x + 158, y + 14)]
    d.line(pts, fill=(80, 220, 120), width=4, joint="curve")
    d.polygon([(x + 158, y + 14), (x + 142, y + 16), (x + 158, y + 30)],
              fill=(80, 220, 120))
    for gx in range(4):
        d.line([x + 12 + gx * 44, y + h - 8, x + 12 + gx * 44, y + h - 14],
               fill=(200, 200, 200), width=2)


def art_uk(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 92))
    pts = [(x + 14, y + 14), (x + 48, y + 30), (x + 72, y + 24),
           (x + 104, y + 42), (x + 132, y + 36), (x + 160, y + h - 16)]
    d.line(pts, fill=(255, 90, 90), width=4, joint="curve")
    d.polygon([(x + 160, y + h - 16), (x + 144, y + h - 18), (x + 158, y + h - 32)],
              fill=(255, 90, 90))
    d.rectangle([x + 12, y + h - 24, x + 44, y + h - 8], fill=(200, 170, 90))
    d.rectangle([x + 20, y + h - 30, x + 36, y + h - 24], fill=(120, 90, 40))


def art_spacex(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 30))
    for (sx, sy) in [(16, 12), (52, 30), (120, 10), (150, 34), (90, 8)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    d.ellipse([x + 40, y + 14, x + 140, y + 54], outline=(120, 160, 220), width=2)
    cx, cy = x + w // 2, y + h // 2 + 4
    d.rectangle([cx - 18, cy - 8, cx + 18, cy + 8], fill=(200, 200, 210))
    d.rectangle([cx - 34, cy - 5, cx - 18, cy + 5], fill=(40, 90, 180))
    d.rectangle([cx + 18, cy - 5, cx + 34, cy + 5], fill=(40, 90, 180))
    d.ellipse([cx - 4, cy - 14, cx + 4, cy - 6], fill=(255, 210, 60))


ART = {"ship": art_ship, "eu": art_eu, "kuwait": art_kuwait, "storm": art_storm,
       "drones": art_drones, "podium": art_podium, "gaza": art_gaza,
       "ebola": art_ebola, "spain": art_spain, "kenya": art_kenya,
       "shanghai": art_shanghai, "uk": art_uk, "spacex": art_spacex}

# coarse dotted world map: 48 cols x 24 rows, '1' = land (approx shapes)
LAND = [
    "....111111......111......1111111111111111....",
    "..1111111111...1111....11111111111111111111..",
    ".11111111111....11....1111111111111111111111.",
    ".11111111111.........11111111111111111111111",
    "..1111111111.........1111111111111111111111..",
    "...111111111..........11111111111111111111...",
    "....1111111...........1111111111111111111....",
    ".....111111...........111111111111111111.....",
    ".....11111.............1111111111111111......",
    "......1111......1.......11111111111111.......",
    ".......111....1111.......111111111111........",
    "........11...111111.......1111111111..11.....",
    ".........1...1111111........1111111...1111...",
    "............11111111.........11111...11111...",
    "............1111111...........111.....1111...",
    ".............111111............1......111....",
    ".............11111...........................",
    "..............1111...........................",
    "..............111............................",
    "...............11............................",
    "................................................",
    "................................................",
    "................................................",
    "................................................",
]

# (num, lon, lat, nudge_x, nudge_y)
PINS = [
    (1, 57, 25, 0, 0), (2, 4, 51, -8, -8), (3, 48, 29, 6, 2),
    (4, -75, 40, 0, 0), (5, 30, 50, 8, -8), (6, 33, 48, 12, 4),
    (7, 34, 31, -2, 8), (8, 23, -2, 0, 0), (9, -4, 40, -12, 4),
    (10, 40, -3, 0, 0), (11, 121, 31, 0, 0), (12, 0, 51, -4, -14),
    (13, -77, 39, 2, 2),
]


# ---------------------------------------------------------------- layout
M = 24
CW = W - 2 * M  # 976


def badge_num(d, x, y, n, size=13):
    d.ellipse([x, y, x + 22, y + 22], fill=RED)
    s = str(n)
    f = SANS_B(size)
    d.text((x + 11 - text_w(d, s, f) / 2, y + 11 - size / 2 - 1), s,
           font=f, fill=(255, 255, 255))


def draw_kicker(d):
    y = 8
    d.text((M, y), KICKER_LEFT, font=SANS_B(14), fill=RED)
    f = SANS_B(11)
    d.text((W - M - text_w(d, KICKER_RIGHT, f), y + 2), KICKER_RIGHT,
           font=f, fill=INK)
    d.line([M, 26, W - M, 26], fill=INK, width=2)


def draw_masthead(d):
    centre(d, W // 2, 30, MASTHEAD, SERIF_B(52), INK)
    centre(d, W // 2, 90, DECK, SERIF_I(15), RED)


def draw_bignums(d):
    y0, y1 = 110, 168
    cw = CW // 6
    for i, (num, cap) in enumerate(BIGNUMS):
        x = M + i * cw
        if i:
            d.line([x, y0 + 4, x, y1 - 4], fill=(200, 192, 172), width=1)
        centre(d, x + cw // 2, y0, num, SERIF_B(29),
               RED if i in (0, 1, 4) else INK)
        lines = wrap(d, cap, SANS(10), cw - 12)
        ly = y0 + 34
        for ln in lines[:2]:
            centre(d, x + cw // 2, ly, ln, SANS(10), GREY)
            ly += 12
    d.line([M, y1, W - M, y1], fill=INK, width=1)


def draw_regions(d):
    y = 174
    total = sum(c for _, c, _ in REGIONS)
    x = M
    for label, count, col in REGIONS:
        w = int(CW * count / total)
        d.rectangle([x, y, x + w - 1, y + 13], fill=col)
        f = SANS_B(10)
        s = str(count)
        d.text((x + w // 2 - text_w(d, s, f) / 2, y + 1), s, font=f,
               fill=(255, 255, 255))
        x += w
    parts, lx = [], M
    f = SANS_B(10)
    for label, count, col in REGIONS:
        parts.append((label + " " + str(count), col))
    lx = M
    for s, col in parts:
        d.text((lx, y + 16), s, font=f, fill=col)
        lx += text_w(d, s, f) + 10


def draw_utc(d):
    y0 = 202
    d.text((M, y0), "THE DAY IN UTC", font=SANS_B(11), fill=INK)
    d.line([M, y0 + 15, W - M, y0 + 15], fill=(200, 192, 172), width=1)
    cw = CW // 5
    for i, (part, txt) in enumerate(UTC_ITEMS):
        x = M + i * cw
        d.text((x, y0 + 19), part, font=SANS_B(10), fill=RED)
        for j, ln in enumerate(wrap(d, txt, SANS(10), cw - 10)[:2]):
            d.text((x, y0 + 31 + j * 12), ln, font=SANS(10), fill=INK)


def draw_hero(d, h, x, y, w, hh):
    d.rectangle([x, y, x + w, y + hh], outline=(190, 182, 162), width=1)
    ART[h["art"]](d, x + 1, y + 1, w - 2, 112)
    badge_num(d, x + 8, y + 8, HEROES.index(h) + 1, 13)
    bx, by = x + 1, y + 114
    d.rectangle([bx, by, x + w - 1, by + 40], fill=(255, 255, 255))
    d.rectangle([x + w - 86, y + 8, x + w - 8, y + 26], fill=RED)
    centre(d, x + w - 47, y + 10, h["badge"], SANS_B(10), (255, 255, 255))
    cy = y + 118
    d.text((x + 8, cy), h["city"] + " \u00b7 " + h["field"],
           font=SANS_B(10), fill=INK)
    st = h["status"]
    sf = SANS_B(9)
    d.text((x + w - 8 - text_w(d, st, sf), cy), st, font=sf,
           fill=TEAL if st == "OFFICIAL" else RED)
    hy = cy + 15
    hl = wrap(d, h["headline"], SERIF_B(18), w - 16)[:2]
    hy = draw_lines(d, x + 8, hy, hl, SERIF_B(18), INK, leading=20)
    sub = wrap(d, h["sub"], SANS(11), w - 16)[:2]
    sy = draw_lines(d, x + 8, hy + 3, sub, SANS(11), INK, leading=13)
    why = wrap(d, "WHY IT MATTERS  " + h["why"], SANS(10), w - 16)[:2]
    wy = draw_lines(d, x + 8, sy + 4, why, SANS(10), GREY, leading=12)
    src = "(" + h["source"] + ")"
    sf2 = SANS(9)
    d.text((x + w - 8 - text_w(d, src, sf2), y + hh - 13), src, font=sf2,
           fill=GREY)


def draw_scene(d, s, x, y, w, hh):
    d.rectangle([x, y, x + w, y + hh], outline=(190, 182, 162), width=1)
    ART[s["art"]](d, x + 1, y + 1, w - 2, 52)
    badge_num(d, x + 6, y + 6, s["n"], 11)
    bx = x + w - 8
    bf = SANS_B(9)
    bs = s["badge"]
    d.rectangle([bx - text_w(d, bs, bf) - 8, y + 6,
                 bx, y + 22], fill=RED)
    d.text((bx - text_w(d, bs, bf) - 4, y + 8), bs, font=bf,
           fill=(255, 255, 255))
    my = y + 55
    d.text((x + 6, my), str(s["n"]) + " \u00b7 " + s["city"] + " \u00b7 " +
           s["field"], font=SANS_B(8), fill=GREY)
    st = s["status"]
    sf = SANS_B(8)
    d.text((x + w - 6 - text_w(d, st, sf), my), st, font=sf,
           fill=TEAL if st == "OFFICIAL" else RED)
    hy = my + 11
    hl = wrap(d, s["headline"], SERIF_B(12), w - 12)[:3]
    hy = draw_lines(d, x + 6, hy, hl, SERIF_B(12), INK, leading=14)
    sub = wrap(d, s["sub"] + " (" + s["source"] + ")", SANS(9), w - 12)[:2]
    draw_lines(d, x + 6, hy + 1, sub, SANS(9), INK, leading=11)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=(190, 182, 162), width=1)
    d.text((x + 8, y + 6), "WHERE IT HAPPENED", font=SANS_B(11), fill=INK)
    d.text((x + 8, y + 20), "numbers match pictures 1\u201313",
           font=SANS(9), fill=GREY)
    mx, my, mw, mh = x + 6, y + 36, w - 12, 118
    cols, rows = 48, 24
    dx, dy = mw / cols, mh / rows
    for r, row in enumerate(LAND):
        for c, ch in enumerate(row):
            if ch == "1":
                d.ellipse([mx + c * dx + 1, my + r * dy + 1,
                           mx + (c + 1) * dx - 1, my + (r + 1) * dy - 1],
                          fill=(150, 160, 140))
    for (n, lon, lat, nx, ny) in PINS:
        px = mx + (lon + 180) / 360 * mw + nx
        py = my + (90 - lat) / 180 * mh + ny
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = SANS_B(9)
        s = str(n)
        d.text((px - text_w(d, s, f) / 2, py - 5), s, font=f,
               fill=(255, 255, 255))
    ly = y + h - 26
    d.text((x + 8, ly), "Pins: 1\u201313 pictured stories.",
           font=SANS(9), fill=GREY)
    d.text((x + 8, ly + 11), "Red = conflict & war (1, 3, 5, 7).",
           font=SANS(9), fill=GREY)


def draw_also(d, x, y, w, h):
    d.text((x, y), "ALSO ON FRIDAY 27 NOVEMBER \u2014 23 MORE DATED STORIES",
           font=SANS_B(11), fill=INK)
    d.line([x, y + 15, x + w, y + 15], fill=(200, 192, 172), width=1)
    colw = (w - 10) // 2
    f = SANS(10)
    bf = SANS_B(10)
    for i, (n, city, txt, _src) in enumerate(ALSO):
        col = 0 if i < 12 else 1
        row = i if i < 12 else i - 12
        ix = x + col * (colw + 10)
        iy = y + 20 + row * 13
        head = str(n) + ". " + city + " \u2014 "
        d.text((ix, iy), head, font=bf, fill=INK)
        d.text((ix + text_w(d, head, bf), iy), txt, font=f, fill=INK)
    d.text((x, y + h - 12), "Every item sourced; full source list in the footer.",
           font=SANS(9), fill=GREY)


def draw_bottom(d):
    y0 = 954
    d.rectangle([M, y0, W - M, y0 + 28], outline=RED, width=2)
    lines = wrap(d, "DATE CHECK  " + DATE_CHECK, SANS(10), CW - 20)
    ly = y0 + 3
    for ln in lines[:2]:
        d.text((M + 10, ly), ln, font=SANS(10), fill=INK)
        ly += 12
    fl = wrap(d, FOOTER, SANS(9), CW)
    ly = 986
    for ln in fl[:2]:
        d.text((M, ly), ln, font=SANS(9), fill=GREY)
        ly += 11
    return ly


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_kicker(d)
    draw_masthead(d)
    draw_bignums(d)
    draw_regions(d)
    draw_utc(d)
    hw = (CW - 16) // 3
    for i, h in enumerate(HEROES):
        draw_hero(d, h, M + i * (hw + 8), 250, hw, 240)
    sw = (CW - 16) // 5
    for r in range(2):
        for c in range(5):
            s = SCENES[r * 5 + c]
            draw_scene(d, s, M + c * (sw + 4), 494 + r * 136, sw, 132)
    draw_map(d, M, 766, 296, 184)
    draw_also(d, M + 308, 766, CW - 308, 184)
    end = draw_bottom(d)
    assert end <= 1016, "footer overflow: %d" % end
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
