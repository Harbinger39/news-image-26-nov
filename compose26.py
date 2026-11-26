#!/usr/bin/env python3
"""Draw the 26 November 2026 world-news front page (1024x1024).

Flat editorial art, one palette, no photos, no network. Deterministic:
running this script twice writes a byte-identical entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (253, 251, 245)
INK = (18, 18, 18)
GREY = (90, 88, 80)
RED = (176, 30, 36)
DARKRED = (140, 20, 26)
GREEN = (29, 107, 52)
GOLD = (184, 134, 11)
NAVY = (18, 32, 64)
MIDNAVY = (24, 42, 78)
SKY = (168, 196, 224)
ORANGE = (232, 122, 44)
FLAME = (244, 178, 44)
DARK = (32, 28, 30)
LIGHTGREY = (200, 198, 190)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Split text into lines that fit width, keeping words whole."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(draw, xy, s, fnt, fill=INK):
    draw.text(xy, s, font=fnt, fill=fill)


def centred(draw, cx, y, s, fnt, fill=INK):
    w = draw.textlength(s, font=fnt)
    draw.text((cx - w / 2, y), s, font=fnt, fill=fill)


def rule(draw, y, x0=16, x1=1008, fill=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def pill(draw, x, y, label, fill):
    """A small CONFIRMED / REPORTED tag with white bold text."""
    fnt = font(SANS_B, 10)
    w = draw.textlength(label, font=fnt) + 14
    draw.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=fill)
    draw.text((x + 7, y + 2), label, font=fnt, fill=(255, 255, 255))
    return x + w


def source_line(draw, x, y, tag, source):
    end = pill(draw, x, y, tag, GREEN if tag == "CONFIRMED" else GOLD)
    text(draw, (end + 6, y + 1), "Source: " + source, font(SANS, 11), GREY)


def card_source(draw, x, y, tag, source):
    """Pictured-card tag line: pill plus the source name, no 'Source:'."""
    end = pill(draw, x, y, tag, GREEN if tag == "CONFIRMED" else GOLD)
    text(draw, (end + 6, y + 1), source, font(SANS, 11), GREY)


def kicker(draw, x, y, s):
    text(draw, (x, y), s, font(SANS_B, 11), RED)


def headline(draw, x, y, s, size=22, width=318, leading=26):
    fnt = font(SERIF_B, size)
    lines = wrap(draw, s, fnt, width)
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=fnt, fill=INK)
    return y + len(lines) * leading


def body(draw, x, y, s, width=318, size=11, leading=14):
    fnt = font(SANS, size)
    for i, line in enumerate(wrap(draw, s, fnt, width)):
        draw.text((x, y + i * leading), line, font=fnt, fill=INK)
    return y + len(wrap(draw, s, fnt, width)) * leading


# ---- lead pictures -------------------------------------------------------

def flame(draw, x, y, w, h):
    """A flat orange-yellow flame triangle with a smaller inner flame."""
    draw.polygon([(x, y + h), (x + w / 2, y), (x + w, y + h)], fill=ORANGE)
    draw.polygon([(x + w * 0.25, y + h), (x + w / 2, y + h * 0.35),
                  (x + w * 0.75, y + h)], fill=FLAME)


def smoke(draw, x, y, r=9):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(45, 42, 44))
    draw.ellipse([x + r * 0.7, y - r * 0.5, x + r * 2.1, y + r * 0.9],
                 fill=(45, 42, 44))


def refinery_tower(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(110, 108, 104))
    for i in range(3):
        yy = y + 6 + i * (h - 8) // 3
        draw.line([(x + 2, yy), (x + w - 2, yy)], fill=(80, 78, 74), width=2)


def drone_cross(draw, x, y, s=7):
    draw.line([(x - s, y), (x + s, y)], fill=(220, 220, 220), width=2)
    draw.line([(x, y - s), (x, y + s)], fill=(220, 220, 220), width=2)
    draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED)


def lead_cairo(draw, x, y, w, h):
    """Cairo ring road at night: overturned tanker, tall flames, charred cars."""
    draw.rectangle([x, y, x + w, y + h], fill=(64, 32, 22))
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(120, 52, 28))
    # Road with lane dashes.
    draw.rectangle([x, y + h * 0.68, x + w, y + h], fill=(30, 28, 28))
    for dx in range(0, w, 34):
        draw.rectangle([x + dx, y + h * 0.83, x + dx + 16, y + h * 0.86],
                       fill=(200, 198, 190))
    # Overturned tanker: grey cylinder on its side.
    draw.rectangle([x + 20, y + 34, x + 170, y + 52], fill=(170, 168, 164))
    draw.ellipse([x + 16, y + 34, x + 30, y + 52], fill=(140, 138, 134))
    draw.rectangle([x + 60, y + 38, x + 130, y + 44], fill=(200, 40, 40))
    # Tall flames rising from the tanker and the road.
    flame(draw, x + 28, y + 4, 34, 30)
    flame(draw, x + 66, y + 10, 28, 24)
    flame(draw, x + 104, y + 6, 30, 28)
    flame(draw, x + 180, y + 16, 24, 20)
    flame(draw, x + 216, y + 20, 20, 16)
    smoke(draw, x + 46, y + 2)
    smoke(draw, x + 120, y + 0)
    smoke(draw, x + 196, y + 6)
    # Charred cars on the road.
    for cx in (x + 196, x + 246, x + 286):
        draw.rectangle([cx, y + 56, cx + 26, y + 66], fill=(20, 18, 18))
        draw.rectangle([cx + 4, y + 50, cx + 20, y + 56], fill=(20, 18, 18))


def lead_kyiv(draw, x, y, w, h):
    """Kyiv at night: shopping centre and tower blocks hit, missile streaks."""
    draw.rectangle([x, y, x + w, y + h], fill=(14, 16, 44))
    for sx, sy in ((x + 16, y + 8), (x + 70, y + 6), (x + 150, y + 10),
                   (x + 250, y + 6), (x + 296, y + 14)):
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(240, 240, 200))
    draw.ellipse([x + 282, y + 6, x + 304, y + 28], fill=(226, 226, 210))
    # Missile streaks across the sky.
    for mx, my, ml in ((x + 30, y + 4, 34), (x + 120, y + 2, 40),
                       (x + 210, y + 6, 30)):
        draw.line([(mx, my), (mx + ml, my + ml // 3)], fill=(255, 240, 180),
                  width=2)
        draw.ellipse([mx + ml - 2, my + ml // 3 - 2, mx + ml + 2,
                      my + ml // 3 + 2], fill=(255, 240, 180))
    # Tower block, left, with lit windows.
    draw.rectangle([x + 16, y + 22, x + 106, y + h], fill=(96, 94, 90))
    for r in range(3):
        for c in range(4):
            wx = x + 26 + c * 22
            wy = y + 30 + r * 14
            lit = (r + c) % 3 == 0
            draw.rectangle([wx, wy, wx + 12, wy + 8],
                           fill=FLAME if lit else (40, 38, 40))
    # Shopping centre, centre, with a red sign band and fire at its base.
    draw.rectangle([x + 120, y + 30, x + 200, y + h], fill=(80, 78, 76))
    draw.rectangle([x + 120, y + 30, x + 200, y + 42], fill=(176, 30, 36))
    text(draw, (x + 138, y + 33), "MALL", font(SANS_B, 9),
         (255, 255, 255))
    for c in range(4):
        wx = x + 128 + c * 18
        draw.rectangle([wx, y + 48, wx + 12, y + 56], fill=(40, 38, 40))
    flame(draw, x + 132, y + 50, 26, 22)
    flame(draw, x + 168, y + 54, 18, 18)
    smoke(draw, x + 146, y + 46)
    # Second block, right, damaged with smoke.
    draw.rectangle([x + 216, y + 18, x + 302, y + h], fill=(88, 86, 84))
    for r in range(3):
        for c in range(4):
            wx = x + 226 + c * 20
            wy = y + 26 + r * 14
            lit = (r + c) % 4 == 0
            draw.rectangle([wx, wy, wx + 11, wy + 8],
                           fill=FLAME if lit else (40, 38, 40))
    smoke(draw, x + 260, y + 12)
    drone_cross(draw, x + 250, y + 44)


def lead_macys(draw, x, y, w, h):
    """Storm over the parade route: giant balloon low over an empty avenue."""
    draw.rectangle([x, y, x + w, y + h], fill=(110, 124, 142))
    # Rain streaks.
    for rx in range(0, w, 22):
        draw.line([(x + rx, y + 2), (x + rx - 6, y + 26)],
                  fill=(190, 200, 215), width=1)
        draw.line([(x + rx + 10, y + 30), (x + rx + 4, y + 52)],
                  fill=(190, 200, 215), width=1)
    # Buildings either side of the avenue.
    draw.rectangle([x, y + 10, x + 34, y + h], fill=(70, 72, 80))
    draw.rectangle([x + w - 34, y + 6, x + w, y + h], fill=(70, 72, 80))
    for wy in range(6):
        draw.rectangle([x + 6, y + 16 + wy * 10, x + 14, y + 22 + wy * 10],
                       fill=(150, 150, 140))
        draw.rectangle([x + w - 14, y + 12 + wy * 10, x + w - 6,
                        y + 18 + wy * 10], fill=(150, 150, 140))
    # Wet street with reflections.
    draw.rectangle([x, y + 58, x + w, y + h], fill=(40, 42, 48))
    for dx in range(40, w - 40, 30):
        draw.line([(x + dx, y + 64), (x + dx + 18, y + 64)],
                  fill=(120, 130, 150), width=2)
    # Giant blue balloon with a smiling face, tethered low.
    draw.ellipse([x + 120, y + 6, x + 216, y + 50], fill=(38, 90, 180))
    draw.ellipse([x + 148, y + 18, x + 158, y + 28], fill=(255, 255, 255))
    draw.ellipse([x + 178, y + 18, x + 188, y + 28], fill=(255, 255, 255))
    draw.ellipse([x + 151, y + 21, x + 155, y + 25], fill=(18, 18, 18))
    draw.ellipse([x + 181, y + 21, x + 185, y + 25], fill=(18, 18, 18))
    draw.arc([x + 156, y + 28, x + 180, y + 44], 20, 160, fill=(18, 18, 18),
             width=2)
    draw.line([(x + 140, y + 50), (x + 132, y + 58)], fill=(220, 220, 216),
              width=2)
    draw.line([(x + 196, y + 50), (x + 204, y + 58)], fill=(220, 220, 216),
              width=2)
    # Smaller red balloon behind it.
    draw.ellipse([x + 228, y + 20, x + 258, y + 42], fill=(200, 40, 40))
    draw.line([(x + 243, y + 42), (x + 240, y + 58)], fill=(220, 220, 216),
              width=2)


# ---- pictured cards -------------------------------------------------------

def stamp(draw, x, y, w, h, s, angle=-14, size=12):
    """A red diagonal rubber stamp, drawn on its own layer and rotated."""
    layer = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([8, 8, w + 8, h + 8], outline=RED, width=3)
    ld.text((12, 10), s, font=font(SANS_B, size), fill=RED)
    rot = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    draw._image.paste(rot, (int(x + w / 2 - rot.width / 2),
                            int(y + h / 2 - rot.height / 2)), rot)


def pic_bangkok(draw, x, y, w, h):
    """Bangchak depot: grey towers, one tall flame column, black smoke."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 200, 170))
    draw.rectangle([x, y + h * 0.82, x + w, y + h], fill=(40, 38, 36))
    refinery_tower(draw, x + 10, y + 22, 20, h - 22)
    refinery_tower(draw, x + 40, y + 16, 24, h - 16)
    refinery_tower(draw, x + 140, y + 24, 20, h - 24)
    flame(draw, x + 78, y + 2, 30, h * 0.68)
    flame(draw, x + 104, y + 12, 20, h * 0.5)
    smoke(draw, x + 92, y + 0)
    smoke(draw, x + 120, y + 4)
    draw.rectangle([x + 164, y + 40, x + 184, y + h - 8],
                   fill=(150, 148, 144))


