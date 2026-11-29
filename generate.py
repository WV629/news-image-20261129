#!/usr/bin/env python3
"""Draw the Sunday 29 November 2026 world-news poster (1024x1024).

The page follows the champion broadsheet the 22-26 Nov post-mortems
converged on: a date masthead, a red headline strip, a strip of real
timed events, three hero stories with big flat scenes across the top
half, a THE DAY IN NUMBERS band, region pills, ten mid cards in two
rows of five (each with its own large visual panel and a credibility
tag), twenty-three one-line briefs beside a world map with numbered
pins, a DATE CHECK strip and a HOW SURE legend. 36 stories, all
reported on 29 Nov 2026 (happened that day, or first reported that day,
in at least one time zone) with a source on each. Stories first
reported 27-28 Nov - the Afghanistan school blast, the Victoria
landslide, the Saudi-Houthi capital strikes, Russia's 1,246-drone
claim, Black Friday's $13.1bn final and the United Fidelity bank
failure - are listed in DATE CHECK and appear nowhere else in the
image. Two date traps fixed in this revision: Taiwan's local elections
were held Sat 28 Nov, so hero 2 reports the completed 29 Nov tally,
not voting day; the Mayon eruption was 30 Oct, so it is out entirely.
Pure Pillow, no network, byte-identical on every run.
"""
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = (1024, 1024)
C = {
    "paper": (248, 244, 236), "ink": (24, 24, 24), "red": (186, 16, 28),
    "navy": (18, 32, 60), "teal": (13, 110, 102), "gold": (176, 84, 8),
    "grey": (104, 99, 88), "line": (208, 201, 186), "card": (255, 255, 255),
    "body": (60, 58, 52),
}
TAGC = {"CONFIRMED": (18, 110, 60), "OFFICIAL": (18, 60, 110),
        "REPORTED": (150, 110, 10), "CLAIM": (170, 60, 30)}

SERIF = ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
SAN_B = ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
SAN_R = ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def load_font(bold, size, serif=False):
    for path in (SERIF if serif else SAN_B if bold else SAN_R):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def fit(draw, text, fnt, width, limit):
    """Wrap text greedily to at most `limit` lines, ellipsising the tail."""
    out, rest = [], text.split()
    while rest and len(out) < limit:
        line, i = "", 0
        while i < len(rest):
            cand = (line + " " + rest[i]).strip()
            if draw.textlength(cand, font=fnt) <= width:
                line, i = cand, i + 1
            else:
                break
        if not line:
            line, i = rest[0], 1
        out.append(line)
        rest = rest[i:]
    if rest and out:
        tail = out[-1]
        while tail and draw.textlength(tail + " ...", font=fnt) > width:
            tail = tail.rsplit(" ", 1)[0] if " " in tail else ""
        out[-1] = (tail + " ...") if tail else "..."
    return out


def tag(draw, x, y, label):
    fnt = load_font(True, 10)
    w = draw.textlength(label, font=fnt) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=TAGC[label])
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))


def marker(draw, x, y, n):
    draw.ellipse([x - 8, y - 8, x + 8, y + 8], fill=C["red"],
                 outline=(255, 255, 255), width=2)
    fnt = load_font(True, 10)
    s = str(n)
    draw.text((x - draw.textlength(s, font=fnt) / 2, y - 6), s, font=fnt,
              fill=(255, 255, 255))


# ------------------------------------------------------------------ stories
# Each story is one tuple: (number, place, region, credibility tag,
# source, headline, body, art kind, big number or word).
# Region codes: NA North America, SA Latin America, EU Europe,
# ME Middle East, AF Africa, SAS South Asia, EA East Asia,
# SEA Southeast Asia, OC Oceania.
HEROES = [
    (1, "MADRID", "EU", "CONFIRMED", "Newsquawk / Clash Report",
     "SPAIN PICKS A NEW CONGRESS IN SNAP VOTE",
     "38.6m voters choose 350 seats; PP ahead in polls, Vox may share power.",
     "ballot", "350"),
    (2, "TAIPEI", "EA", "CONFIRMED", "CNA / AsiaOne",
     "KMT KEEPS TAIPEI; DPP DOUBLES ITS SEATS",
     "Chiang Wan-an wins a second term, 53.8% to 45.6%; KMT takes 11 of 22 races.",
     "sun", "53.8%"),
    (3, "LOS ANGELES", "NA", "REPORTED", "USGS / Times Now",
     "5.0 QUAKE RATTLES LA, BIGGEST SINCE 2014",
     "Quake off Manhattan Beach; 40+ aftershocks, strongest M4.5; no major damage.",
     "quake", "5.0"),
]

