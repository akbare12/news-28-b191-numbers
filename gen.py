"""gen.py — renders entry.png for make.fun news-image-20261128.

Variant b191 ("numbers"): hero trio Kunar -> Taiwan -> Myanmar, gap stories
in cards 7-8 (Netanyahu-Eisenkot, Algeria), map bottom-left, DATE CHECK set C,
six-number strip directly under the headline. Canvas is 1024x1024.

Run:  python3 gen.py [out.png] [--check]
  --check measures every text block against its box and fails on overflow.
"""
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/liberation"
F_REG = FONT_DIR + "/LiberationSans-Regular.ttf"
F_BOLD = FONT_DIR + "/LiberationSans-Bold.ttf"
F_IT = FONT_DIR + "/LiberationSans-Italic.ttf"
F_BIT = FONT_DIR + "/LiberationSans-BoldItalic.ttf"

# ---- palette ------------------------------------------------------------
PAPER = (247, 243, 234)      # warm off-white page
INK = (22, 30, 46)           # near-black navy ink
NAVY = (22, 35, 58)          # header band
NAVY_SOFT = (43, 63, 96)
RED = (178, 34, 22)          # casualty red
RED_SOFT = (246, 224, 219)
BLUE = (30, 78, 138)
CARD = (255, 255, 255)
CARD_LINE = (206, 198, 178)
MUTED = (96, 100, 112)
STRIP_BG = (255, 241, 205)
STRIP_LINE = (224, 196, 120)
MAP_SEA = (214, 230, 242)
MAP_LAND = (238, 229, 200)
MAP_LINE = (176, 166, 130)
DATE_BG = (233, 228, 214)
PIL_DONE = (30, 122, 52)
PIL_CONFIRMED = (29, 78, 216)
PIL_REPORTED = (180, 83, 9)
PIL_SAID = (178, 34, 22)

