#!/usr/bin/env python3
"""Render the 26 November 2026 world-news front page, 1024x1024.

Everything on the page is drawn with Pillow in flat editorial art: one
palette, no photographs, no network access. The script is deterministic,
so two runs in a row write the same entry.png byte for byte.

Layout, top to bottom: masthead, a ten-item numbers strip, three lead
stories with pictures, ten pictured cards in two rows, a nine-entry UTC
timeline, a dotted world map beside the ALSO ON briefs, a DATE CHECK
box, and a sources footer.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
ENTRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAL = {
    "paper": (253, 251, 245),
    "ink": (18, 18, 18),
    "grey": (90, 88, 80),
    "red": (176, 30, 36),
    "green": (29, 107, 52),
    "gold": (184, 134, 11),
    "navy": (18, 32, 64),
    "midnavy": (24, 42, 78),
    "sky": (168, 196, 224),
    "orange": (232, 122, 44),
    "flame": (244, 178, 44),
}

FONT_FILES = {
    "serif_b": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "sans": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "sans_b": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
}

# Ten-pointed star outline, as offsets from the star's top-left corner.
STAR_POINTS = (
    (0, 0), (2, 6), (8, 6), (3, 10), (5, 16),
    (0, 12), (-5, 16), (-3, 10), (-8, 6), (-2, 6),
)


# ---- page data ------------------------------------------------------------
# Small tables are stored as "field|field" strings and split at build
# time, which keeps the page content readable in one place.

NUMBERS = [
    "CAIRO DEAD|31", "KYIV HURT|7", "DRONES|113", "BANGKOK HURT|7",
    "EBOLA|12,000", "UK MIGRATION|77,000", "BOGOR DEAD|13",
    "MACY'S|100 YRS", "EU LOAN|EUR 45BN", "KARACHI MISSING|17",
]

LEADS = [
    {
        "kick": "CAIRO \u2022 EGYPT",
        "head": "Fuel tanker fire kills 31 on Cairo ring road",
        "body": "A fuel tanker overturned and burst into flames on Cairo's ring road, killing 31 people and injuring 21. Egypt mourned on Thursday as prosecutors detained the driver accused of causing the crash.",
        "tag": "CONFIRMED", "src": "Egypt health ministry / Reuters",
        "art": "cairo",
    },
    {
        "kick": "KYIV \u2022 UKRAINE",
        "head": "Russian missiles hit Kyiv shopping centre; 7 hurt",
        "body": "Ballistic missiles struck a shopping centre and two other buildings in Kyiv's Desnianskyi district overnight, wounding seven. Russia also launched 113 drones; air defences downed 87.",
        "tag": "CONFIRMED", "src": "Reuters / Kyiv mayor",
        "art": "kyiv",
    },
    {
        "kick": "NEW YORK \u2022 USA",
        "head": "Macy's parade postponed in its 100th year",
        "body": "A coastal storm forced the first postponement of the Macy's Thanksgiving Day Parade in its 100-year history. The parade moves to Saturday as a nor'easter batters the East Coast.",
        "tag": "CONFIRMED", "src": "AP / Macy's",
        "art": "macys",
    },
]

CARDS = [
    {"kick": "BANGKOK \u2022 THAILAND",
     "head": "Blast at oil depot injures 7; residents evacuated",
     "tag": "CONFIRMED", "src": "CNA / AFP", "art": "bangkok"},
    {"kick": "BOGOR \u2022 INDONESIA",
     "head": "Flooded gold mine kills 13; 13 still trapped",
     "tag": "CONFIRMED", "src": "Reuters", "art": "bogor"},
    {"kick": "N. KOREA",
     "head": "Kim vows wider tactical nuclear deployment",
     "tag": "CONFIRMED", "src": "KCNA / Reuters", "art": "kim"},
    {"kick": "BRUSSELS \u2022 EU",
     "head": "EU leaders split over EUR 45bn Ukraine loan",
     "tag": "REPORTED", "src": "Reuters", "art": "eu"},
    {"kick": "LONDON \u2022 UK",
     "head": "Net migration falls to 77,000, lowest since 1997",
     "tag": "CONFIRMED", "src": "ONS / Reuters", "art": "uk"},
    {"kick": "DR CONGO",
     "head": "Ebola cases pass 12,000 as outbreak spreads",
     "tag": "CONFIRMED", "src": "Reuters", "art": "ebola"},
    {"kick": "GERMANY",
     "head": "Two held over plot to attack synagogues",
     "tag": "CONFIRMED", "src": "Reuters", "art": "germany"},
    {"kick": "DHAKA \u2022 BANGLADESH",
     "head": "Hasina's ex-aide arrested before her return",
     "tag": "CONFIRMED", "src": "Reuters", "art": "dhaka"},
    {"kick": "TECH \u2022 NVIDIA",
     "head": "Nvidia halts server shipments to 4 countries",
     "tag": "REPORTED", "src": "Reuters", "art": "nvidia"},
    {"kick": "KARACHI \u2022 PAKISTAN",
     "head": "Building collapse kills 4; 17 still missing",
     "tag": "CONFIRMED", "src": "Reuters", "art": "karachi"},
]

TIMELINE = [
    "00:10|Russian missiles hit Kyiv shopping centre",
    "02:30|Cairo toll confirmed at 31; driver held",
    "05:00|Ebola cases pass 12,000 in DR Congo",
    "07:45|Bangkok oil depot blast injures 7",
    "09:00|EU leaders open budget talks in Brussels",
    "09:30|UK net migration falls to 77,000",
    "11:00|Bogor mine toll rises to 13 dead",
    "14:00|Kim vows wider nuclear deployment",
    "16:30|Macy's parade moved to Saturday",
]

ALSO_LEFT = [
    "M. EAST|Cairo driver detained over tanker crash",
    "M. EAST|Hormuz: IRGC says supertanker hit by mine",
    "M. EAST|Gaza strikes kill 9 in Deir al-Balah",
    "US|Trump demands probe of GDP data",
    "US|Trump, NATO chief urge Russia not to widen war",
    "US|Musk: every US child gets two SpaceX shares",
    "US|FedEx jet overruns Miami runway",
    "UKRAINE|Biggest Russia\u2013Ukraine swap expected soon",
    "MARKETS|Asia shares bounce back after tech recovery",
    "INDIA|Ministry warns Netflix over Pakistani content",
    "INDIA|Top court restores Anand Mohan conviction",
]

ALSO_RIGHT = [
    "US|Judge blocks FCC review of ABC licences",
    "US|Judge blocks birthright citizenship curbs",
    "US|Sellers seek buyers for Nvidia AI chips",
    "PUERTO RICO|Top court cancels Luma grid contract",
    "US|Nor'easter batters East Coast with floods",
    "CHINA|Shanghai party chief Chen Jining probed",
    "AFGHANISTAN|Taliban replace women's names in Balkh",
    "PAKISTAN|Chinese 'trackless tram' unveiled in Lahore",
    "MARKETS|Chips, rare earths keep US\u2013China truce fragile",
]

DATE_CHECK = [
    "Houthis claim Ras Tanura strike (Wed 25 Nov) \u2022 Abuelouf killed in Gaza (Wed 25 Nov) \u2022 Rosneft refineries ablaze (Wed 25 Nov)",
    "Asia tumbles; Dow 50,000 (Wed 25 Nov) \u2022 Huawei guilty 10/12 (Wed 25 Nov) \u2022 Dell $54.9bn record (Wed 25 Nov) \u2022 COP31: no deal (Wed 25 Nov)",
]

# World map: one string per row of the 64x26 land grid. Each string
# lists the land spans of that row as "first-last" column ranges.
LAND = [
    "2-15 17-21 30-36 44-50",
    "2-16 17-20 29-37 42-52",
    "3-15 28-30 30-38 40-54",
    "4-16 29-38 39-56",
    "5-16 29-37 38-57 59-60",
    "5-16 30-37 38-58 59-60",
    "6-15 30-37 38-58",
    "7-14 30-37 39-57",
    "7-14 30-37 40-56",
    "8-13 30-37 41-55",
    "8-13 29-37 42-54",
    "9-12 29-37 43-53",
    "9-12 11-14 30-36 44-53",
    "10-12 11-15 30-36 46-54",
    "11-14 31-36 48-56",
    "11-15 31-35 49-55",
    "11-15 31-35",
    "12-15 31-34 52-59",
    "12-14 31-34 52-59",
    "12-14 53-58",
    "12-14 53-58",
    "12-13",
    "12-13",
    "12-13",
    "12-13",
    "12-12",
]

# Map pins as "x,y,number" triples, in the order they are drawn.
PINS = (
    "205,876,1;193,859,2;70,866,3;272,888,4;282,898,5;290,866,6;"
    "172,864,7;163,854,8;190,896,9;180,852,10;260,881,11;45,861,12;240,876,13"
)


class Sheet:
    """One newspaper page: the image, its draw handle, and the helpers
    that put text, rules, tags and pictures onto it."""

    def __init__(self):
        self.img = Image.new("RGB", (PAGE_W, PAGE_H), PAL["paper"])
        self.pen = ImageDraw.Draw(self.img)
        self._faces = {}

    # -- text ---------------------------------------------------------------

    def face(self, name, pts):
        key = (name, pts)
        got = self._faces.get(key)
        if got is None:
            try:
                got = ImageFont.truetype(FONT_FILES[name], pts)
            except OSError:
                got = ImageFont.load_default()
            self._faces[key] = got
        return got

    def fit(self, s, name, pts, max_w):
        """Break a string into lines that fit max_w, keeping words whole."""
        f = self.face(name, pts)
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.pen.textlength(trial, font=f) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def put(self, x, y, s, name, pts, color=PAL["ink"]):
        self.pen.text((x, y), s, font=self.face(name, pts), fill=color)

    def center(self, cx, y, s, name, pts, color=PAL["ink"]):
        f = self.face(name, pts)
        w = self.pen.textlength(s, font=f)
        self.pen.text((cx - w / 2, y), s, font=f, fill=color)

    def hline(self, y, x0=16, x1=1008, color=PAL["ink"], w=2):
        self.pen.line([(x0, y), (x1, y)], fill=color, width=w)

    def kicker(self, x, y, s):
        self.put(x, y, s, "sans_b", 11, PAL["red"])

    def headline(self, x, y, s, size=22, width=318, leading=26):
        f = self.face("serif_b", size)
        lines = self.fit(s, "serif_b", size, width)
        for i, ln in enumerate(lines):
            self.pen.text((x, y + i * leading), ln, font=f, fill=PAL["ink"])
        return y + len(lines) * leading

    def para(self, x, y, s, width=318, size=11, leading=14):
        f = self.face("sans", size)
        lines = self.fit(s, "sans", size, width)
        for i, ln in enumerate(lines):
            self.pen.text((x, y + i * leading), ln, font=f, fill=PAL["ink"])
        return y + len(lines) * leading

    # -- tags -----------------------------------------------------------------

    def badge(self, x, y, label, color):
        """Small coloured tag with white bold text; returns its right edge."""
        f = self.face("sans_b", 10)
        w = self.pen.textlength(label, font=f) + 14
        self.pen.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=color)
        self.pen.text((x + 7, y + 2), label, font=f, fill=(255, 255, 255))
        return x + w

    def _tag(self, x, y, tag, src, prefix):
        """Shared tag line: coloured pill, then an optional prefix + source."""
        end = self.badge(x, y, tag,
                         PAL["green"] if tag == "CONFIRMED" else PAL["gold"])
        self.put(end + 6, y + 1, prefix + src, "sans", 11, PAL["grey"])

    def tagline(self, x, y, tag, src):
        """Lead tag line: coloured pill plus 'Source: <name>'."""
        self._tag(x, y, tag, src, "Source: ")

    def card_tag(self, x, y, tag, src):
        """Pictured-card tag line: pill plus the source name on its own."""
        self._tag(x, y, tag, src, "")

    # -- small picture pieces ---------------------------------------------------

    def flame(self, x, y, w, h):
        """Flat orange triangle with a smaller yellow flame inside it."""
        pen = self.pen
        pen.polygon([(x, y + h), (x + w / 2, y), (x + w, y + h)],
                    fill=PAL["orange"])
        pen.polygon([(x + w * 0.25, y + h), (x + w / 2, y + h * 0.35),
                     (x + w * 0.75, y + h)], fill=PAL["flame"])

    def puff(self, x, y, r=9):
        pen = self.pen
        pen.ellipse([x - r, y - r, x + r, y + r], fill=(45, 42, 44))
        pen.ellipse([x + r * 0.7, y - r * 0.5, x + r * 2.1, y + r * 0.9],
                    fill=(45, 42, 44))

    def tower(self, x, y, w, h):
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(110, 108, 104))
        for i in range(3):
            yy = y + 6 + i * (h - 8) // 3
            pen.line([(x + 2, yy), (x + w - 2, yy)], fill=(80, 78, 74),
                     width=2)

    def drone(self, x, y, s=7):
        pen = self.pen
        pen.line([(x - s, y), (x + s, y)], fill=(220, 220, 220), width=2)
        pen.line([(x, y - s), (x, y + s)], fill=(220, 220, 220), width=2)
        pen.ellipse([x - 3, y - 3, x + 3, y + 3], fill=PAL["red"])

    def star(self, x, y, color):
        self.pen.polygon([(x + dx, y + dy) for dx, dy in STAR_POINTS],
                         fill=color)

    def stamp(self, x, y, w, h, s, angle=-14, size=12):
        """Red diagonal rubber stamp, drawn on its own layer and rotated."""
        layer = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rectangle([8, 8, w + 8, h + 8], outline=PAL["red"], width=3)
        ld.text((12, 10), s, font=self.face("sans_b", size), fill=PAL["red"])
        rot = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.paste(rot, (int(x + w / 2 - rot.width / 2),
                             int(y + h / 2 - rot.height / 2)), rot)

    # -- lead pictures ----------------------------------------------------------

    def paint_cairo(self, x, y, w, h):
        """Cairo ring road at night: overturned tanker, tall flames, cars."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(64, 32, 22))
        pen.rectangle([x, y + h * 0.55, x + w, y + h], fill=(120, 52, 28))
        pen.rectangle([x, y + h * 0.68, x + w, y + h], fill=(30, 28, 28))
        for dx in range(0, w, 34):
            pen.rectangle([x + dx, y + h * 0.83, x + dx + 16, y + h * 0.86],
                          fill=(200, 198, 190))
        pen.rectangle([x + 20, y + 34, x + 170, y + 52], fill=(170, 168, 164))
        pen.ellipse([x + 16, y + 34, x + 30, y + 52], fill=(140, 138, 134))
        pen.rectangle([x + 60, y + 38, x + 130, y + 44], fill=(200, 40, 40))
        for fx, fy, fw, fh in ((28, 4, 34, 30), (66, 10, 28, 24),
                               (104, 6, 30, 28), (180, 16, 24, 20),
                               (216, 20, 20, 16)):
            self.flame(x + fx, y + fy, fw, fh)
        for sx, sy in ((46, 2), (120, 0), (196, 6)):
            self.puff(x + sx, y + sy)
        for cx in (x + 196, x + 246, x + 286):
            pen.rectangle([cx, y + 56, cx + 26, y + 66], fill=(20, 18, 18))
            pen.rectangle([cx + 4, y + 50, cx + 20, y + 56],
                          fill=(20, 18, 18))

    def paint_kyiv(self, x, y, w, h):
        """Kyiv at night: shopping centre and tower blocks hit, streaks."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(14, 16, 44))
        for sx, sy in ((16, 8), (70, 6), (150, 10), (250, 6), (296, 14)):
            pen.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                        fill=(240, 240, 200))
        pen.ellipse([x + 282, y + 6, x + 304, y + 28], fill=(226, 226, 210))
        for mx, my, ml in ((30, 4, 34), (120, 2, 40), (210, 6, 30)):
            pen.line([(x + mx, y + my), (x + mx + ml, y + my + ml // 3)],
                     fill=(255, 240, 180), width=2)
            pen.ellipse([x + mx + ml - 2, y + my + ml // 3 - 2,
                         x + mx + ml + 2, y + my + ml // 3 + 2],
                        fill=(255, 240, 180))
        pen.rectangle([x + 16, y + 22, x + 106, y + h], fill=(96, 94, 90))
        for r in range(3):
            for c in range(4):
                wx, wy = x + 26 + c * 22, y + 30 + r * 14
                pen.rectangle([wx, wy, wx + 12, wy + 8],
                              fill=PAL["flame"] if (r + c) % 3 == 0
                              else (40, 38, 40))
        pen.rectangle([x + 120, y + 30, x + 200, y + h], fill=(80, 78, 76))
        pen.rectangle([x + 120, y + 30, x + 200, y + 42], fill=PAL["red"])
        self.put(x + 138, y + 33, "MALL", "sans_b", 9, (255, 255, 255))
        for c in range(4):
            wx = x + 128 + c * 18
            pen.rectangle([wx, y + 48, wx + 12, y + 56], fill=(40, 38, 40))
        self.flame(x + 132, y + 50, 26, 22)
        self.flame(x + 168, y + 54, 18, 18)
        self.puff(x + 146, y + 46)
        pen.rectangle([x + 216, y + 18, x + 302, y + h], fill=(88, 86, 84))
        for r in range(3):
            for c in range(4):
                wx, wy = x + 226 + c * 20, y + 26 + r * 14
                pen.rectangle([wx, wy, wx + 11, wy + 8],
                              fill=PAL["flame"] if (r + c) % 4 == 0
                              else (40, 38, 40))
        self.puff(x + 260, y + 12)
        self.drone(x + 250, y + 44)

    def paint_macys(self, x, y, w, h):
        """Storm over the parade route: giant balloon low over the avenue."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(110, 124, 142))
        for rx in range(0, w, 22):
            pen.line([(x + rx, y + 2), (x + rx - 6, y + 26)],
                     fill=(190, 200, 215), width=1)
            pen.line([(x + rx + 10, y + 30), (x + rx + 4, y + 52)],
                     fill=(190, 200, 215), width=1)
        pen.rectangle([x, y + 10, x + 34, y + h], fill=(70, 72, 80))
        pen.rectangle([x + w - 34, y + 6, x + w, y + h], fill=(70, 72, 80))
        for wy in range(6):
            pen.rectangle([x + 6, y + 16 + wy * 10, x + 14, y + 22 + wy * 10],
                          fill=(150, 150, 140))
            pen.rectangle([x + w - 14, y + 12 + wy * 10, x + w - 6,
                           y + 18 + wy * 10], fill=(150, 150, 140))
        pen.rectangle([x, y + 58, x + w, y + h], fill=(40, 42, 48))
        for dx in range(40, w - 40, 30):
            pen.line([(x + dx, y + 64), (x + dx + 18, y + 64)],
                     fill=(120, 130, 150), width=2)
        pen.ellipse([x + 120, y + 6, x + 216, y + 50], fill=(38, 90, 180))
        pen.ellipse([x + 148, y + 18, x + 158, y + 28], fill=(255, 255, 255))
        pen.ellipse([x + 178, y + 18, x + 188, y + 28], fill=(255, 255, 255))
        pen.ellipse([x + 151, y + 21, x + 155, y + 25], fill=(18, 18, 18))
        pen.ellipse([x + 181, y + 21, x + 185, y + 25], fill=(18, 18, 18))
        pen.arc([x + 156, y + 28, x + 180, y + 44], 20, 160,
                fill=(18, 18, 18), width=2)
        pen.line([(x + 140, y + 50), (x + 132, y + 58)],
                 fill=(220, 220, 216), width=2)
        pen.line([(x + 196, y + 50), (x + 204, y + 58)],
                 fill=(220, 220, 216), width=2)
        pen.ellipse([x + 228, y + 20, x + 258, y + 42], fill=(200, 40, 40))
        pen.line([(x + 243, y + 42), (x + 240, y + 58)],
                 fill=(220, 220, 216), width=2)

    # -- pictured cards ----------------------------------------------------------

    def paint_bangkok(self, x, y, w, h):
        """Bangchak depot: grey towers, one tall flame column, black smoke."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(226, 200, 170))
        pen.rectangle([x, y + h * 0.82, x + w, y + h], fill=(40, 38, 36))
        self.tower(x + 10, y + 22, 20, h - 22)
        self.tower(x + 40, y + 16, 24, h - 16)
        self.tower(x + 140, y + 24, 20, h - 24)
        self.flame(x + 78, y + 2, 30, h * 0.68)
        self.flame(x + 104, y + 12, 20, h * 0.5)
        self.puff(x + 92, y + 0)
        self.puff(x + 120, y + 4)
        pen.rectangle([x + 164, y + 40, x + 184, y + h - 8],
                      fill=(150, 148, 144))

    def paint_bogor(self, x, y, w, h):
        """Green hills, a flooded mine shaft, a rescue rope and lamp."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=PAL["sky"])
        pen.polygon([(x, y + h), (x + 70, y + 6), (x + 150, y + h)],
                    fill=(34, 90, 52))
        pen.polygon([(x + 90, y + h), (x + 150, y + 14), (x + w, y + h)],
                    fill=(24, 70, 44))
        pen.rectangle([x + 66, y + 34, x + 106, y + 56], fill=(12, 10, 10))
        pen.ellipse([x + 66, y + 26, x + 106, y + 40], fill=(12, 10, 10))
        pen.rectangle([x + 66, y + 48, x + 106, y + 56], fill=(60, 120, 180))
        pen.line([(x + 86, y + 6), (x + 86, y + 34)], fill=(240, 200, 40),
                 width=2)
        pen.ellipse([x + 82, y + 24, x + 90, y + 32], fill=PAL["flame"])
        pen.ellipse([x + 84, y + 26, x + 88, y + 30], fill=(255, 255, 255))
        for rx, ry in ((20, 8), (140, 10), (170, 6)):
            pen.line([(x + rx, y + ry), (x + rx - 3, y + ry + 8)],
                     fill=(90, 120, 160), width=1)

    def paint_kim(self, x, y, w, h):
        """Missile on its launcher at night, red star above the mountains."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(16, 18, 30))
        for sx, sy in ((12, 8), (50, 6), (160, 10), (178, 20)):
            pen.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                        fill=(255, 255, 255))
        pen.polygon([(x, y + h), (x + 40, y + 44), (x + 90, y + h)],
                    fill=(40, 42, 52))
        pen.polygon([(x + 110, y + h), (x + 150, y + 50), (x + w, y + h)],
                    fill=(40, 42, 52))
        pen.rectangle([x + 76, y + 48, x + 112, y + 58], fill=(30, 30, 34))
        pen.polygon([(x + 88, y + 10), (x + 94, y + 2), (x + 100, y + 10)],
                    fill=(200, 30, 40))
        pen.rectangle([x + 88, y + 10, x + 100, y + 48],
                      fill=(240, 240, 236))
        pen.rectangle([x + 88, y + 22, x + 100, y + 28], fill=(200, 30, 40))
        pen.ellipse([x + 91, y + 32, x + 97, y + 38], fill=(90, 140, 210))
        self.star(x + 152, y + 4, PAL["red"])

    def paint_eu(self, x, y, w, h):
        """EU blue, a ring of gold stars around a EUR 45bn label."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=PAL["navy"])
        cx, cy, r = x + w // 2, y + h // 2 + 2, 24
        for i in range(12):
            ang = math.pi * 2 * i / 12 - math.pi / 2
            sx = cx + r * math.cos(ang)
            sy = cy + r * math.sin(ang)
            pen.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=PAL["flame"])
        self.put(x + w // 2 - 26, y + h // 2 - 7, "EUR 45bn", "sans_b", 13,
                 PAL["flame"])

    def paint_uk(self, x, y, w, h):
        """Plane over an arrivals board reading 77,000."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=PAL["sky"])
        pen.rectangle([x, y + h * 0.78, x + w, y + h], fill=(34, 90, 52))
        pen.ellipse([x + 12, y + 14, x + 62, y + 26], fill=(255, 255, 255))
        pen.polygon([(x + 30, y + 14), (x + 44, y + 4), (x + 50, y + 14)],
                    fill=(255, 255, 255))
        pen.polygon([(x + 52, y + 20), (x + 70, y + 12), (x + 70, y + 22)],
                    fill=(255, 255, 255))
        pen.rectangle([x + 84, y + 10, x + 180, y + 46], fill=(16, 16, 20))
        self.put(x + 92, y + 14, "ARRIVALS", "sans_b", 8, (200, 200, 195))
        self.put(x + 92, y + 26, "77,000", "sans_b", 14, (255, 255, 255))
        pen.rectangle([x + 14, y + 48, x + 30, y + 58], fill=PAL["red"])
        pen.rectangle([x + 34, y + 50, x + 46, y + 58], fill=(24, 42, 78))

    def paint_ebola(self, x, y, w, h):
        """Clinic tent with a red cross and a health worker in white PPE."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(238, 226, 196))
        pen.polygon([(x + 14, y + h - 6), (x + 62, y + 12),
                     (x + 110, y + h - 6)], fill=(250, 248, 240))
        pen.line([(x + 62, y + 12), (x + 62, y + h - 6)],
                 fill=(120, 118, 112), width=2)
        pen.rectangle([x + 56, y + 30, x + 68, y + 44], fill=PAL["red"])
        pen.rectangle([x + 50, y + 35, x + 74, y + 39], fill=PAL["red"])
        pen.ellipse([x + 138, y + 14, x + 156, y + 32], fill=(255, 255, 255))
        pen.rectangle([x + 136, y + 32, x + 158, y + 58],
                      fill=(255, 255, 255))
        pen.rectangle([x + 136, y + 40, x + 142, y + 52],
                      fill=(70, 140, 210))
        pen.rectangle([x + 152, y + 40, x + 158, y + 52],
                      fill=(70, 140, 210))
        pen.rectangle([x + 120, y + 56, x + 172, y + 62],
                      fill=(120, 118, 112))

    def paint_germany(self, x, y, w, h):
        """Synagogue with dome and Star of David, police tape in front."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(200, 204, 212))
        pen.ellipse([x + 66, y + 4, x + 106, y + 26], fill=(90, 110, 150))
        pen.rectangle([x + 40, y + 22, x + 132, y + 52],
                      fill=(226, 220, 204))
        for i in range(4):
            wx = x + 50 + i * 20
            pen.rectangle([wx, y + 28, wx + 10, y + 44], fill=(90, 110, 150))
        self.star(x + 152, y + 6, PAL["gold"])
        pen.rectangle([x, y + 52, x + w, y + 62], fill=(240, 200, 40))
        for tx in range(0, w, 16):
            pen.polygon([(x + tx, y + 62), (x + tx + 8, y + 52),
                         (x + tx + 12, y + 52), (x + tx + 4, y + 62)],
                        fill=(18, 18, 18))
        pen.ellipse([x + 6, y + 4, x + 16, y + 14], fill=(40, 90, 200))

    def paint_dhaka(self, x, y, w, h):
        """Dhaka street: police van with POLICE marking, buildings behind."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
        pen.rectangle([x + 8, y + 8, x + 52, y + 40], fill=(150, 148, 144))
        pen.rectangle([x + 140, y + 6, x + 180, y + 40],
                      fill=(168, 164, 158))
        for wy in range(3):
            pen.rectangle([x + 14, y + 14 + wy * 10, x + 24,
                           y + 20 + wy * 10], fill=(90, 110, 150))
            pen.rectangle([x + 148, y + 12 + wy * 10, x + 158,
                           y + 18 + wy * 10], fill=(90, 110, 150))
        pen.rectangle([x, y + 44, x + w, y + h], fill=(120, 118, 112))
        pen.rectangle([x + 30, y + 26, x + 158, y + 50],
                      fill=(255, 255, 255))
        pen.rectangle([x + 30, y + 34, x + 158, y + 40], fill=(24, 42, 120))
        self.put(x + 66, y + 27, "POLICE", "sans_b", 9, (24, 42, 120))
        pen.ellipse([x + 44, y + 48, x + 56, y + 58], fill=(18, 18, 18))
        pen.ellipse([x + 132, y + 48, x + 144, y + 58], fill=(18, 18, 18))
        for ox in (x + 164, x + 174):
            pen.ellipse([ox, y + 30, ox + 8, y + 38], fill=(30, 40, 70))
            pen.rectangle([ox - 2, y + 38, ox + 10, y + 58],
                          fill=(24, 34, 66))

    def paint_nvidia(self, x, y, w, h):
        """Green NVDA chip beside a server rack, red HALT stamp across it."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(10, 22, 52))
        pen.rectangle([x + 14, y + 10, x + 58, y + 54], fill=(0, 130, 60))
        pen.rectangle([x + 24, y + 20, x + 48, y + 44], fill=(0, 100, 46))
        self.put(x + 26, y + 28, "NVDA", "sans_b", 9, (255, 255, 255))
        for i in range(4):
            py = y + 16 + i * 10
            pen.line([(x + 8, py), (x + 14, py)], fill=(200, 200, 195),
                     width=2)
            pen.line([(x + 58, py), (x + 64, py)], fill=(200, 200, 195),
                     width=2)
        pen.rectangle([x + 78, y + 8, x + 118, y + 56], fill=(16, 16, 20))
        for r in range(5):
            ry = y + 13 + r * 9
            pen.rectangle([x + 83, ry, x + 100, ry + 4], fill=(40, 40, 46))
            dot = (60, 200, 90) if r % 2 else (220, 60, 50)
            pen.ellipse([x + 106, ry, x + 111, ry + 5], fill=dot)
        self.stamp(x + 108, y + 30, 66, 18, "HALT", -16, size=13)

    def paint_karachi(self, x, y, w, h):
        """Collapsed building: tilted slabs, rubble, dust, rescue ladder."""
        pen = self.pen
        pen.rectangle([x, y, x + w, y + h], fill=(210, 200, 180))
        pen.ellipse([x + 130, y + 2, x + 172, y + 22], fill=(240, 236, 224))
        pen.polygon([(x + 10, y + 52), (x + 70, y + 20), (x + 92, y + 28),
                     (x + 32, y + 60)], fill=(150, 148, 144))
        pen.polygon([(x + 84, y + 58), (x + 142, y + 30), (x + 162, y + 38),
                     (x + 104, y + 64)], fill=(130, 128, 124))
        for wx, wy in ((44, 34), (60, 28), (116, 44), (132, 38)):
            pen.rectangle([x + wx, y + wy, x + wx + 8, y + wy + 6],
                          fill=(50, 48, 46))
        pen.rectangle([x, y + 56, x + w, y + h], fill=(120, 116, 108))
        for rx, ry, rw in ((12, 58, 14), (40, 60, 10), (96, 58, 16),
                           (150, 60, 12)):
            pen.rectangle([x + rx, y + ry, x + rx + rw, y + ry + 5],
                          fill=(90, 86, 80))
        pen.ellipse([x + 60, y + 50, x + 96, y + 60], fill=(200, 192, 178))
        pen.line([(x + 168, y + 22), (x + 156, y + 58)], fill=PAL["red"],
                 width=2)
        pen.line([(x + 176, y + 22), (x + 164, y + 58)], fill=PAL["red"],
                 width=2)
        for i in range(4):
            yy = y + 28 + i * 8
            pen.line([(x + 166, yy), (x + 173, yy)], fill=PAL["red"],
                     width=2)

    # -- dotted world map -------------------------------------------------------

    def world_map(self, x0, y0, step=5.0):
        pen = self.pen
        for row, spec in enumerate(LAND):
            for span in spec.split():
                lo, hi = span.split("-")
                for c in range(int(lo), int(hi) + 1):
                    cx = x0 + c * step + step / 2
                    cy = y0 + row * step + step / 2
                    pen.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6],
                                fill=PAL["midnavy"])
        f = self.face("sans_b", 11)
        for chunk in PINS.split(";"):
            px, py, num = chunk.split(",")
            px, py = int(px), int(py)
            pen.ellipse([px - 9, py - 9, px + 9, py + 9], fill=PAL["red"],
                        outline=(255, 255, 255), width=1)
            w = pen.textlength(num, font=f)
            pen.text((px - w / 2, py - 7), num, font=f, fill=(255, 255, 255))

    # -- brief columns -----------------------------------------------------------

    def briefs(self, x, y, width, items, size=10):
        """Region-labelled short briefs; items are 'REGION|text' strings."""
        f = self.face("sans", size)
        bold = self.face("sans_b", size)
        lh = 11 if size <= 10 else 13
        yy = y
        for raw in items:
            region, s = raw.split("|", 1)
            label = region + "  "
            lw = self.pen.textlength(label, font=bold)
            lines = self.fit(s, "sans", size, width - lw)
            self.pen.text((x, yy), label, font=bold, fill=PAL["red"])
            for i, line in enumerate(lines):
                self.pen.text((x + lw, yy + i * lh), line, font=f,
                              fill=PAL["ink"])
            yy += max(1, len(lines)) * lh + 1
        return yy


def build():
    sheet = Sheet()

    # Masthead.
    sheet.hline(10, w=2)
    sheet.put(16, 16, "EST. 2026 \u2022 ONE DAY, ONE PAGE", "sans_b", 11,
              PAL["grey"])
    right = "PRICE: FREE \u2022 1024 x 1024"
    sheet.put(1008 - sheet.pen.textlength(right, font=sheet.face("sans_b", 11)),
              16, right, "sans_b", 11, PAL["grey"])
    sheet.center(512, 28, "THE WORLD IN ONE DAY", "serif_b", 66)
    sheet.center(512, 96, "THURSDAY 26 NOVEMBER 2026", "sans_b", 25,
                 PAL["red"])
    sheet.hline(126, w=3)
    sheet.hline(130, w=1)

    # Numbers strip.
    sheet.pen.rectangle([16, 136, 1008, 168], fill=(14, 14, 14))
    col_w = 992 / len(NUMBERS)
    for i, raw in enumerate(NUMBERS):
        label, value = raw.split("|")
        cx = 16 + col_w * (i + 0.5)
        sheet.center(cx, 139, label, "sans_b", 9, (170, 170, 165))
        sheet.center(cx, 151, value, "sans_b", 15, (255, 255, 255))

    # Three leads.
    lead_w, gap = 318, 19
    for i, lead in enumerate(LEADS):
        x = 16 + i * (lead_w + gap)
        sheet.kicker(x, 176, lead["kick"])
        sheet.headline(x, 192, lead["head"], size=22, width=lead_w)
        getattr(sheet, "paint_" + lead["art"])(x, 246, lead_w, 74)
        sheet.para(x, 326, lead["body"], width=lead_w)
        sheet.tagline(x, 386, lead["tag"], lead["src"])
    sheet.hline(408, w=2)

    # The day in pictures: two rows of five cards.
    sheet.put(16, 410, "THE DAY IN PICTURES", "serif_b", 20)
    note = "Every picture shows its own story"
    sheet.put(1008 - sheet.pen.textlength(note, font=sheet.face("sans", 11)),
              415, note, "sans", 11, PAL["grey"])
    card_w, card_gap = 188, 13
    for row in range(2):
        for col in range(5):
            card = CARDS[row * 5 + col]
            x = 16 + col * (card_w + card_gap)
            img_y = 434 + row * 134
            getattr(sheet, "paint_" + card["art"])(x, img_y, card_w, 64)
            sheet.kicker(x, img_y + 68, card["kick"])
            f = sheet.face("sans_b", 11)
            for j, line in enumerate(sheet.fit(card["head"], "sans_b", 11,
                                               card_w)):
                sheet.pen.text((x, img_y + 82 + j * 14), line, font=f,
                               fill=PAL["ink"])
            sheet.card_tag(x, img_y + 114, card["tag"], card["src"])
    sheet.hline(700, w=2)

    # The day in UTC: nine entries in three columns.
    sheet.put(16, 708, "THE DAY IN UTC", "serif_b", 20)
    for i, raw in enumerate(TIMELINE):
        t, s = raw.split("|", 1)
        col, r = i % 3, i // 3
        x = 16 + col * 330
        y = 730 + r * 17
        sheet.put(x, y, t, "sans_b", 11, PAL["red"])
        sheet.put(x + 44, y, s, "sans", 11)
    sheet.hline(782, w=2)

    # Map and ALSO ON briefs.
    sheet.put(16, 790, "WHERE THE NEWS HAPPENED", "serif_b", 18)
    sheet.put(352, 790, "ALSO ON", "serif_b", 18)
    sheet.put(16, 810, "Pins mark the pictured stories", "sans", 11,
              PAL["grey"])
    sheet.world_map(18, 824, step=5.0)
    sheet.briefs(352, 824, 320, ALSO_LEFT)
    sheet.briefs(688, 824, 320, ALSO_RIGHT)

    # Date check box and sources footer.
    sheet.pen.rectangle([16, 970, 1008, 1006], outline=PAL["red"], width=2)
    f = sheet.face("sans", 12)
    bold = sheet.face("sans_b", 12)
    head_txt = "DATE CHECK \u2014 NOT TODAY'S NEWS:  "
    sheet.pen.text((24, 974), head_txt, font=bold, fill=PAL["red"])
    sheet.pen.text((24 + sheet.pen.textlength(head_txt, font=bold), 974),
                   DATE_CHECK[0], font=f, fill=PAL["ink"])
    sheet.pen.text((24, 988), DATE_CHECK[1], font=f, fill=PAL["ink"])
    sheet.put(16, 1009,
              "SOURCES: Reuters, AP, AFP, CNN, Al Jazeera, Straits Times, "
              "CNA, NDTV, Economic Times, The Statesman",
              "sans", 10, PAL["grey"])

    sheet.img.save(ENTRY, "PNG")
    print("wrote", ENTRY, sheet.img.size)


if __name__ == "__main__":
    build()