NUMBERS = [
    ("38.6M", "voters pick Spain's\nnext Congress"),
    ("350", "seats up for grabs\nin Madrid"),
    ("5.0", "LA quake, the biggest\nthere since 2014"),
    ("6.7", "Kamchatka quake,\n188 km deep"),
    ("\u00a3340BN", "UK benefits system\nbreached"),
    ("40+", "aftershocks\noff LA"),
]

CARDS = [
    (4, "KAMCHATKA", "RU", "CONFIRMED", "Fox Weather",
     "KAMCHATKA SHAKEN BY 6.7, 188 KM DOWN",
     "Deep tremor near Yelizovo; no casualties reported.",
     "quake", "6.7"),
    (5, "NEW DELHI", "SAS", "REPORTED", "AP",
     "INDIA WIDENS TAINTED-WATER CRACKDOWN",
     "Bottled-water sweep grows after infections surface.",
     "drop", "WATER"),
    (6, "SEOUL", "EA", "REPORTED", "AP",
     "SEOUL WATCHES FOR A POSSIBLE KIM TRIP",
     "South Korea tracks signs Kim Jong Un may visit China.",
     "star", "KIM?"),
    (7, "WASHINGTON", "NA", "REPORTED", "Times Now",
     "US NAVY PUSHES NUCLEAR CRUISE MISSILE",
     "Navy advances a nuclear-armed missile for attack subs.",
     "missile", "NUCLEAR"),
    (8, "LONDON", "EU", "REPORTED", "Times Now",
     "UK \u00a3340BN BENEFITS SYSTEM HACKED",
     "Welfare network breached in a wave of Western cyberattacks.",
     "lock", "\u00a3340BN"),
    (9, "WASHINGTON", "NA", "REPORTED", "Times Now",
     "EPSTEIN AT TRUMP'S 1993 WEDDING, REVEALED",
     "Photos put Epstein at Trump and Marla Maples' 1993 wedding.",
     "camera", "1993"),
    (10, "OTTAWA", "NA", "REPORTED", "Times Now",
     "CANADA TIGHTENS BORDER RULES FROM 1 DEC",
     "New entry rules for Americans crossing from 1 December.",
     "flag", "DEC 1"),
    (11, "MYANMAR", "SEA", "REPORTED", "Times Now",
     "MYANMAR AIR STRIKES KILL DOZENS",
     "Strikes hit nationwide, from weddings to classrooms.",
     "jet", "DOZENS"),
    (12, "GAZA", "ME", "REPORTED", "Daily Morning Voice",
     "ISRAELI STRIKE KILLS 2 AT GAZA CLINIC",
     "MSF says two of its staff died in a strike on a Gaza clinic.",
     "cross", "2 KILLED"),
    (13, "WELLINGTON", "OC", "REPORTED", "Daily Jagran",
     "NZ COALITION SEEKS CENTRIST SUPPORT",
     "Coalition courts the Centrist Party after losing its majority.",
     "ballot", "TALKS"),
]

# (text, source, region)
BRIEFS = [
    ("Chinese shoppers cool on the puffer-jacket push.", "Manila Times", "EA"),
    ("Centre proposes freezing Lok Sabha seat shares until 2051.", "Daily Jagran", "SAS"),
    ("Rajnath tells Congress Modi is 'not going anywhere'.", "Newsmriti", "SAS"),
    ("Rahul, Akhilesh and Mamata to join 12 Dec Constitution march.", "Daily Jagran", "SAS"),
    ("Supreme Court clears the way for Hockey India elections.", "Daily Jagran", "SAS"),
    ("Railways opens bookings for the Ayodhya-Janakpur train.", "Daily Jagran", "SAS"),
    ("Zelenskyy urges US to press Russia; questions Trump on Putin.", "Newsmriti", "EU"),
    ("Erdogan signs off Mecca defence pact with Pakistan and Saudis.", "Daily Jagran", "ME"),
    ("Chinese military rehearses new Taiwan landing tactics.", "Daily Jagran", "EA"),
    ("Suspected Iranian drones targeted a British base housing US jets.", "Times Now", "ME"),
    ("Netanyahu offers rival Eisenkot first shot at the PM job.", "Times Now", "ME"),
    ("Trump approval down 16 points among voters without degrees.", "Times Now", "NA"),
    ("Zelenskyy: Ukraine kept allies in the dark on Libya warship op.", "Times Now", "EU"),
    ("Indian man ambushed on a Peru highway; robbers fire 30 rounds.", "Times Now", "SA"),
    ("French students call for nationwide school blockades.", "France 24", "EU"),
    ("F1 title fight reaches the Qatar GP under the lights tonight.", "Formula 1", "ME"),
    ("All hostages freed after a 16-hour siege in Colombia.", "Qatar Tribune", "SA"),
    ("El Ni\u00f1o floods swamp Peruvian cities.", "Manila Times", "SA"),
    ("Eight killed as a Peru military helicopter crashes.", "Manila Times", "SA"),
    ("Australia drops Nathan Lyon after 13 years as top spinner.", "Daily Jagran", "OC"),
    ("Tarique Rahman: keep schools free of factionalism, Dhaka PM says.", "Daily Morning Voice", "SAS"),
    ("Thousands demand PM Rama quit as Albania protests turn violent.", "Times Now", "EU"),
    ("Kashmiri man drowns fording the Kishanganga to cross the LoC.", "Newsmriti", "SAS"),
]