OVERFLOWS = []


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy wrap by measured width; records overflow if a word alone is too wide."""
    words, lines, cur = s.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if text_w(draw, word, f) > max_w:
                OVERFLOWS.append("word too wide: %r" % word)
                lines.append(word)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, f, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def fit_block(draw, s, f, max_w, max_lines, label):
    """Wrap text; if it needs more lines than allowed, record an overflow."""
    lines = wrap(draw, s, f, max_w)
    if len(lines) > max_lines:
        OVERFLOWS.append("%s needs %d lines, max %d: %r"
                         % (label, len(lines), max_lines, s))
        lines = lines[:max_lines]
    return lines


def check_single(draw, s, f, max_w, label):
    if text_w(draw, s, f) > max_w:
        OVERFLOWS.append("%s too wide (%.0f > %d): %r"
                         % (label, text_w(draw, s, f), max_w, s))


def pil(draw, x, y, label, color):
    """Status pill; returns width used."""
    f = font(F_BOLD, 10)
    tw = text_w(draw, label, f)
    w = int(tw + 12)
    h = 16
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=color)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def pil_right(draw, right_x, y, label, color):
    """Status pill right-aligned so it ends at right_x; returns left x."""
    f = font(F_BOLD, 10)
    w = int(text_w(draw, label, f) + 12)
    pil(draw, right_x - w, y, label, color)
    return right_x - w


def scene_badge(draw, x, y, n):
    f = font(F_BOLD, 12)
    draw.ellipse([x, y, x + 22, y + 22], fill=RED)
    s = str(n)
    tw = text_w(draw, s, f)
    draw.text((x + 11 - tw / 2, y + 3), s, font=f, fill=(255, 255, 255))


def region_tag(draw, x, y, region, size=10):
    f = font(F_BOLD, size)
    draw.text((x, y + 1), region.upper(), font=f, fill=MUTED)
    return text_w(draw, region.upper(), f)


# ---- content ------------------------------------------------------------
HEROES = [
    {
        "n": 1, "region": "South Asia", "pil": ("CONFIRMED", PIL_CONFIRMED),
        "title": "BLAST BESIDE A SCHOOL IN KUNAR",
        "body": ("An explosion at a depot storing mining explosives beside a "
                 "school in Asadabad kills 10 and hurts 110."),
        "why": "Most of those wounded were children.",
        "badge": "10 DEAD \u00b7 110 HURT",
    },
    {
        "n": 2, "region": "East Asia", "pil": ("DONE", PIL_DONE),
        "title": "TAIWAN VOTES IN NINE-IN-ONE POLLS",
        "body": ("KMT 11 seats, DPP 10, IND 1. Chiang Wan-an keeps Taipei, "
                 "781,312 votes (53.72%). Nuclear referendum: Yes 61.99%. "
                 "Turnout 62.79%."),
        "why": "The DPP doubles its seats despite losing Taipei.",
        "badge": "53.7% \u00b7 11\u201310",
    },
    {
        "n": 3, "region": "Southeast Asia", "pil": ("REPORTED", PIL_REPORTED),
        "title": "WEDDING HIT BY AIR STRIKE IN MOE BYE",
        "body": ("A military air strike hits a wedding in Moe Bye, Myanmar. "
                 "At least 21 dead, five of them children."),
        "why": ("A wedding turned into a mass-casualty strike \u2014 at least "
                "21 dead, five of them children."),
        "badge": "21 DEAD",
    },
]

STRIP = [
    ("1,246", "drones Russia SAYS it downed overnight"),
    ("110", "hurt in the blast beside a Kunar school"),
    ("$13.1bn", "US Black Friday online sales \u2014 a record"),
    ("18\u20133", "ITLOS vote rejects Argentina's Falklands case"),
    ("12 years", "of Labor rule ends in Victoria, Australia"),
    ("53.7%", "Chiang Wan-an's winning share in Taipei"),
]

CARDS = [
    {"n": 4, "region": "Eastern Europe", "pil": ("SAID", PIL_SAID),
     "title": "RUSSIA CLAIMS 1,246 DRONES DOWNED",
     "body": "1,246 downed, 460+ headed for Moscow, it claims."},
    {"n": 5, "region": "Eastern Europe", "pil": ("REPORTED", PIL_REPORTED),
     "title": "UKRAINE: 162 DRONES, 141 SUPPRESSED",
     "body": "Kyiv: Russia launched 162 drones; 141 suppressed."},
    {"n": 6, "region": "Eastern Europe", "pil": ("REPORTED", PIL_REPORTED),
     "title": "AT LEAST 10 KILLED IN OVERNIGHT STRIKES",
     "body": "At least 10 killed in overnight strikes, officials say."},
    {"n": 7, "region": "Middle East", "pil": ("REPORTED", PIL_REPORTED),
     "title": "NETANYAHU OFFERS ROTATION DEAL",
     "body": "PM offers ex-general Eisenkot a rotation deal, reports say."},
    {"n": 8, "region": "Africa", "pil": ("DONE", PIL_DONE),
     "title": "ALGERIA VOTES IN LOCAL ELECTIONS",
     "body": "Algerians vote in local elections across the country."},
    {"n": 9, "region": "North America", "pil": ("DONE", PIL_DONE),
     "title": "MACY'S PARADE STEPS OFF IN NEW YORK",
     "body": "The Thanksgiving Day Parade marches through Manhattan."},
    {"n": 10, "region": "South America", "pil": ("DONE", PIL_DONE),
     "title": "PALMEIRAS EDGE ESTUDIANTES 1\u20130",
     "body": "Palmeiras win a fourth Copa Libertadores title."},
    {"n": 11, "region": "Oceania", "pil": ("DONE", PIL_DONE),
     "title": "LABOR'S 12-YEAR RULE ENDS IN VICTORIA",
     "body": "Conservatives win a landslide; Jess Wilson to be premier."},
    {"n": 12, "region": "Western Europe", "pil": ("REPORTED", PIL_REPORTED),
     "title": "DRONES REPELLED AT RAF LAKENHEATH",
     "body": "US forces say they repelled six drones over the UK base."},
    {"n": 13, "region": "Middle East", "pil": ("REPORTED", PIL_REPORTED),
     "title": "MARSA VIRGO HIJACKED AT SEA",
     "body": "Hijacked at 06:30 UTC; 19 crew shelter in the citadel."},
]

ALSO = [
    "Tirana: 30 hurt as student protest turns violent",
    "Gaza: Israeli strike kills two MSF staff",
    "Saudi defences down Houthi missile at Riyadh",
    "Ukraine offers Black Sea ceasefire; no reply",
    "Los Angeles shaken by quake at 17:30 UTC",
    "Figure skating: Malinin wins with 305.31",
    "Two American Airlines jets clip wings in DC",
    "Canada court upholds Quebec symbols ban",
    "South Sudan voter registration closes tonight",
    "El Ni\u00f1o floods hit towns in Peru and Ecuador",
    "Canary Islands: 8 bodies found on migrant boat",
    "Seoul police raid justice ministry over leak",
    "Poland extends Belarus border buffer 90 days",
    "Lithuania urges EU to list Russia's GRU as terrorists",
    "UK welfare portals down after cyber incident",
    "France marches against violence toward women",
    "Spain's leaders rally before Sunday snap vote",
    "Drone sighting halts Cologne airport flights",
    "Brazil names a new finance minister",
    "Ecuador violence toll reaches 34 since August",
    "Hunger spreads in northern Yemen",
    "West Bank health system 'suffocates'",
    "UN warns hunger will deepen in Middle East",
    "UN peacekeepers prepare to leave south Lebanon",
    "Senegal's youth risk lives to reach Europe",
    "China sends 33 warplanes, 8 warships near Taiwan",
    "Japan holds missile training in India",
    "Iran vows to break blockade of its ports",
    "Bahrain summons Lebanese envoy over remarks",
    "Australia enacts online safety bill for tech",
    "New Zealand take rugby third, 26\u20138 over England",
]

UTC_STRIP = ("ALL TIMES UTC \u00b7 05:30 Kunar blast \u00b7 06:30 Marsa Virgo seized "
             "\u00b7 13:15 Kamchatka \u00b7 13:30 Macy's parade \u00b7 16:21 Taiwan "
             "final count \u00b7 17:30 LA quake \u00b7 22:13 Palmeiras win")

DATE_LEFT = ("LEFT OUT \u2014 Merkury sunk 22 Nov \u00b7 Malinin world record 114.81, "
             "27 Nov \u00b7 Kuwait recalls Iran envoy, 26 Nov \u00b7 Bundestag "
             "\u20ac556bn budget, 27 Nov \u00b7 Mackenzie verdict, 27 Nov")
DATE_NEXT = ("NOT YET \u2014 Spain election 29 Nov \u00b7 OPEC+ meeting 29 Nov \u00b7 "
             "Qatar Grand Prix 29 Nov \u00b7 Davis Cup final 29 Nov")
DATE_MARKET = ("MARKET \u2014 Friday close: S&P 500 7,297.49, Brent $95.44 "
               "\u2014 no Saturday close")
HOW_SURE = ("HOW SURE \u2014 DONE happened \u00b7 CONFIRMED verified by several outlets "
            "\u00b7 REPORTED reported, not yet verified \u00b7 SAID claimed by one "
            "side \u2014 \u201c1,246 drones\u201d is SAID")
FOOTER = ("Sources: AP \u00b7 Reuters \u00b7 RFE/RL \u00b7 MSF \u00b7 ITLOS \u00b7 Adobe "
          "Analytics \u00b7 Saturday 28 November 2026")


# ---- sections -----------------------------------------------------------
def draw_header(draw):
    draw.rectangle([0, 0, W, 88], fill=NAVY)
    draw.rectangle([0, 88, W, 92], fill=RED)
    kicker = "THE WORLD IN ONE IMAGE  \u00b7  SATURDAY 28 NOVEMBER 2026"
    draw.text((16, 10), kicker, font=font(F_BOLD, 14), fill=(232, 196, 120))
    check_single(draw, kicker, font(F_BOLD, 14), W - 32, "kicker")
    headline = "A DEADLY SATURDAY AROUND THE WORLD"
    draw.text((16, 30), headline, font=font(F_BOLD, 34), fill=(255, 255, 255))
    check_single(draw, headline, font(F_BOLD, 34), W - 32, "headline")
    sub = "Three stories lead the day \u2014 a school blast in Kunar, a ballot in Taiwan, a wedding in Moe Bye."
    draw.text((16, 70), sub, font=font(F_REG, 13), fill=(198, 208, 224))
    check_single(draw, sub, font(F_REG, 13), W - 32, "subline")


def draw_strip(draw):
    y0, y1 = 96, 160
    draw.rectangle([8, y0, W - 8, y1], fill=STRIP_BG, outline=STRIP_LINE, width=1)
    n = len(STRIP)
    cw = (W - 16) / n
    for i, (num, label) in enumerate(STRIP):
        x = 8 + i * cw
        if i:
            draw.line([x, y0 + 8, x, y1 - 8], fill=STRIP_LINE, width=1)
        cx = x + 10
        wbox = cw - 20
        draw.text((cx, y0 + 5), num, font=font(F_BOLD, 25), fill=RED)
        check_single(draw, num, font(F_BOLD, 25), wbox, "strip num %s" % num)
        lines = fit_block(draw, label, font(F_REG, 11), wbox, 2,
                          "strip label %s" % num)
        draw_lines(draw, lines, cx, y0 + 34, font(F_REG, 11), INK, 13)


def draw_heroes(draw):
    y0, y1 = 166, 396
    cw = (W - 16 - 2 * 10) / 3
    for i, hero in enumerate(HEROES):
        x = 8 + i * (cw + 10)
        draw.rectangle([x, y0, x + cw, y1], fill=CARD, outline=CARD_LINE, width=1)
        draw.rectangle([x, y0, x + cw, y0 + 4], fill=RED)
        px, py = x + 12, y0 + 12
        scene_badge(draw, px, py, hero["n"])
        rw = region_tag(draw, px + 30, py + 4, hero["region"])
        label, color = hero["pil"]
        pil_left = pil_right(draw, x + cw - 12, py + 3, label, color)
        if px + 30 + rw + 6 > pil_left:
            OVERFLOWS.append("hero %d region overlaps pil" % hero["n"])
        tx = x + 12
        tw = cw - 24
        title_lines = fit_block(draw, hero["title"], font(F_BOLD, 19), tw, 2,
                                "hero %d title" % hero["n"])
        y = draw_lines(draw, title_lines, tx, y0 + 44, font(F_BOLD, 19), INK, 22)
        body_lines = fit_block(draw, hero["body"], font(F_REG, 13), tw, 3,
                               "hero %d body" % hero["n"])
        y = draw_lines(draw, body_lines, tx, y + 6, font(F_REG, 13), INK, 16)
        why_lines = fit_block(draw, hero["why"], font(F_IT, 12), tw, 2,
                              "hero %d why" % hero["n"])
        y = draw_lines(draw, why_lines, tx, y + 6, font(F_IT, 12), NAVY_SOFT, 15)
        bf = font(F_BOLD, 13)
        btw = text_w(draw, hero["badge"], bf)
        bx = x + 12
        by = y1 - 30
        draw.rounded_rectangle([bx, by, bx + btw + 16, by + 22], radius=11,
                               fill=RED)
        draw.text((bx + 8, by + 3), hero["badge"], font=bf, fill=(255, 255, 255))


def draw_utc_strip(draw):
    f = font(F_REG, 12)
    check_single(draw, UTC_STRIP, f, W - 32, "utc strip")
    draw.text((16, 406), UTC_STRIP, font=f, fill=MUTED)


def draw_cards(draw):
    y0 = 432
    rows = [CARDS[:5], CARDS[5:]]
    cw = (W - 16 - 4 * 10) / 5
    ch = 112
    for r, row in enumerate(rows):
        y = y0 + r * (ch + 10)
        for i, card in enumerate(row):
            x = 8 + i * (cw + 10)
            draw.rectangle([x, y, x + cw, y + ch], fill=CARD,
                           outline=CARD_LINE, width=1)
            px, py = x + 10, y + 8
            scene_badge(draw, px, py, card["n"])
            region_tag(draw, px + 28, py + 5, card["region"], size=9)
            tx = x + 10
            tw = cw - 20
            title_lines = fit_block(draw, card["title"], font(F_BOLD, 13),
                                    tw, 2, "card %d title" % card["n"])
            yy = draw_lines(draw, title_lines, tx, y + 34,
                            font(F_BOLD, 13), INK, 15)
            body_lines = fit_block(draw, card["body"], font(F_REG, 11),
                                   tw, 2, "card %d body" % card["n"])
            draw_lines(draw, body_lines, tx, yy + 4, font(F_REG, 11), INK, 13)
            label, color = card["pil"]
            pil(draw, tx, y + ch - 18, label, color)


# ---- map (bottom-left) ---------------------------------------------------
MAP_PANEL = (8, 672, 400, 896)  # x0, y0, x1, y1
LAND = [
    [(28, 42), (60, 18), (118, 14), (138, 34), (128, 58), (96, 72),
     (58, 78), (34, 64)],                                   # North America
    [(118, 104), (150, 96), (168, 112), (162, 152), (142, 178),
     (124, 150), (112, 124)],                               # South America
    [(196, 34), (226, 26), (246, 34), (240, 52), (214, 58),
     (198, 48)],                                            # Europe
    [(198, 72), (238, 66), (262, 76), (268, 108), (248, 148),
     (222, 158), (204, 120), (194, 92)],                    # Africa
    [(248, 26), (300, 12), (360, 16), (380, 40), (366, 66), (336, 84),
     (300, 78), (268, 64), (250, 44)],                      # Asia
    [(322, 140), (352, 134), (366, 146), (352, 162), (328, 158)],  # Oceania
]
PINS = [  # (x, y) in map-local coords, scenes 1-13
    (302, 52), (352, 58), (326, 66), (238, 34), (220, 44), (238, 52),
    (216, 64), (198, 66), (72, 48), (142, 142), (344, 152), (206, 32),
    (262, 92),
]


def draw_map(draw):
    x0, y0, x1, y1 = MAP_PANEL
    draw.rectangle([x0, y0, x1, y1], fill=CARD, outline=CARD_LINE, width=1)
    title = "WHERE IT HAPPENED \u2014 PINS = PICTURES 1\u201313"
    draw.text((x0 + 10, y0 + 8), title, font=font(F_BOLD, 13), fill=INK)
    check_single(draw, title, font(F_BOLD, 13), x1 - x0 - 20, "map title")
    mx, my = x0 + 4, y0 + 30
    draw.rectangle([mx, my, mx + 384, my + 186], fill=MAP_SEA)
    for poly in LAND:
        pts = [(mx + px, my + py) for px, py in poly]
        draw.polygon(pts, fill=MAP_LAND, outline=MAP_LINE)
    pf = font(F_BOLD, 10)
    for n, (px, py) in enumerate(PINS, start=1):
        cx, cy = mx + px, my + py
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                     outline=(255, 255, 255), width=1)
        s = str(n)
        tw = text_w(draw, s, pf)
        draw.text((cx - tw / 2, cy - 6), s, font=pf, fill=(255, 255, 255))


def draw_also(draw):
    x0, y0, x1, y1 = 410, 672, 1016, 896
    draw.rectangle([x0, y0, x1, y1], fill=CARD, outline=CARD_LINE, width=1)
    title = "ALSO \u2014 14\u201344"
    draw.text((x0 + 10, y0 + 8), title, font=font(F_BOLD, 13), fill=INK)
    col_w = (x1 - x0 - 20 - 12) / 2
    f = font(F_REG, 11)
    for idx, item in enumerate(ALSO):
        n = 14 + idx
        col = 0 if idx < 16 else 1
        row = idx if idx < 16 else idx - 16
        x = x0 + 10 + col * (col_w + 12)
        y = y0 + 32 + row * 12
        line = "%d. %s" % (n, item)
        check_single(draw, line, f, col_w, "also %d" % n)
        draw.text((x, y), line, font=f, fill=INK)


def draw_datecheck(draw):
    y0, y1 = 904, 1024
    draw.rectangle([8, y0, W - 8, y1], fill=DATE_BG, outline=CARD_LINE, width=1)
    rows = [
        (DATE_LEFT, font(F_BOLD, 12), INK),
        (DATE_NEXT, font(F_BOLD, 12), INK),
        (DATE_MARKET, font(F_REG, 12), INK),
        (HOW_SURE, font(F_REG, 11), MUTED),
        (FOOTER, font(F_REG, 10), MUTED),
    ]
    y = y0 + 7
    for text, f, fill in rows:
        check_single(draw, text, f, W - 40, "datecheck row")
        draw.text((16, y), text, font=f, fill=fill)
        y += 22 if f.size >= 12 else 20


def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_strip(draw)
    draw_heroes(draw)
    draw_utc_strip(draw)
    draw_cards(draw)
    draw_map(draw)
    draw_also(draw)
    draw_datecheck(draw)
    img.save(out_path, "PNG", optimize=True)
    return img


def main():
    check_only = "--check" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--check"]
    out_path = args[0] if args else "entry.png"
    render(out_path)
    if OVERFLOWS:
        print("OVERFLOW %d" % len(OVERFLOWS))
        for o in OVERFLOWS:
            print(" - " + o)
        sys.exit(1)
    print("OK 0 overflow")
    print("WROTE %s" % out_path)


if __name__ == "__main__":
    main()