def pic_bogor(draw, x, y, w, h):
    """Green hills, a flooded mine shaft, a rescue rope and helmet lamp."""
    draw.rectangle([x, y, x + w, y + h], fill=(168, 196, 224))
    draw.polygon([(x, y + h), (x + 70, y + 6), (x + 150, y + h)],
                 fill=(34, 90, 52))
    draw.polygon([(x + 90, y + h), (x + 150, y + 14), (x + w, y + h)],
                 fill=(24, 70, 44))
    # Shaft mouth in the hillside, water at its base.
    draw.rectangle([x + 66, y + 34, x + 106, y + 56], fill=(12, 10, 10))
    draw.ellipse([x + 66, y + 26, x + 106, y + 40], fill=(12, 10, 10))
    draw.rectangle([x + 66, y + 48, x + 106, y + 56], fill=(60, 120, 180))
    # Rescue rope down to the shaft and a helmet lamp.
    draw.line([(x + 86, y + 6), (x + 86, y + 34)], fill=(240, 200, 40),
              width=2)
    draw.ellipse([x + 82, y + 24, x + 90, y + 32], fill=FLAME)
    draw.ellipse([x + 84, y + 26, x + 88, y + 30], fill=(255, 255, 255))
    # Rain.
    for rx, ry in ((x + 20, y + 8), (x + 140, y + 10), (x + 170, y + 6)):
        draw.line([(rx, ry), (rx - 3, ry + 8)], fill=(90, 120, 160), width=1)