REGIONS = [("NORTH AMERICA", "NA"), ("EUROPE", "EU"), ("MIDDLE EAST", "ME"),
           ("SOUTH ASIA", "SAS"), ("EAST ASIA", "EA"),
           ("SOUTHEAST ASIA", "SEA"), ("LATIN AMERICA", "SA"), ("OCEANIA", "OC"),
           ("RUSSIA", "RU")]

DATECHECK = [
    ("Afghanistan school blast kills 10, 110 hurt", "Sat 28 Nov"),
    ("Victoria: conservatives win landslide, end 12 yrs of Labor", "Sat 28 Nov"),
    ("Saudi-Houthi strikes trade hits on Riyadh & Sanaa", "Sat 28 Nov"),
    ("Russia says 1,246 Ukraine drones downed overnight", "Sat 28 Nov"),
    ("Black Friday online sales hit $13.1bn", "Sat 28 Nov"),
    ("United Fidelity Bank shut, biggest US failure since 2024", "Fri 27 Nov"),
]

PINS = {1: (140, 34), 2: (262, 52), 3: (38, 48), 4: (272, 18), 5: (215, 52),
        6: (258, 38), 7: (56, 34), 8: (152, 14), 9: (70, 46), 10: (48, 24),
        11: (228, 58), 12: (178, 42), 13: (288, 96)}