def pic_kim(draw, x, y, w, h):
    """Missile on its launcher at night, red star above the mountains."""
    draw.rectangle([x, y, x + w, y + h], fill=(16, 18, 30))
    for sx, sy in ((x + 12, y + 8), (x + 50, y + 6), (x + 160, y + 10),
                   (x + 178, y + 20)):
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    draw.polygon([(x, y + h), (x + 40, y + 44), (x + 90, y + h)],
                 fill=(40, 42, 52))
    draw.polygon([(x + 110, y + h), (x + 150, y + 50), (x + w, y + h)],
                 fill=(40, 42, 52))
    # Missile, white with a red band, on a dark launcher.
    draw.rectangle([x + 76, y + 48, x + 112, y + 58], fill=(30, 30, 34))
    draw.polygon([(x + 88, y + 10), (x + 94, y + 2), (x + 100, y + 10)],
                 fill=(200, 30, 40))
    draw.rectangle([x + 88, y + 10, x + 100, y + 48], fill=(240, 240, 236))
    draw.rectangle([x + 88, y + 22, x + 100, y + 28], fill=(200, 30, 40))
    draw.ellipse([x + 91, y + 32, x + 97, y + 38], fill=(90, 140, 210))
    # Red star.
    draw.polygon([(x + 152, y + 4), (x + 154, y + 10), (x + 160, y + 10),
                  (x + 155, y + 14), (x + 157, y + 20), (x + 152, y + 16),
                  (x + 147, y + 20), (x + 149, y + 14), (x + 144, y + 10),
                  (x + 150, y + 10)], fill=RED)