# --------------------------------------------------------------------- art
def scene(draw, box, kind, big, bg):
    """Flat illustration for a hero card: a simple motif plus a big word."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    cx = (x0 + x1) // 2
    white = (255, 255, 255)
    if kind == "bags":
        for bx, bh, shade in ((x0 + 26, 58, (235, 120, 40)),
                              (cx - 30, 68, (250, 190, 40)),
                              (x1 - 86, 58, (120, 200, 220))):
            draw.rectangle([bx, y0 + 84 - bh, bx + 56, y0 + 84], fill=shade)
            draw.arc([bx + 12, y0 + 84 - bh - 16, bx + 44, y0 + 84 - bh + 8],
                     180, 360, fill=shade, width=4)
        for xx in (x0 + 14, x1 - 46):
            draw.ellipse([xx, y0 + 12, xx + 26, y0 + 38], fill=white)
    elif kind == "ballot":
        draw.rectangle([cx - 40, y0 + 40, cx + 40, y0 + 84], fill=white)
        draw.rectangle([cx - 48, y0 + 32, cx + 48, y0 + 42], fill=(240, 240, 240))
        draw.rectangle([cx - 12, y0 + 34, cx + 12, y0 + 40], fill=bg)
        draw.polygon([(cx - 52, y0 + 8), (cx - 30, y0 + 8), (cx - 30, y0 + 34),
                      (cx - 52, y0 + 34)], fill=white)
        draw.polygon([(cx - 46, y0 + 22), (cx - 40, y0 + 28), (cx - 32, y0 + 16)],
                     fill=(18, 110, 60))
        draw.ellipse([x0 + 16, y0 + 12, x0 + 40, y0 + 36], fill=(255, 210, 90))
        draw.ellipse([x1 - 40, y0 + 10, x1 - 16, y0 + 34], fill=white)
    elif kind == "night":
        draw.rectangle([x0, y1 - 30, x1, y1], fill=(10, 16, 34))
        for bx, bh in ((x0 + 18, 44), (x0 + 66, 58), (x0 + 118, 40),
                       (x0 + 168, 52), (x0 + 218, 46), (x0 + 262, 36)):
            draw.rectangle([bx, y1 - 30 - bh, bx + 36, y1 - 30], fill=(40, 48, 70))
        draw.ellipse([cx - 30, y0 + 30, cx + 30, y0 + 84], fill=(240, 90, 20))
        draw.ellipse([cx - 16, y0 + 46, cx + 16, y0 + 84], fill=(250, 190, 40))
        for px, py in ((x0 + 22, y0 + 12), (x1 - 30, y0 + 16), (x0 + 60, y0 + 24),
                       (cx + 60, y0 + 10)):
            draw.ellipse([px, py, px + 4, py + 4], fill=white)
    elif kind == "sun":
        draw.ellipse([cx - 34, y0 + 8, cx + 34, y0 + 66], fill=(255, 210, 90))
        draw.ellipse([cx - 22, y0 + 20, cx + 22, y0 + 54], fill=(250, 160, 40))
        draw.rectangle([cx - 42, y0 + 58, cx + 42, y0 + 84], fill=white)
        draw.rectangle([cx - 50, y0 + 50, cx + 50, y0 + 60], fill=(240, 240, 240))
        draw.line([cx - 14, y0 + 70, cx - 4, y0 + 80, cx + 16, y0 + 62],
                  fill=(18, 110, 60), width=4)
    elif kind == "quake":
        draw.rectangle([x0, y1 - 26, x1, y1], fill=(30, 26, 22))
        for bx, bh in ((x0 + 16, 40), (x0 + 64, 54), (x0 + 116, 44),
                       (x0 + 168, 58), (x0 + 220, 42), (x0 + 264, 34)):
            draw.rectangle([bx, y1 - 26 - bh, bx + 34, y1 - 26], fill=(70, 62, 52))
        draw.line([x0 + 10, y1 - 26, x0 + 90, y1 - 52, x0 + 150, y1 - 30,
                   x0 + 230, y1 - 58, x1 - 10, y1 - 34], fill=(255, 210, 90),
                  width=4)
        draw.ellipse([cx - 26, y0 + 12, cx + 26, y0 + 52], fill=(255, 210, 90))
    fnt = load_font(True, 30)
    draw.text((x1 - draw.textlength(big, font=fnt) - 10, y1 - 40), big,
              font=fnt, fill=white)


def panel(draw, box, kind, big, bg):
    """Big visual panel for a mid card: a simple motif plus a big word."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    cx = (x0 + x1) // 2
    white = (255, 255, 255)
    if kind in ("sea", "oil"):
        for yy in (y0 + 22, y0 + 38, y0 + 54):
            draw.arc([x0 + 14, yy - 10, x1 - 14, yy + 16], 0, 180,
                     fill=white, width=3)
        draw.polygon([(cx - 34, y0 + 10), (cx + 34, y0 + 10), (cx, y0 + 34)],
                     fill=white)
    elif kind == "chess":
        for i in range(5):
            for j in range(3):
                if (i + j) % 2 == 0:
                    draw.rectangle([x0 + 12 + i * 16, y0 + 10 + j * 16,
                                    x0 + 28 + i * 16, y0 + 26 + j * 16],
                                   fill=white)
        draw.ellipse([cx + 20, y0 + 12, cx + 40, y0 + 32], fill=white)
    elif kind == "missile":
        draw.polygon([(cx - 6, y0 + 6), (cx + 6, y0 + 6), (cx, y0 + 26)],
                     fill=white)
        draw.rectangle([cx - 6, y0 + 26, cx + 6, y0 + 48], fill=white)
    elif kind == "court":
        for xx in (x0 + 18, cx - 4, x1 - 34):
            draw.rectangle([xx, y0 + 14, xx + 14, y0 + 44], fill=white)
        draw.rectangle([x0 + 10, y0 + 44, x1 - 10, y0 + 50], fill=white)
    elif kind in ("jet", "radar"):
        draw.polygon([(x0 + 20, y0 + 38), (x1 - 30, y0 + 26), (x1 - 14, y0 + 32),
                      (x1 - 30, y0 + 38), (x0 + 20, y0 + 44)], fill=white)
        draw.polygon([(cx - 10, y0 + 14), (cx + 6, y0 + 14), (cx + 2, y0 + 34),
                      (cx - 14, y0 + 34)], fill=white)
        draw.polygon([(cx + 8, y0 + 40), (cx + 22, y0 + 40), (cx + 16, y0 + 52),
                      (cx + 4, y0 + 52)], fill=white)
    elif kind == "down":
        draw.line([x0 + 18, y0 + 16, cx, y0 + 34, x1 - 18, y0 + 52],
                  fill=white, width=5)
        draw.polygon([(x1 - 18, y0 + 52), (x1 - 34, y0 + 46), (x1 - 30, y0 + 60)],
                     fill=white)
    elif kind == "chart":
        draw.line([x0 + 16, y0 + 52, x0 + 60, y0 + 36, x0 + 104, y0 + 42,
                   x0 + 148, y0 + 22], fill=white, width=5)
        draw.polygon([(x0 + 148, y0 + 22), (x0 + 160, y0 + 22), (x0 + 148, y0 + 34)],
                     fill=white)
    elif kind == "storm":
        draw.ellipse([cx - 34, y0 + 12, cx + 10, y0 + 40], fill=white)
        draw.ellipse([cx - 10, y0 + 6, cx + 34, y0 + 34], fill=white)
        draw.polygon([(cx - 6, y0 + 36), (cx + 8, y0 + 36), (cx - 2, y0 + 52),
                      (cx + 12, y0 + 52), (cx - 8, y0 + 74), (cx + 2, y0 + 52),
                      (cx - 10, y0 + 52)], fill=(255, 210, 90))
    elif kind == "shield":
        draw.polygon([(cx, y0 + 8), (cx + 26, y0 + 18), (cx + 26, y0 + 44),
                      (cx, y0 + 62), (cx - 26, y0 + 44), (cx - 26, y0 + 18)],
                     fill=white)
        draw.line([cx - 12, y0 + 34, cx - 4, y0 + 44, cx + 14, y0 + 24],
                  fill=bg, width=4)
    elif kind == "bat":
        draw.rectangle([cx - 24, y0 + 10, cx - 8, y0 + 52], fill=white)
        draw.rectangle([cx - 22, y0 + 52, cx - 10, y0 + 66], fill=white)
        draw.ellipse([cx + 12, y0 + 14, cx + 34, y0 + 36], fill=(255, 210, 90))
    elif kind == "quake":
        draw.line([x0 + 10, y0 + 56, x0 + 60, y0 + 30, x0 + 110, y0 + 52,
                   x0 + 160, y0 + 28], fill=white, width=4)
        draw.ellipse([cx - 24, y0 + 8, cx + 24, y0 + 44], fill=(255, 210, 90))
    elif kind == "drop":
        draw.polygon([(cx, y0 + 6), (cx + 22, y0 + 34), (cx + 22, y0 + 44),
                      (cx, y0 + 56), (cx - 22, y0 + 44), (cx - 22, y0 + 34)],
                     fill=white)
        draw.ellipse([cx - 22, y0 + 28, cx + 22, y0 + 56], fill=white)
    elif kind == "star":
        draw.polygon([(cx, y0 + 6), (cx + 10, y0 + 26), (cx + 32, y0 + 28),
                      (cx + 16, y0 + 42), (cx + 22, y0 + 62), (cx, y0 + 50),
                      (cx - 22, y0 + 62), (cx - 16, y0 + 42), (cx - 32, y0 + 28),
                      (cx - 10, y0 + 26)], fill=(255, 210, 90))
    elif kind == "lock":
        lx = x0 + 34
        draw.rectangle([lx - 18, y0 + 28, lx + 18, y0 + 60], fill=white)
        draw.arc([lx - 12, y0 + 10, lx + 12, y0 + 36], 180, 360, fill=white,
                 width=5)
        draw.ellipse([lx - 3, y0 + 38, lx + 3, y0 + 44], fill=bg)
        draw.rectangle([lx - 2, y0 + 42, lx + 2, y0 + 52], fill=bg)
    elif kind == "camera":
        draw.rectangle([cx - 34, y0 + 18, cx + 34, y0 + 62], fill=white)
        draw.ellipse([cx - 14, y0 + 28, cx + 14, y0 + 56], fill=bg)
        draw.ellipse([cx - 8, y0 + 34, cx + 8, y0 + 50], fill=white)
        draw.rectangle([cx - 12, y0 + 10, cx + 12, y0 + 18], fill=white)
    elif kind == "flag":
        draw.rectangle([cx - 4, y0 + 10, cx, y0 + 66], fill=white)
        draw.polygon([(cx, y0 + 10), (cx + 36, y0 + 18), (cx, y0 + 28)],
                     fill=(255, 210, 90))
    elif kind == "cross":
        kx = x0 + 34
        draw.rectangle([kx - 7, y0 + 10, kx + 7, y0 + 56], fill=white)
        draw.rectangle([kx - 22, y0 + 22, kx + 22, y0 + 36], fill=white)
    size = 30
    while size > 14 and draw.textlength(big, font=load_font(True, size)) > (x1 - x0) - 16:
        size -= 2
    fnt = load_font(True, size)
    draw.text((x1 - draw.textlength(big, font=fnt) - 8, y1 - size - 8), big,
              font=fnt, fill=white)


# ------------------------------------------------------------------ checks
def validate():
    """Sanity-check the story list before drawing anything."""
    total = len(HEROES) + len(CARDS) + len(BRIEFS)
    assert total == 36, f"expected 36 stories, got {total}"
    regions = {s[2] for s in HEROES + CARDS} | {b[2] for b in BRIEFS}
    assert len(regions) == 9, f"expected 9 regions, got {len(regions)}"
    assert len(DATECHECK) == 6, f"expected 6 date-check items, got {len(DATECHECK)}"
    assert len(PINS) == 13, f"expected 13 map pins, got {len(PINS)}"
    print(f"{total} stories, {len(regions)} regions, "
          f"{len(DATECHECK)} date-check items, {len(PINS)} pins")


# ------------------------------------------------------------------ build
def build():
    im = Image.new("RGB", SIZE, C["paper"])
    draw = ImageDraw.Draw(im)
    mx = 24
    # date masthead
    draw.text((mx, 14), "SUNDAY 29 NOVEMBER 2026",
              font=load_font(True, 40, serif=True), fill=C["ink"])
    draw.text((mx, 60), "THE WORLD IN ONE PAGE  \u00b7  36 dated stories  \u00b7  9 regions",
              font=load_font(True, 15), fill=C["grey"])
    draw.text((SIZE[0] - mx - 150, 22), "ONE DAY.",
              font=load_font(True, 26, serif=True), fill=C["red"])
    draw.text((SIZE[0] - mx - 150, 52), "EVERY REGION.",
              font=load_font(True, 15), fill=C["ink"])
    draw.line([mx, 84, SIZE[0] - mx, 84], fill=C["ink"], width=2)
    # red strip with the three top stories
    draw.rectangle([mx, 90, SIZE[0] - mx, 114], fill=C["red"])
    strip = ("1  SPAIN VOTES   \u2022   2  KMT KEEPS TAIPEI   \u2022   "
             "3  LA 5.0 QUAKE")
    draw.text((mx + 10, 97), strip, font=load_font(True, 15), fill=(255, 255, 255))
    # timed events through the day, each in its own local time
    draw.text((mx, 120), "SUNDAY, LOCAL TIMES", font=load_font(True, 11), fill=C["red"])
    draw.line([mx + 170, 128, SIZE[0] - mx, 128], fill=C["line"], width=2)
    marks = [("01:25", "Kamchatka 6.7, PETT"), ("09:00", "Spain polls open"),
             ("19:00", "Qatar GP under lights"), ("20:00", "Spain polls close"),
             ("21:00", "First Spain count")]
    step = (SIZE[0] - 2 * mx - 170) / 4
    for i, (when, what) in enumerate(marks):
        x = mx + 170 + i * step
        draw.ellipse([x - 3, 125, x + 3, 131], fill=C["red"])
        tw = draw.textlength(when, font=load_font(True, 9))
        tx = min(max(x - tw / 2, mx + 170), SIZE[0] - mx - tw)
        draw.text((tx, 115), when, font=load_font(True, 9), fill=C["ink"])
        lw = draw.textlength(what, font=load_font(False, 9))
        lx = min(max(x - lw / 2, mx + 170), SIZE[0] - mx - lw)
        draw.text((lx, 133), what, font=load_font(False, 9), fill=C["grey"])
    # three hero cards across the top half
    hy, hh = 142, 194
    hw = (SIZE[0] - 2 * mx - 2 * 12) // 3
    bgs = [C["navy"], C["teal"], C["gold"]]
    for i, (n, place, region, badge, src, head, body, art, big) in enumerate(HEROES):
        x0 = mx + i * (hw + 12)
        x1 = x0 + hw
        draw.rounded_rectangle([x0, hy, x1, hy + hh], radius=8, fill=C["card"],
                               outline=C["line"], width=1)
        scene(draw, (x0 + 1, hy + 1, x1 - 1, hy + 84), art, big, bgs[i])
        marker(draw, x0 + 16, hy + 16, n)
        draw.text((x0 + 10, hy + 90), place, font=load_font(True, 11), fill=C["red"])
        for j, ln in enumerate(fit(draw, head, load_font(True, 17), hw - 20, 2)):
            draw.text((x0 + 10, hy + 104 + j * 20), ln, font=load_font(True, 17),
                      fill=C["ink"])
        for j, ln in enumerate(fit(draw, body, load_font(False, 12.5), hw - 20, 2)):
            draw.text((x0 + 10, hy + 142 + j * 15), ln, font=load_font(False, 12.5),
                      fill=C["body"])
        draw.text((x0 + 10, hy + hh - 16), src, font=load_font(False, 10),
                  fill=C["grey"])
        tag(draw, x1 - 78, hy + hh - 18, badge)
    # the numbers band
    ny = 344
    draw.rectangle([mx, ny, SIZE[0] - mx, ny + 48], fill=C["navy"])
    draw.text((mx + 12, ny + 7), "THE DAY\nIN NUMBERS", font=load_font(True, 12),
              fill=(255, 255, 255))
    seg = (SIZE[0] - 2 * mx - 150) // 6
    for i, (num, cap) in enumerate(NUMBERS):
        x = mx + 150 + i * seg
        draw.text((x, ny + 2), num, font=load_font(True, 24), fill=(255, 210, 90))
        for j, ln in enumerate(cap.split("\n")):
            draw.text((x, ny + 27 + j * 10), ln, font=load_font(False, 9.5),
                      fill=(220, 225, 235))
        if i:
            draw.line([x - 8, ny + 7, x - 8, ny + 41], fill=(90, 105, 130), width=1)
    # pills naming each region and its story count
    counts = {}
    for story in HEROES + CARDS:
        counts[story[2]] = counts.get(story[2], 0) + 1
    for _, _, region in BRIEFS:
        counts[region] = counts.get(region, 0) + 1
    px, py = mx, 400
    for name, code in REGIONS:
        label = f"{name} {counts.get(code, 0)}"
        fnt = load_font(True, 11)
        w = draw.textlength(label, font=fnt) + 16
        draw.rounded_rectangle([px, py, px + w, py + 20], radius=10,
                               fill=(255, 255, 255), outline=C["line"], width=1)
        draw.text((px + 8, py + 4), label, font=fnt, fill=C["ink"])
        px += w + 7
    # ten mid cards in two rows of five
    gy, gh = 428, 171
    cw = (SIZE[0] - 2 * mx - 4 * 10) // 5
    cols = [C["navy"], C["teal"], C["gold"], (120, 40, 90), (40, 90, 120),
            (90, 90, 40), (150, 60, 20), (30, 90, 60), (100, 30, 60), (60, 60, 120)]
    for i, (n, place, region, badge, src, head, body, art, big) in enumerate(CARDS):
        row, col = divmod(i, 5)
        x0 = mx + col * (cw + 10)
        y0 = gy + row * (gh + 8)
        x1, y1 = x0 + cw, y0 + gh
        draw.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=C["card"],
                               outline=C["line"], width=1)
        panel(draw, (x0 + 1, y0 + 1, x1 - 1, y0 + 84), art, big, cols[i])
        marker(draw, x0 + 13, y0 + 13, n)
        for j, ln in enumerate(fit(draw, head, load_font(True, 11.5), cw - 16, 2)):
            draw.text((x0 + 8, y0 + 90 + j * 14), ln, font=load_font(True, 11.5),
                      fill=C["ink"])
        for j, ln in enumerate(fit(draw, body, load_font(False, 10), cw - 16, 2)):
            draw.text((x0 + 8, y0 + 120 + j * 12), ln, font=load_font(False, 10),
                      fill=C["body"])
        draw.text((x0 + 8, y1 - 13), src, font=load_font(False, 9), fill=C["grey"])
        tag(draw, x1 - 80, y1 - 14, badge)
    # bottom band: map and date check on the left, briefs on the right
    by = 786
    draw.text((mx, by), "WHERE IT HAPPENED", font=load_font(True, 12), fill=C["navy"])
    mapx, mapy, mapw, maph = mx, by + 20, 306, 112
    draw.rounded_rectangle([mapx, mapy, mapx + mapw, mapy + maph], radius=6,
                           fill=(205, 225, 238), outline=C["line"], width=1)
    land = (150, 175, 140)
    draw.polygon([(mapx + 16, mapy + 22), (mapx + 84, mapy + 16), (mapx + 92, mapy + 34),
                  (mapx + 66, mapy + 48), (mapx + 32, mapy + 46), (mapx + 14, mapy + 34)],
                 fill=land)
    draw.polygon([(mapx + 82, mapy + 52), (mapx + 104, mapy + 50), (mapx + 110, mapy + 68),
                  (mapx + 96, mapy + 74), (mapx + 84, mapy + 62)], fill=land)
    draw.polygon([(mapx + 146, mapy + 16), (mapx + 176, mapy + 14), (mapx + 182, mapy + 32),
                  (mapx + 164, mapy + 38), (mapx + 148, mapy + 32)], fill=land)
    draw.polygon([(mapx + 156, mapy + 40), (mapx + 184, mapy + 38), (mapx + 190, mapy + 62),
                  (mapx + 176, mapy + 72), (mapx + 160, mapy + 58)], fill=land)
    draw.polygon([(mapx + 184, mapy + 14), (mapx + 280, mapy + 12), (mapx + 292, mapy + 32),
                  (mapx + 264, mapy + 46), (mapx + 220, mapy + 44), (mapx + 190, mapy + 32)],
                 fill=land)
    draw.ellipse([mapx + 258, mapy + 50, mapx + 276, mapy + 58], fill=land)
    draw.ellipse([mapx + 278, mapy + 58, mapx + 300, mapy + 68], fill=land)
    for n, (px_, py_) in PINS.items():
        marker(draw, mapx + px_, mapy + py_, n)
    draw.text((mapx + 8, mapy + maph - 14), "Pins 1-13: heroes and mid cards",
              font=load_font(False, 9), fill=C["navy"])
    # the date-check box sits under the map
    dx, dw = mx, mapw
    ty = mapy + maph + 8
    draw.rounded_rectangle([dx, ty, dx + dw, ty + 76], radius=6,
                           fill=(255, 248, 230), outline=(220, 190, 120), width=1)
    draw.text((dx + 8, ty + 4), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
              font=load_font(True, 10), fill=C["gold"])
    for i, (item, when) in enumerate(DATECHECK):
        y = ty + 15 + i * 10
        whenw = draw.textlength(when, font=load_font(True, 8.5))
        text = item
        f9 = load_font(False, 8.5)
        while text and draw.textlength("x " + text, font=f9) > dw - 16 - whenw - 6:
            text = text.rsplit(" ", 1)[0] if " " in text else ""
        draw.text((dx + 8, y), "x " + text, font=f9, fill=(90, 80, 60))
        draw.text((dx + dw - 8 - whenw, y), when, font=load_font(True, 8.5),
                  fill=C["gold"])
    # the briefs column on the right
    bx = mapx + mapw + 12
    bw = SIZE[0] - mx - bx
    draw.text((bx, by), "THE REST OF THE DAY \u2014 23 MORE STORIES",
              font=load_font(True, 13), fill=C["red"])
    draw.line([bx, by + 18, SIZE[0] - mx, by + 18], fill=C["line"], width=1)
    bf = load_font(False, 12)
    colw = (bw - 8) // 2
    half = 12
    for i, (txt, src, _) in enumerate(BRIEFS):
        col, row = divmod(i, half)
        x = bx if col == 0 else bx + colw + 8
        y = by + 24 + row * 17
        draw.text((x, y), f"{14 + i}.", font=load_font(True, 11), fill=C["red"])
        srcw = draw.textlength(src, font=load_font(False, 8.5))
        avail = colw - 24 - srcw - 10
        t = txt
        while t and draw.textlength(t + " ...", font=bf) > avail:
            t = t.rsplit(" ", 1)[0] if " " in t else ""
        if t != txt:
            t = t + " ..."
        draw.text((x + 24, y), t, font=bf, fill=C["ink"])
        draw.text((x + colw - 8 - srcw, y + 1), src, font=load_font(False, 8.5),
                  fill=C["grey"])
    # footer: the confidence legend and the outlets cited
    draw.text((mx, SIZE[1] - 16),
              "HOW SURE: CONFIRMED verified \u00b7 OFFICIAL announced \u00b7 "
              "REPORTED sourced \u00b7 CLAIM alleged  |  Reuters \u00b7 AP \u00b7 AFP \u00b7 "
              "USGS \u00b7 Fox Weather \u00b7 Times Now \u00b7 Daily Jagran \u00b7 Manila Times \u00b7 "
              "NDTV \u00b7 ET \u00b7 Qatar Tribune",
              font=load_font(False, 9), fill=C["grey"])
    return im


if __name__ == "__main__":
    out = os.environ.get("OUT", "entry.png")
    validate()
    img = build()
    img.save(out, optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")