def pic_eu(draw, x, y, w, h):
    """EU blue, a ring of gold stars around a EUR 45bn label."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy, r = x + w // 2, y + h // 2 + 2, 24
    import math
    for i in range(12):
        ang = math.pi * 2 * i / 12 - math.pi / 2
        sx = cx + r * math.cos(ang)
        sy = cy + r * math.sin(ang)
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=FLAME)
    text(draw, (x + w // 2 - 26, y + h // 2 - 7), "EUR 45bn",
         font(SANS_B, 13), FLAME)


def pic_uk(draw, x, y, w, h):
    """Plane over an arrivals board reading 77,000."""
    draw.rectangle([x, y, x + w, y + h], fill=(168, 196, 224))
    draw.rectangle([x, y + h * 0.78, x + w, y + h], fill=(34, 90, 52))
    # Plane silhouette.
    draw.ellipse([x + 12, y + 14, x + 62, y + 26], fill=(255, 255, 255))
    draw.polygon([(x + 30, y + 14), (x + 44, y + 4), (x + 50, y + 14)],
                 fill=(255, 255, 255))
    draw.polygon([(x + 52, y + 20), (x + 70, y + 12), (x + 70, y + 22)],
                 fill=(255, 255, 255))
    # Arrivals board.
    draw.rectangle([x + 84, y + 10, x + 180, y + 46], fill=(16, 16, 20))
    text(draw, (x + 92, y + 14), "ARRIVALS", font(SANS_B, 8),
         (200, 200, 195))
    text(draw, (x + 92, y + 26), "77,000", font(SANS_B, 14),
         (255, 255, 255))
    # Suitcases on the grass.
    draw.rectangle([x + 14, y + 48, x + 30, y + 58], fill=(176, 30, 36))
    draw.rectangle([x + 34, y + 50, x + 46, y + 58], fill=(24, 42, 78))


def pic_ebola(draw, x, y, w, h):
    """Clinic tent with a red cross and a health worker in white PPE."""
    draw.rectangle([x, y, x + w, y + h], fill=(238, 226, 196))
    # Tent.
    draw.polygon([(x + 14, y + h - 6), (x + 62, y + 12), (x + 110, y + h - 6)],
                 fill=(250, 248, 240))
    draw.line([(x + 62, y + 12), (x + 62, y + h - 6)], fill=(120, 118, 112),
              width=2)
    # Red cross on the tent.
    draw.rectangle([x + 56, y + 30, x + 68, y + 44], fill=RED)
    draw.rectangle([x + 50, y + 35, x + 74, y + 39], fill=RED)
    # Health worker in white PPE.
    draw.ellipse([x + 138, y + 14, x + 156, y + 32], fill=(255, 255, 255))
    draw.rectangle([x + 136, y + 32, x + 158, y + 58], fill=(255, 255, 255))
    draw.rectangle([x + 136, y + 40, x + 142, y + 52], fill=(70, 140, 210))
    draw.rectangle([x + 152, y + 40, x + 158, y + 52], fill=(70, 140, 210))
    draw.rectangle([x + 120, y + 56, x + 172, y + 62], fill=(120, 118, 112))


def pic_germany(draw, x, y, w, h):
    """Synagogue with dome and Star of David, police tape across the front."""
    draw.rectangle([x, y, x + w, y + h], fill=(200, 204, 212))
    # Synagogue: pale building, blue dome, gold star.
    draw.ellipse([x + 66, y + 4, x + 106, y + 26], fill=(90, 110, 150))
    draw.rectangle([x + 40, y + 22, x + 132, y + 52], fill=(226, 220, 204))
    for i in range(4):
        wx = x + 50 + i * 20
        draw.rectangle([wx, y + 28, wx + 10, y + 44], fill=(90, 110, 150))
    draw.polygon([(x + 152, y + 6), (x + 154, y + 12), (x + 160, y + 12),
                  (x + 155, y + 16), (x + 157, y + 22), (x + 152, y + 18),
                  (x + 147, y + 22), (x + 149, y + 16), (x + 144, y + 12),
                  (x + 150, y + 12)], fill=GOLD)
    # Police tape.
    draw.rectangle([x, y + 52, x + w, y + 62], fill=(240, 200, 40))
    for tx in range(0, w, 16):
        draw.polygon([(x + tx, y + 62), (x + tx + 8, y + 52),
                      (x + tx + 12, y + 52), (x + tx + 4, y + 62)],
                     fill=(18, 18, 18))
    draw.ellipse([x + 6, y + 4, x + 16, y + 14], fill=(40, 90, 200))


def pic_dhaka(draw, x, y, w, h):
    """Dhaka street: police van with POLICE marking, buildings behind."""
    draw.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    draw.rectangle([x + 8, y + 8, x + 52, y + 40], fill=(150, 148, 144))
    draw.rectangle([x + 140, y + 6, x + 180, y + 40], fill=(168, 164, 158))
    for wy in range(3):
        draw.rectangle([x + 14, y + 14 + wy * 10, x + 24, y + 20 + wy * 10],
                       fill=(90, 110, 150))
        draw.rectangle([x + 148, y + 12 + wy * 10, x + 158,
                        y + 18 + wy * 10], fill=(90, 110, 150))
    draw.rectangle([x, y + 44, x + w, y + h], fill=(120, 118, 112))
    # Police van.
    draw.rectangle([x + 30, y + 26, x + 158, y + 50], fill=(255, 255, 255))
    draw.rectangle([x + 30, y + 34, x + 158, y + 40], fill=(24, 42, 120))
    text(draw, (x + 66, y + 27), "POLICE", font(SANS_B, 9),
         (24, 42, 120))
    draw.ellipse([x + 44, y + 48, x + 56, y + 58], fill=(18, 18, 18))
    draw.ellipse([x + 132, y + 48, x + 144, y + 58], fill=(18, 18, 18))
    # Two officers beside the van.
    for ox in (x + 164, x + 174):
        draw.ellipse([ox, y + 30, ox + 8, y + 38], fill=(30, 40, 70))
        draw.rectangle([ox - 2, y + 38, ox + 10, y + 58], fill=(24, 34, 66))


def pic_nvidia(draw, x, y, w, h):
    """Green NVDA chip beside a server rack, red HALT stamp across it."""
    draw.rectangle([x, y, x + w, y + h], fill=(10, 22, 52))
    # Chip with pins.
    draw.rectangle([x + 14, y + 10, x + 58, y + 54], fill=(0, 130, 60))
    draw.rectangle([x + 24, y + 20, x + 48, y + 44], fill=(0, 100, 46))
    text(draw, (x + 26, y + 28), "NVDA", font(SANS_B, 9),
         (255, 255, 255))
    for i in range(4):
        py = y + 16 + i * 10
        draw.line([(x + 8, py), (x + 14, py)], fill=(200, 200, 195), width=2)
        draw.line([(x + 58, py), (x + 64, py)], fill=(200, 200, 195), width=2)
    # Server rack.
    draw.rectangle([x + 78, y + 8, x + 118, y + 56], fill=(16, 16, 20))
    for r in range(5):
        ry = y + 13 + r * 9
        draw.rectangle([x + 83, ry, x + 100, ry + 4], fill=(40, 40, 46))
        col = (60, 200, 90) if r % 2 else (220, 60, 50)
        draw.ellipse([x + 106, ry, x + 111, ry + 5], fill=col)
    stamp(draw, x + 108, y + 30, 66, 18, "HALT", -16, size=13)


def pic_karachi(draw, x, y, w, h):
    """Collapsed building: tilted slabs, rubble, dust and a rescue ladder."""
    draw.rectangle([x, y, x + w, y + h], fill=(210, 200, 180))
    draw.ellipse([x + 130, y + 2, x + 172, y + 22], fill=(240, 236, 224))
    # Two tilted concrete slabs.
    draw.polygon([(x + 10, y + 52), (x + 70, y + 20), (x + 92, y + 28),
                  (x + 32, y + 60)], fill=(150, 148, 144))
    draw.polygon([(x + 84, y + 58), (x + 142, y + 30), (x + 162, y + 38),
                  (x + 104, y + 64)], fill=(130, 128, 124))
    # Windows on the slabs.
    for wx, wy in ((x + 44, y + 34), (x + 60, y + 28), (x + 116, y + 44),
                   (x + 132, y + 38)):
        draw.rectangle([wx, wy, wx + 8, wy + 6], fill=(50, 48, 46))
    # Rubble and dust at the base.
    draw.rectangle([x, y + 56, x + w, y + h], fill=(120, 116, 108))
    for rx, ry, rw in ((x + 12, y + 58, 14), (x + 40, y + 60, 10),
                       (x + 96, y + 58, 16), (x + 150, y + 60, 12)):
        draw.rectangle([rx, ry, rx + rw, ry + 5], fill=(90, 86, 80))
    draw.ellipse([x + 60, y + 50, x + 96, y + 60], fill=(200, 192, 178))
    # Rescue ladder leaning on the rubble.
    draw.line([(x + 168, y + 22), (x + 156, y + 58)], fill=(176, 30, 36),
              width=2)
    draw.line([(x + 176, y + 22), (x + 164, y + 58)], fill=(176, 30, 36),
              width=2)
    for i in range(4):
        yy = y + 28 + i * 8
        draw.line([(x + 166, yy), (x + 173, yy)], fill=(176, 30, 36),
                  width=2)



# ---- dotted world map -----------------------------------------------------

# LAND rows are (col_start, col_end) pairs, one list per row (26 rows):
LAND_ROWS = [
    [(2, 15), (17, 21), (30, 36), (44, 50)],
    [(2, 16), (17, 20), (29, 37), (42, 52)],
    [(3, 15), (28, 30), (30, 38), (40, 54)],
    [(4, 16), (29, 38), (39, 56)],
    [(5, 16), (29, 37), (38, 57), (59, 60)],
    [(5, 16), (30, 37), (38, 58), (59, 60)],
    [(6, 15), (30, 37), (38, 58)],
    [(7, 14), (30, 37), (39, 57)],
    [(7, 14), (30, 37), (40, 56)],
    [(8, 13), (30, 37), (41, 55)],
    [(8, 13), (29, 37), (42, 54)],
    [(9, 12), (29, 37), (43, 53)],
    [(9, 12), (11, 14), (30, 36), (44, 53)],
    [(10, 12), (11, 15), (30, 36), (46, 54)],
    [(11, 14), (31, 36), (48, 56)],
    [(11, 15), (31, 35), (49, 55)],
    [(11, 15), (31, 35)],
    [(12, 15), (31, 34), (52, 59)],
    [(12, 14), (31, 34), (52, 59)],
    [(12, 14), (53, 58)],
    [(12, 14), (53, 58)],
    [(12, 13)],
    [(12, 13)],
    [(12, 13)],
    [(12, 13)],
    [(12, 12)],
]

PINS = [
    (205, 876, "1"), (193, 859, "2"), (70, 866, "3"), (272, 888, "4"),
    (282, 898, "5"), (290, 866, "6"), (172, 864, "7"), (163, 854, "8"),
    (190, 896, "9"), (180, 852, "10"), (260, 881, "11"), (45, 861, "12"),
    (240, 876, "13"),
]


def draw_map(draw, x0, y0, cell=5.2):
    for r, spans in enumerate(LAND_ROWS):
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                cx = x0 + c * cell + cell / 2
                cy = y0 + r * cell + cell / 2
                draw.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6],
                             fill=MIDNAVY)
    fnt = font(SANS_B, 11)
    for px, py, num in PINS:
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                     outline=(255, 255, 255), width=1)
        w = draw.textlength(num, font=fnt)
        draw.text((px - w / 2, py - 7), num, font=fnt, fill=(255, 255, 255))



# ---- page assembly --------------------------------------------------------

STRIP = [
    ("CAIRO DEAD", "31"), ("KYIV HURT", "7"), ("DRONES", "113"),
    ("BANGKOK HURT", "7"), ("EBOLA", "12,000"), ("UK MIGRATION", "77,000"),
    ("BOGOR DEAD", "13"), ("MACY'S", "100 YRS"), ("EU LOAN", "EUR 45BN"),
    ("KARACHI MISSING", "17"),
]

LEADS = [
    ("CAIRO \u2022 EGYPT",
     "Fuel tanker fire kills 31 on Cairo ring road",
     "A fuel tanker overturned and burst into flames on Cairo's ring "
     "road, killing 31 people and injuring 21. Egypt mourned on "
     "Thursday as prosecutors detained the driver accused of causing "
     "the crash.",
     "CONFIRMED", "Egypt health ministry / Reuters", "cairo"),
    ("KYIV \u2022 UKRAINE",
     "Russian missiles hit Kyiv shopping centre; 7 hurt",
     "Ballistic missiles struck a shopping centre and two other "
     "buildings in Kyiv's Desnianskyi district overnight, wounding "
     "seven. Russia also launched 113 drones; air defences downed 87.",
     "CONFIRMED", "Reuters / Kyiv mayor", "kyiv"),
    ("NEW YORK \u2022 USA",
     "Macy's parade postponed in its 100th year",
     "A coastal storm forced the first postponement of the Macy's "
     "Thanksgiving Day Parade in its 100-year history. The parade "
     "moves to Saturday as a nor'easter batters the East Coast.",
     "CONFIRMED", "AP / Macy's", "macys"),
]

CARDS = [
    ("BANGKOK \u2022 THAILAND", "Blast at oil depot injures 7; residents evacuated",
     "CONFIRMED", "CNA / AFP", "bangkok"),
    ("BOGOR \u2022 INDONESIA", "Flooded gold mine kills 13; 13 still trapped",
     "CONFIRMED", "Reuters", "bogor"),
    ("N. KOREA", "Kim vows wider tactical nuclear deployment",
     "CONFIRMED", "KCNA / Reuters", "kim"),
    ("BRUSSELS \u2022 EU", "EU leaders split over EUR 45bn Ukraine loan",
     "REPORTED", "Reuters", "eu"),
    ("LONDON \u2022 UK", "Net migration falls to 77,000, lowest since 1997",
     "CONFIRMED", "ONS / Reuters", "uk"),
    ("DR CONGO", "Ebola cases pass 12,000 as outbreak spreads",
     "CONFIRMED", "Reuters", "ebola"),
    ("GERMANY", "Two held over plot to attack synagogues",
     "CONFIRMED", "Reuters", "germany"),
    ("DHAKA \u2022 BANGLADESH", "Hasina's ex-aide arrested before her return",
     "CONFIRMED", "Reuters", "dhaka"),
    ("TECH \u2022 NVIDIA", "Nvidia halts server shipments to 4 countries",
     "REPORTED", "Reuters", "nvidia"),
    ("KARACHI \u2022 PAKISTAN", "Building collapse kills 4; 17 still missing",
     "CONFIRMED", "Reuters", "karachi"),
]

PIC_FNS = {"bangkok": pic_bangkok, "bogor": pic_bogor,
           "kim": pic_kim, "eu": pic_eu,
           "uk": pic_uk, "ebola": pic_ebola,
           "germany": pic_germany, "dhaka": pic_dhaka,
           "nvidia": pic_nvidia, "karachi": pic_karachi}
LEAD_FNS = {"cairo": lead_cairo, "kyiv": lead_kyiv,
            "macys": lead_macys}

TIMELINE = [
    ("00:10", "Russian missiles hit Kyiv shopping centre"),
    ("02:30", "Cairo toll confirmed at 31; driver held"),
    ("05:00", "Ebola cases pass 12,000 in DR Congo"),
    ("07:45", "Bangkok oil depot blast injures 7"),
    ("09:00", "EU leaders open budget talks in Brussels"),
    ("09:30", "UK net migration falls to 77,000"),
    ("11:00", "Bogor mine toll rises to 13 dead"),
    ("14:00", "Kim vows wider nuclear deployment"),
    ("16:30", "Macy's parade moved to Saturday"),
]

ALSO_LEFT = [
    ("M. EAST", "Cairo driver detained over tanker crash"),
    ("M. EAST", "Hormuz: IRGC says supertanker hit by mine"),
    ("M. EAST", "Gaza strikes kill 9 in Deir al-Balah"),
    ("US", "Trump demands probe of GDP data"),
    ("US", "Trump, NATO chief urge Russia not to widen war"),
    ("US", "Musk: every US child gets two SpaceX shares"),
    ("US", "FedEx jet overruns Miami runway"),
    ("UKRAINE", "Biggest Russia\u2013Ukraine swap expected soon"),
    ("MARKETS", "Asia shares bounce back after tech recovery"),
    ("INDIA", "Ministry warns Netflix over Pakistani content"),
    ("INDIA", "Top court restores Anand Mohan conviction"),
]
ALSO_RIGHT = [
    ("US", "Judge blocks FCC review of ABC licences"),
    ("US", "Judge blocks birthright citizenship curbs"),
    ("US", "Sellers seek buyers for Nvidia AI chips"),
    ("PUERTO RICO", "Top court cancels Luma grid contract"),
    ("US", "Nor'easter batters East Coast with floods"),
    ("CHINA", "Shanghai party chief Chen Jining probed"),
    ("AFGHANISTAN", "Taliban replace women's names in Balkh"),
    ("PAKISTAN", "Chinese 'trackless tram' unveiled in Lahore"),
    ("MARKETS", "Chips, rare earths keep US\u2013China truce fragile"),
]

DATE_CHECK_LINES = (
    "Houthis claim Ras Tanura strike (Wed 25 Nov) \u2022 Abuelouf "
    "killed in Gaza (Wed 25 Nov) \u2022 Rosneft refineries ablaze "
    "(Wed 25 Nov)",
    "Asia tumbles; Dow 50,000 (Wed 25 Nov) \u2022 Huawei guilty "
    "10/12 (Wed 25 Nov) \u2022 Dell $54.9bn record (Wed 25 Nov) "
    "\u2022 COP31: no deal (Wed 25 Nov)",
)


def draw_briefs(draw, x, y, width, items, size=11):
    fnt = font(SANS, size)
    bold = font(SANS_B, size)
    lh = 11 if size <= 10 else 13
    yy = y
    for region, s in items:
        label = region + "  "
        lw = draw.textlength(label, font=bold)
        lines = wrap(draw, s, fnt, width - lw)
        draw.text((x, yy), label, font=bold, fill=RED)
        for i, line in enumerate(lines):
            draw.text((x + lw, yy + i * lh), line, font=fnt, fill=INK)
        yy += max(1, len(lines)) * lh + 1
    return yy


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    rule(draw, 10, width=2)
    text(draw, (16, 16), "EST. 2026 \u2022 ONE DAY, ONE PAGE",
         font(SANS_B, 11), GREY)
    right = "PRICE: FREE \u2022 1024 x 1024"
    text(draw, (1008 - draw.textlength(right, font=font(SANS_B, 11)), 16),
         right, font(SANS_B, 11), GREY)
    centred(draw, 512, 28, "THE WORLD IN ONE DAY", font(SERIF_B, 66))
    centred(draw, 512, 96, "THURSDAY 26 NOVEMBER 2026",
            font(SANS_B, 25), RED)
    rule(draw, 126, width=3)
    rule(draw, 130, width=1)

    # Numbers strip.
    draw.rectangle([16, 136, 1008, 168], fill=(14, 14, 14))
    col_w = 992 / len(STRIP)
    for i, (label, value) in enumerate(STRIP):
        cx = 16 + col_w * (i + 0.5)
        centred(draw, cx, 139, label, font(SANS_B, 9), (170, 170, 165))
        centred(draw, cx, 151, value, font(SANS_B, 15), (255, 255, 255))

    # Three leads.
    lead_w, gap = 318, 19
    for i, (kick, head, body_text, tag, src, art) in enumerate(LEADS):
        x = 16 + i * (lead_w + gap)
        kicker(draw, x, 176, kick)
        headline(draw, x, 192, head, size=22, width=lead_w)
        LEAD_FNS[art](draw, x, 246, lead_w, 74)
        body(draw, x, 326, body_text, width=lead_w)
        source_line(draw, x, 386, tag, src)
    rule(draw, 408, width=2)

    # The day in pictures: two rows of five cards.
    text(draw, (16, 410), "THE DAY IN PICTURES", font(SERIF_B, 20))
    note = "Every picture shows its own story"
    text(draw, (1008 - draw.textlength(note, font=font(SANS, 11)), 415),
         note, font(SANS, 11), GREY)
    card_w, card_gap = 188, 13
    for row in range(2):
        for col in range(5):
            idx = row * 5 + col
            kick, head, tag, src, art = CARDS[idx]
            x = 16 + col * (card_w + card_gap)
            img_y = 434 + row * 134
            PIC_FNS[art](draw, x, img_y, card_w, 64)
            kicker(draw, x, img_y + 68, kick)
            fnt = font(SANS_B, 11)
            for j, line in enumerate(wrap(draw, head, fnt, card_w)):
                draw.text((x, img_y + 82 + j * 14), line, font=fnt, fill=INK)
            card_source(draw, x, img_y + 114, tag, src)
    rule(draw, 700, width=2)

    # The day in UTC: nine entries in three columns.
    text(draw, (16, 708), "THE DAY IN UTC", font(SERIF_B, 20))
    for i, (t, s) in enumerate(TIMELINE):
        col, r = i % 3, i // 3
        x = 16 + col * 330
        y = 730 + r * 17
        text(draw, (x, y), t, font(SANS_B, 11), RED)
        text(draw, (x + 44, y), s, font(SANS, 11))
    rule(draw, 782, width=2)

    # Map and ALSO ON briefs. The subtitle sits between the heading and
    # the map; the map and briefs start 12px lower than before, keeping
    # the heading-to-map gap tight so everything still clears the
    # date-check box at y=970.
    text(draw, (16, 790), "WHERE THE NEWS HAPPENED", font(SERIF_B, 18))
    text(draw, (352, 790), "ALSO ON", font(SERIF_B, 18))
    text(draw, (16, 810), "Pins mark the pictured stories",
         font(SANS, 11), GREY)
    draw_map(draw, 18, 824, cell=5.0)
    draw_briefs(draw, 352, 824, 320, ALSO_LEFT, size=10)
    draw_briefs(draw, 688, 824, 320, ALSO_RIGHT, size=10)

    # Date check box and sources footer. Two fixed lines, so the
    # "(Mon 24 Nov)" items are never split across lines.
    draw.rectangle([16, 970, 1008, 1006], outline=RED, width=2)
    fnt = font(SANS, 12)
    bold = font(SANS_B, 12)
    head_txt = "DATE CHECK \u2014 NOT TODAY'S NEWS:  "
    line1, line2 = DATE_CHECK_LINES
    draw.text((24, 974), head_txt, font=bold, fill=RED)
    draw.text((24 + draw.textlength(head_txt, font=bold), 974), line1,
              font=fnt, fill=INK)
    draw.text((24, 988), line2, font=fnt, fill=INK)
    text(draw, (16, 1009),
         "SOURCES: Reuters, AP, AFP, CNN, Al Jazeera, Straits Times, CNA, "
         "NDTV, Economic Times, The Statesman", font(SANS, 10), GREY)

    img.save(OUT, "PNG")
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
