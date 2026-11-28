#!/usr/bin/env python3
"""news-image-20261127 R3 — from-scratch broadsheet render (PIL, build env only).
Fresh design system: banner lead + two half leads + 2-col small stories.
Classic bold serif (Noto Serif), mixed case, bright vector scenes.
Output: entry.png 1024x1024 + entry-300.png (300px test).
Deterministic: no randomness, no network, no timestamps in the image.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (176, 30, 30)
GREY = (90, 86, 78)
LIGHT = (232, 226, 212)
RULE = (150, 142, 128)
SKY = (191, 224, 238)
SEA = (156, 200, 232)
SAND = (232, 217, 168)
NAVY = (39, 65, 86)

F = "/usr/share/fonts/truetype/noto/"
D = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = os.path.join(F, "NotoSerif-Bold.ttf")
SERIF = os.path.join(F, "NotoSerif-Regular.ttf")
SERIF_I = os.path.join(F, "NotoSerif-Italic.ttf")
SERIF_BI = os.path.join(F, "NotoSerif-BoldItalic.ttf")
SANS_B = os.path.join(D, "DejaVuSans-Bold.ttf")
SANS = os.path.join(D, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def hline(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def badge(d, x, y, num, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    f = font(SANS_B, 13)
    t = str(num)
    tw = f.getlength(t)
    d.text((x + r - tw / 2, y + r - 9), t, font=f, fill=(255, 255, 255))


def status_color(s):
    return {"REPORTED": (46, 90, 136), "OFFICIAL": (46, 110, 58),
            "CONFIRMED": (46, 110, 58), "CLAIM": (176, 110, 20),
            "ONGOING": (110, 80, 140)}.get(s, (90, 86, 78))


# ---------------------------------------------------------------- scenes
def scene(d, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w / 2, y0 + h / 2
    if kind == "cloud":  # 1 — server room + cloud + warning
        d.rectangle(box, fill=(207, 228, 242))
        d.rectangle([x0, y1 - h * 0.42, x1, y1], fill=(226, 220, 204))
        for i, sx in enumerate([x0 + w * 0.08, x0 + w * 0.38, x0 + w * 0.68]):
            d.rectangle([sx, y0 + h * 0.30, sx + w * 0.24, y1 - h * 0.10],
                        fill=(58, 84, 110), outline=INK, width=1)
            for ly in range(3):
                yy = y0 + h * 0.38 + ly * h * 0.16
                d.rectangle([sx + 4, yy, sx + w * 0.24 - 4, yy + 4],
                            fill=(120, 200, 120) if ly != 1 else (240, 90, 60))
        d.ellipse([x0 + w * 0.55, y0 + h * 0.04, x0 + w * 0.95, y0 + h * 0.30],
                  fill=(255, 255, 255))
        d.ellipse([x0 + w * 0.48, y0 + h * 0.12, x0 + w * 0.78, y0 + h * 0.32],
                  fill=(255, 255, 255))
        tx, ty = x0 + w * 0.72, y0 + h * 0.42
        d.polygon([(tx, ty), (tx + 26, ty + 30), (tx - 26, ty + 30)], fill=(240, 60, 40))
        d.text((tx - 3, ty + 8), "!", font=font(SANS_B, 18), fill=(255, 255, 255))
    elif kind == "flotilla":  # 2 — ships + U-turn arrow
        d.rectangle(box, fill=(220, 238, 247))
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=SEA)
        for i, sx in enumerate([x0 + w * 0.08, x0 + w * 0.40, x0 + w * 0.70]):
            sy = y0 + h * (0.58 + 0.06 * (i % 2))
            d.polygon([(sx, sy), (sx + w * 0.22, sy), (sx + w * 0.19, sy + h * 0.12),
                       (sx + w * 0.03, sy + h * 0.12)], fill=NAVY)
            d.rectangle([sx + w * 0.09, sy - h * 0.14, sx + w * 0.13, sy],
                        fill=(120, 60, 40))
        # U-turn arrow: top semicircle + arrowhead joined at its right end
        d.arc([x0 + w * 0.56, y0 + h * 0.04, x0 + w * 0.92, y0 + h * 0.50],
              start=180, end=360, fill=RED, width=5)
        ax = x0 + w * 0.92
        ay = y0 + h * 0.27
        d.polygon([(ax - 9, ay - 3), (ax + 9, ay - 3), (ax, ay + 13)], fill=RED)
    elif kind == "gulf":  # 3 — bright tanker + aircraft (rev1: no dark silhouette)
        d.rectangle(box, fill=(214, 234, 246))
        # sun + clouds (bright sky)
        d.ellipse([x0 + w * 0.06, y0 + h * 0.06, x0 + w * 0.16, y0 + h * 0.20],
                  fill=(252, 222, 120))
        d.ellipse([x0 + w * 0.30, y0 + h * 0.08, x0 + w * 0.52, y0 + h * 0.20],
                  fill=(255, 255, 255))
        d.ellipse([x0 + w * 0.40, y0 + h * 0.14, x0 + w * 0.58, y0 + h * 0.26],
                  fill=(255, 255, 255))
        d.rectangle([x0, y0 + h * 0.58, x1, y1], fill=SEA)
        # white wave lines
        for wy, wx0, wx1 in [(0.62, 0.04, 0.30), (0.70, 0.55, 0.82),
                             (0.86, 0.10, 0.42), (0.92, 0.60, 0.92)]:
            d.line([(x0 + w * wx0, y0 + h * wy), (x0 + w * wx1, y0 + h * wy)],
                   fill=(255, 255, 255), width=2)
        # tanker hull: bright red-orange with white waterline stripe
        d.polygon([(x0 + w * 0.08, y0 + h * 0.64), (x0 + w * 0.90, y0 + h * 0.64),
                   (x0 + w * 0.84, y0 + h * 0.82), (x0 + w * 0.14, y0 + h * 0.82)],
                  fill=(205, 80, 45))
        d.polygon([(x0 + w * 0.08, y0 + h * 0.64), (x0 + w * 0.90, y0 + h * 0.64),
                   (x0 + w * 0.885, y0 + h * 0.69),
                   (x0 + w * 0.095, y0 + h * 0.69)],
                  fill=(255, 255, 255))
        # container stacks in bright colours
        for cx0, col in [(0.16, (40, 110, 180)), (0.32, (60, 150, 90)),
                         (0.48, (240, 200, 60))]:
            d.rectangle([x0 + w * cx0, y0 + h * 0.52, x0 + w * (cx0 + 0.13),
                         y0 + h * 0.64], fill=col, outline=(255, 255, 255),
                        width=1)
        # cream superstructure + funnel with white band
        d.rectangle([x0 + w * 0.66, y0 + h * 0.46, x0 + w * 0.82, y0 + h * 0.64],
                    fill=(245, 240, 225), outline=(150, 140, 120), width=1)
        for wy in range(2):
            d.rectangle([x0 + w * 0.68, y0 + h * (0.50 + wy * 0.06),
                         x0 + w * 0.80, y0 + h * (0.53 + wy * 0.06)],
                        fill=(60, 80, 100))
        d.rectangle([x0 + w * 0.84, y0 + h * 0.44, x0 + w * 0.88, y0 + h * 0.64],
                    fill=(200, 60, 40))
        d.rectangle([x0 + w * 0.84, y0 + h * 0.50, x0 + w * 0.88, y0 + h * 0.54],
                    fill=(255, 255, 255))
        # aircraft: white fuselage + wings, dark outline
        px, py = x0 + w * 0.42, y0 + h * 0.22
        d.ellipse([px, py, px + w * 0.34, py + h * 0.10], fill=(255, 255, 255),
                  outline=INK, width=1)
        d.polygon([(px + w * 0.12, py + h * 0.04), (px + w * 0.18, py - h * 0.10),
                   (px + w * 0.23, py + h * 0.04)], fill=(255, 255, 255),
                  outline=INK)
        d.polygon([(px + w * 0.14, py + h * 0.06), (px + w * 0.20, py + h * 0.20),
                   (px + w * 0.25, py + h * 0.06)], fill=(255, 255, 255),
                  outline=INK)
        d.ellipse([px + w * 0.28, py + h * 0.02, px + w * 0.32, py + h * 0.08],
                  fill=(120, 160, 200))
        # red hit badge at the stern
        rx, ry = x0 + w * 0.86, y0 + h * 0.70
        d.ellipse([rx - 9, ry - 9, rx + 9, ry + 9], outline=RED, width=3)
        d.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=RED)
    elif kind == "gaza":  # 4 — sand buildings + smoke
        d.rectangle(box, fill=(242, 227, 200))
        for i, (bx, bw, bh) in enumerate([(0.05, 0.26, 0.62), (0.36, 0.30, 0.80),
                                          (0.70, 0.24, 0.55)]):
            d.rectangle([x0 + w * bx, y1 - h * bh, x0 + w * (bx + bw), y1],
                        fill=(214, 178, 120), outline=(150, 120, 80), width=1)
            for wy in range(2):
                for wx in range(2):
                    d.rectangle([x0 + w * (bx + 0.04 + wx * 0.11),
                                 y1 - h * (bh - 0.12 - wy * 0.22),
                                 x0 + w * (bx + 0.10 + wx * 0.11),
                                 y1 - h * (bh - 0.20 - wy * 0.22)],
                                fill=(90, 70, 50))
        for i, (sx, sy, sr) in enumerate([(0.55, 0.30, 0.10), (0.62, 0.18, 0.13),
                                          (0.72, 0.08, 0.09)]):
            d.ellipse([x0 + w * (sx - sr), y0 + h * sy, x0 + w * (sx + sr),
                       y0 + h * (sy + sr * 1.4)], fill=(150, 148, 142))
    elif kind == "court":  # 5 — courthouse + gavel
        d.rectangle(box, fill=(232, 226, 204))
        d.polygon([(x0 + w * 0.15, y0 + h * 0.42), (x0 + w * 0.85, y0 + h * 0.42),
                   (cx, y0 + h * 0.16)], fill=(176, 140, 96))
        for i in range(4):
            px = x0 + w * (0.20 + i * 0.20)
            d.rectangle([px, y0 + h * 0.42, px + w * 0.06, y1 - h * 0.08],
                        fill=(240, 234, 214), outline=(150, 130, 100), width=1)
        d.rectangle([x0 + w * 0.12, y1 - h * 0.10, x0 + w * 0.88, y1 - h * 0.02],
                    fill=(120, 100, 70))
        d.rectangle([x0 + w * 0.62, y0 + h * 0.62, x0 + w * 0.92, y0 + h * 0.70],
                    fill=(122, 82, 40))
        d.rectangle([x0 + w * 0.66, y0 + h * 0.52, x0 + w * 0.88, y0 + h * 0.62],
                    fill=(90, 60, 30))
    elif kind == "podium":  # 6 — podium + flags + mic
        d.rectangle(box, fill=(220, 238, 247))
        for i, (fx, c1, c2) in enumerate([(0.10, (0, 90, 170), (255, 215, 0)),
                                         (0.68, (0, 90, 170), (255, 215, 0))]):
            px = x0 + w * fx
            d.line([(px, y0 + h * 0.10), (px, y0 + h * 0.55)], fill=INK, width=2)
            d.rectangle([px, y0 + h * 0.10, px + w * 0.18, y0 + h * 0.26], fill=c1)
            d.rectangle([px, y0 + h * 0.26, px + w * 0.18, y0 + h * 0.42], fill=c2)
        d.rectangle([x0 + w * 0.30, y0 + h * 0.55, x0 + w * 0.70, y1],
                    fill=(39, 65, 86))
        d.rectangle([x0 + w * 0.30, y0 + h * 0.55, x0 + w * 0.70, y0 + h * 0.62],
                    fill=(58, 84, 110))
        d.line([(cx, y0 + h * 0.30), (cx, y0 + h * 0.55)], fill=INK, width=2)
        d.ellipse([cx - 6, y0 + h * 0.24, cx + 6, y0 + h * 0.36], fill=INK)
    elif kind == "desert":  # 7 — desert + guard post + sun
        d.rectangle(box, fill=(247, 230, 180))
        d.ellipse([x0 + w * 0.68, y0 + h * 0.06, x0 + w * 0.90, y0 + h * 0.30],
                  fill=(242, 183, 5))
        d.rectangle([x0, y0 + h * 0.62, x1, y1], fill=(222, 196, 130))
        d.rectangle([x0 + w * 0.30, y0 + h * 0.42, x0 + w * 0.62, y0 + h * 0.62],
                    fill=(176, 140, 96))
        d.polygon([(x0 + w * 0.26, y0 + h * 0.42), (x0 + w * 0.66, y0 + h * 0.42),
                   (x0 + w * 0.46, y0 + h * 0.28)], fill=(150, 110, 70))
        d.line([(x0 + w * 0.80, y0 + h * 0.30), (x0 + w * 0.80, y0 + h * 0.62)],
               fill=INK, width=2)
        d.rectangle([x0 + w * 0.80, y0 + h * 0.30, x0 + w * 0.94, y0 + h * 0.42],
                    fill=(0, 90, 170))
    elif kind == "boat":  # 8 — sea + boat + life ring
        d.rectangle(box, fill=(220, 238, 247))
        d.rectangle([x0, y0 + h * 0.55, x1, y1], fill=SEA)
        d.polygon([(x0 + w * 0.22, y0 + h * 0.66), (x0 + w * 0.78, y0 + h * 0.66),
                   (x0 + w * 0.70, y0 + h * 0.82), (x0 + w * 0.30, y0 + h * 0.82)],
                  fill=(122, 59, 46))
        d.polygon([(x0 + w * 0.48, y0 + h * 0.18), (x0 + w * 0.48, y0 + h * 0.64),
                   (x0 + w * 0.74, y0 + h * 0.64)], fill=(255, 255, 255),
                  outline=(150, 150, 140))
        d.ellipse([x0 + w * 0.78, y0 + h * 0.10, x0 + w * 0.96, y0 + h * 0.30],
                  outline=(240, 110, 20), width=5)
    elif kind == "shop":  # 9 — storefront + bags
        d.rectangle(box, fill=(232, 226, 204))
        d.rectangle([x0 + w * 0.08, y0 + h * 0.30, x0 + w * 0.92, y1 - h * 0.06],
                    fill=(240, 234, 214), outline=(150, 130, 100), width=1)
        for i in range(5):
            c = RED if i % 2 == 0 else (255, 255, 255)
            d.rectangle([x0 + w * (0.08 + i * 0.168), y0 + h * 0.30,
                         x0 + w * (0.08 + (i + 1) * 0.168), y0 + h * 0.46], fill=c)
        d.rectangle([x0 + w * 0.16, y0 + h * 0.55, x0 + w * 0.40, y0 + h * 0.88],
                    fill=(46, 90, 136))
        d.rectangle([x0 + w * 0.60, y0 + h * 0.55, x0 + w * 0.84, y0 + h * 0.88],
                    fill=(176, 110, 20))
        d.arc([x0 + w * 0.22, y0 + h * 0.44, x0 + w * 0.34, y0 + h * 0.60],
              start=180, end=360, fill=INK, width=2)
        d.arc([x0 + w * 0.66, y0 + h * 0.44, x0 + w * 0.78, y0 + h * 0.60],
              start=180, end=360, fill=INK, width=2)
    elif kind == "govt":  # 10 — domed building + flags
        d.rectangle(box, fill=(232, 226, 204))
        d.rectangle([x0 + w * 0.14, y0 + h * 0.50, x0 + w * 0.86, y1 - h * 0.06],
                    fill=(214, 178, 120), outline=(150, 120, 80), width=1)
        d.pieslice([cx - w * 0.16, y0 + h * 0.14, cx + w * 0.16, y0 + h * 0.58],
                   start=180, end=360, fill=(122, 82, 40))
        for i, fx in enumerate([0.18, 0.76]):
            px = x0 + w * fx
            d.line([(px, y0 + h * 0.16), (px, y0 + h * 0.50)], fill=INK, width=2)
            d.rectangle([px, y0 + h * 0.16, px + w * 0.12, y0 + h * 0.30],
                        fill=(200, 40, 40) if i == 0 else (0, 110, 60))
    elif kind == "parl":  # 11 — parliament + maple leaf
        d.rectangle(box, fill=(220, 238, 247))
        d.rectangle([x0 + w * 0.10, y0 + h * 0.52, x0 + w * 0.90, y1 - h * 0.06],
                    fill=(214, 200, 160), outline=(150, 130, 100), width=1)
        d.rectangle([x0 + w * 0.44, y0 + h * 0.18, x0 + w * 0.56, y0 + h * 0.52],
                    fill=(190, 170, 130))
        d.polygon([(x0 + w * 0.42, y0 + h * 0.18), (x0 + w * 0.58, y0 + h * 0.18),
                   (cx, y0 + h * 0.06)], fill=(150, 120, 80))
        lx, ly = x0 + w * 0.78, y0 + h * 0.28
        sc = 0.45
        d.polygon([(lx, ly - 12 * sc), (lx + 5 * sc, ly - 2 * sc),
                   (lx + 13 * sc, ly - 6 * sc), (lx + 9 * sc, ly + 3 * sc),
                   (lx + 14 * sc, ly + 8 * sc), (lx + 4 * sc, ly + 8 * sc),
                   (lx + 2 * sc, ly + 15 * sc), (lx - 2 * sc, ly + 15 * sc),
                   (lx - 4 * sc, ly + 8 * sc), (lx - 14 * sc, ly + 8 * sc),
                   (lx - 9 * sc, ly + 3 * sc), (lx - 13 * sc, ly - 6 * sc),
                   (lx - 5 * sc, ly - 2 * sc)], fill=(200, 30, 30))
    elif kind == "ballot":  # 12 — ballot box + flag stripes
        d.rectangle(box, fill=(232, 226, 204))
        d.rectangle([x0, y0 + h * 0.72, x1, y1], fill=(214, 178, 120))
        d.rectangle([x0 + w * 0.28, y0 + h * 0.38, x0 + w * 0.72, y0 + h * 0.74],
                    fill=(240, 234, 214), outline=INK, width=1)
        d.rectangle([x0 + w * 0.28, y0 + h * 0.38, x0 + w * 0.72, y0 + h * 0.50],
                    fill=RED)
        d.rectangle([x0 + w * 0.28, y0 + h * 0.50, x0 + w * 0.72, y0 + h * 0.62],
                    fill=(255, 215, 0))
        d.rectangle([x0 + w * 0.44, y0 + h * 0.14, x0 + w * 0.56, y0 + h * 0.40],
                    fill=(255, 255, 255), outline=INK, width=1)
        d.line([(x0 + w * 0.47, y0 + h * 0.22), (x0 + w * 0.53, y0 + h * 0.32)],
               fill=RED, width=2)
        d.line([(x0 + w * 0.53, y0 + h * 0.22), (x0 + w * 0.47, y0 + h * 0.32)],
               fill=RED, width=2)
    elif kind == "fern":  # 13 — green hills + beehive + fern
        d.rectangle(box, fill=(220, 238, 247))
        d.ellipse([x0 - w * 0.2, y0 + h * 0.55, x0 + w * 0.7, y1 + h * 0.3],
                  fill=(110, 160, 90))
        d.ellipse([x0 + w * 0.4, y0 + h * 0.65, x1 + w * 0.2, y1 + h * 0.3],
                  fill=(80, 140, 70))
        bx, by = x0 + w * 0.58, y0 + h * 0.30
        d.rectangle([bx, by, bx + w * 0.26, y0 + h * 0.72], fill=(200, 200, 190),
                    outline=(120, 120, 110), width=1)
        d.pieslice([bx - 4, by - h * 0.14, bx + w * 0.26 + 4, by + h * 0.14],
                   start=180, end=360, fill=(160, 160, 150))
        fx = x0 + w * 0.16
        d.line([(fx, y0 + h * 0.60), (fx, y0 + h * 0.94)], fill=(30, 110, 50),
               width=2)
        for i in range(4):
            yy = y0 + h * (0.64 + i * 0.07)
            ln = 8 - i
            d.line([(fx, yy), (fx - ln, yy - 4)], fill=(30, 110, 50), width=2)
            d.line([(fx, yy), (fx + ln, yy - 4)], fill=(30, 110, 50), width=2)
    else:
        d.rectangle(box, fill=SKY)


# ---------------------------------------------------------------- data
LEADS = [
    dict(num=1, city="WASHINGTON", field="CYBER", status="REPORTED",
         source="Reuters", kind="cloud",
         head="Hackers breach Air Force Cloud One",
         sub=("Intruders got inside the US Air Force's flagship cloud platform, putting "
              "tactical, personnel and logistics data at risk; the breach surfaced "
              "during an upgrade."),
         why=("Cloud One carries the Air Force's sensitive data — a breach there is a "
              "breach of the service's digital backbone.")),
    dict(num=2, city="MEDITERRANEAN", field="WAR", status="REPORTED",
         source="Reuters", kind="flotilla",
         head="Russian flotilla turns back after warship sunk",
         sub=("A convoy of Russian ships carrying military vehicles for Libya turned "
              "around after Ukrainian sea drones sank a corvette in Benghazi port "
              "on 22 Nov."),
         why="Ukraine's strike forced Moscow to protect its naval assets."),
    dict(num=3, city="GULF OF OMAN", field="CONFLICT", status="REPORTED",
         source="CBS / Al Jazeera", kind="gulf",
         head="US disables second ship in Iran blockade",
         sub=("A US aircraft fired on the stern of a Palau-flagged merchant ship after "
              "warnings; crew unharmed, propulsion knocked out. Day 16 of the blockade."),
         why="The blockade keeps shipping and oil markets on edge worldwide."),
]

SMALL = [
    dict(num=4, city="GAZA CITY", field="WAR", status="REPORTED", source="Al Jazeera",
         kind="gaza", head="Gaza strikes kill four on Friday",
         sub="Hamas chief's son survives; two MSF staff die in a clinic hit."),
    dict(num=5, city="MALINDI", field="JUSTICE", status="OFFICIAL", source="Reuters",
         kind="court", head="Cult leader guilty over 123 more deaths",
         sub="Mackenzie convicted in Mombasa; already serving 200 years."),
    dict(num=6, city="KYIV", field="POLITICS", status="REPORTED", source="BBC",
         kind="podium", head="Zelensky: strange to call Putin a friend",
         sub="Kyiv offers a Black Sea ceasefire for grain; Russia silent."),
    dict(num=7, city="SANAM", field="CONFLICT", status="REPORTED", source="Reuters",
         kind="desert", head="Gunmen kill 13 soldiers in Niger",
         sub="National Guard post hit near the Mali border; 20 wounded."),
    dict(num=8, city="EL HIERRO", field="MIGRATION", status="REPORTED",
         source="Reuters", kind="boat",
         head="Eight migrants dead off Canary Islands",
         sub="Boat carrying about 100 rescued; Spain sends emergency staff."),
    dict(num=9, city="NEW YORK", field="MARKETS", status="REPORTED", source="Reuters",
         kind="shop", head="Black Friday crowds return as tech rebounds",
         sub="Dow futures up 683; Sandisk gains 16% as AI worries ease."),
    dict(num=10, city="BAGHDAD", field="POLITICS", status="REPORTED",
         source="Reuters", kind="govt",
         head="Trump backs Baghdad in Kurdish oil standoff",
         sub="US backs PM's drive to assert state control, stop smuggling."),
    dict(num=11, city="OTTAWA", field="JUSTICE", status="OFFICIAL", source="BBC",
         kind="parl", head="Canada court upholds Quebec symbols ban",
         sub="Top court largely upholds 2019 law on religious symbols."),
    dict(num=12, city="MADRID", field="POLITICS", status="REPORTED", source="BBC",
         kind="ballot", head="Sánchez makes final pitch as polls favour right",
         sub="Spain votes Sunday; People's Party may need Vox to govern."),
    dict(num=13, city="WELLINGTON", field="POLITICS", status="OFFICIAL",
         source="Reuters", kind="fern",
         head="NZ coalition one seat short of majority",
         sub="Final count: 65 of 130; Opportunity Party holds the votes."),
]

ALSO = [
    (14, "Plateau attack kills 17 villagers. (Reuters)"),
    (15, "164 freed from Delhi fraud racket. (Reuters)"),
    (16, "CPTPP opens accession talks with 3 states. (Reuters)"),
    (17, "Brands shift $254m orders out of Bangladesh. (Reuters)"),
    (18, "Houthis keep hitting Saudi targets. (Al Jazeera)"),
    (19, "Estonia to shut 5 Russia crossings on 1 Dec. (Euronews)"),
    (20, "Earth tops 2°C for seven days straight. (Phys.org)"),
    (21, "UN: hunger to deepen in 16 hotspots. (CBC)"),
    (22, "Mexico files complaint over DEA tip lines. (Al Jazeera)"),
    (23, "Nine children return from Russia. (Kyiv Independent)"),
    (24, "Oil slips as Iraq seeks higher OPEC+ quota. (OilPrice)"),
    (25, "Russia denies nuclear satellite plan. (Guardian)"),
    (26, "Tokyo inflation 2.9%, a 16-month high. (Reuters)"),
    (27, "Australia: LNG exporters must reserve 20%. (Reuters)"),
    (28, "US chip curbs threaten Chinese AI models. (Reuters)"),
    (29, "SAP weighs 10,000 job cuts. (Bloomberg)"),
    (30, "Canary arrivals break single-day record. (Reuters)"),
    (31, "China factory profits grow fastest in 5 months. (Reuters)"),
    (32, "Forest beat Chelsea 3–2. (BBC)"),
    (33, "Costa Rica bars UN rapporteur Albanese. (Al Jazeera)"),
    (34, "Uganda to pull troops from Congo town. (France 24)"),
    (35, "Serbia sets presidential vote for 27 Dec. (Al Jazeera)"),
]

KPI = [
    ("13", "soldiers killed in Niger"),
    ("123", "manslaughter counts"),
    ("+3.74%", "Shanghai stocks jump"),
    ("164", "people freed in Delhi"),
    ("65", "NZ seats of 130, one short"),
    ("20%", "LNG for home use"),
]

REGIONS = [("N. AMERICA", 5, (51, 86, 107)), ("EUROPE", 10, (138, 90, 43)),
           ("MID. EAST", 5, (163, 59, 46)), ("SUB-SAH. AFRICA", 4, (78, 122, 58)),
           ("E & SE ASIA", 3, (176, 126, 30)), ("S. ASIA", 2, (107, 78, 138)),
           ("OCEANIA", 2, (46, 122, 107)), ("N. AFRICA", 1, (176, 90, 122)),
           ("LAT. AMERICA", 1, (90, 122, 176)), ("GLOBAL", 2, (119, 119, 119))]

TIMELINE = [
    ("DAWN", "Gaza strikes kill four"),
    ("MORNING", "Shanghai +3.74%; Tokyo CPI 2.9%"),
    ("MIDDAY", "Mackenzie verdict in Mombasa"),
    ("AFTERNOON", "Black Friday crowds in US malls"),
    ("NIGHT", "Flotilla turns back in the Med"),
]

DATE_CHECK = ("Left out because they happened on an earlier day: US tariff plan "
              "(25 Nov) · Thanksgiving storm, 900k+ out (26 Nov) · Kuwait drone deaths "
              "(26 Nov) · EU summit fails (26 Nov) · Korea rates to 3.25% (26 Nov) · "
              "GTA VI $3.8bn sales (19 Nov) · Hegseth vote blocked 211–204 (10 Nov).")

MAP_PINS = [  # (num, lon, lat, label, dx, dy) — dx/dy nudge pins apart where
    # true positions collide (US east coast x3, Europe/Med cluster); schematic map
    (1, -77.0, 38.9, "Washington", -11, 9),
    (2, 15.0, 34.0, "Med off Libya", -7, 11),
    (3, 58.0, 24.0, "Gulf of Oman", 11, 7),
    (4, 34.5, 31.5, "Gaza", 3, 10),
    (5, 39.7, -4.0, "Mombasa", 0, 0),
    (6, 30.5, 50.5, "Kyiv", 11, -9),
    (7, 3.9, 13.8, "Sanam", 0, 12),
    (8, -18.0, 27.7, "El Hierro", -12, 8),
    (9, -74.0, 40.7, "New York", 14, 2),
    (10, 44.4, 33.3, "Baghdad", 13, 1),
    (11, -75.7, 45.4, "Ottawa", 2, -14),
    (12, -3.7, 40.4, "Madrid", -13, 3),
    (13, 174.8, -41.3, "Wellington", -4, 0),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-100, 68), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-80, 32), (-90, 21), (-97, 16), (-105, 20),
     (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-158, 58), (-168, 66)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52), (-73, -40),
     (-75, -20), (-80, -5), (-80, 10)],
    [(-10, 36), (-2, 37), (3, 42), (8, 44), (12, 44), (18, 40), (23, 36),
     (28, 36), (30, 42), (28, 45), (23, 46), (19, 46), (13, 47), (8, 50),
     (2, 51), (-2, 50), (-5, 48), (-2, 43), (-9, 43), (-9, 37), (-10, 36)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 11),
     (48, 2), (40, -10), (35, -18), (30, -26), (20, -35), (15, -30), (12, -18),
     (9, 4), (0, 6), (-8, 5), (-15, 11), (-17, 15), (-16, 20), (-14, 28),
     (-10, 31), (-6, 35)],
    [(30, 36), (35, 42), (42, 44), (48, 42), (52, 38), (55, 28), (58, 25),
     (62, 25), (67, 25), (72, 20), (76, 10), (80, 8), (85, 18), (90, 22),
     (95, 16), (100, 10), (103, 2), (100, 8), (105, 10), (109, 15), (108, 20),
     (105, 30), (100, 38), (95, 45), (90, 50), (85, 55), (80, 60), (75, 68),
     (70, 72), (65, 70), (60, 68), (55, 68), (50, 70), (45, 68), (40, 66),
     (35, 64), (30, 60), (30, 55), (28, 50), (30, 45), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]


# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 28
    CW = W - 2 * MX  # 968
    y = 8
    # top bar
    f_top = font(SANS, 10)
    d.text((MX, y), "VOL. II · No. 331", font=f_top, fill=GREY)
    t = "PRICE: ONE DAY'S NEWS"
    d.text((W - MX - f_top.getlength(t), y), t, font=f_top, fill=GREY)
    y += 16
    hline(d, MX, W - MX, y, fill=RULE, width=1)
    y += 5
    # kicker — day named (1)
    f_kick = font(SANS_B, 13)
    d.text((MX, y), "THE WORLD IN ONE DAY — FRIDAY 27 NOVEMBER 2026",
           font=f_kick, fill=RED)
    f_kick_r = font(SANS, 11)
    t = "35 DATED STORIES · 10 REGIONS · 18 FIELDS"
    d.text((W - MX - f_kick_r.getlength(t), y + 1), t, font=f_kick_r, fill=INK)
    y += 20
    hline(d, MX, W - MX, y, fill=INK, width=2)
    y += 3
    hline(d, MX, W - MX, y, fill=INK, width=1)
    y += 5
    # paper name
    f_name = font(SERIF_B, 30)
    t = "The World Dispatch"
    d.text(((W - f_name.getlength(t)) / 2, y), t, font=f_name, fill=INK)
    y += 30
    # masthead date — day named (2)
    f_date = font(SERIF_B, 50)
    t = "Friday 27 November 2026"
    d.text(((W - f_date.getlength(t)) / 2, y), t, font=f_date, fill=INK)
    y += 52
    # deck (red italic) — day named (3) via FRIDAY
    f_deck = font(SERIF_I, 15)
    deck = ("FRIDAY — Hackers breach Air Force cloud · Russian flotilla turns back · "
            "US disables second ship")
    dw = f_deck.getlength(deck)
    assert dw <= CW, f"deck too wide: {dw}"
    d.text(((W - dw) / 2, y), deck, font=f_deck, fill=RED)
    y += 20
    # region chips
    f_chip = font(SANS_B, 10)
    slot = CW / len(REGIONS)
    for i, (name, count, color) in enumerate(REGIONS):
        cx = MX + i * slot
        d.rectangle([cx, y + 3, cx + 10, y + 13], fill=color)
        d.text((cx + 14, y + 2), f"{name} {count}", font=f_chip, fill=INK)
    y += 22
    # UTC strip
    f_tl = font(SANS_B, 10)
    f_ti = font(SERIF, 11)
    band_h = 28
    d.rectangle([MX, y, W - MX, y + band_h], fill=LIGHT)
    colw = CW / len(TIMELINE)
    for i, (part, item) in enumerate(TIMELINE):
        cx = MX + i * colw + 6
        d.text((cx, y + 3), part, font=f_tl, fill=RED)
        lines = wrap(item, f_ti, colw - 12)
        draw_lines(d, lines[:2], cx, y + 16, f_ti, INK, 13)
    y += band_h + 6
    # ---- lead 1 banner
    L1H = 124
    art1 = (MX, y, MX + 300, y + L1H)
    scene(d, art1, LEADS[0]["kind"])
    d.rectangle(art1, outline=INK, width=1)
    badge(d, art1[0] + 5, art1[1] + 5, 1)
    tx = MX + 312
    tw = W - MX - 312
    f_chip2 = font(SANS_B, 10)
    sc = status_color(LEADS[0]["status"])
    d.text((tx, y + 2), f"{LEADS[0]['city']} · {LEADS[0]['field']} · ",
           font=f_chip2, fill=INK)
    off = f_chip2.getlength(f"{LEADS[0]['city']} · {LEADS[0]['field']} · ")
    d.text((tx + off, y + 2), LEADS[0]["status"], font=f_chip2, fill=sc)
    f_h1 = font(SERIF_B, 25)
    d.text((tx, y + 20), LEADS[0]["head"], font=f_h1, fill=INK)
    f_sub = font(SERIF, 12)
    y2 = draw_lines(d, wrap(LEADS[0]["sub"], f_sub, tw), tx, y + 52, f_sub,
                    INK, 15)
    f_why = font(SERIF_I, 11)
    y2 = draw_lines(d, wrap("Why it matters: " + LEADS[0]["why"], f_why, tw),
                    tx, y2 + 4, f_why, INK, 14)
    f_src = font(SANS, 10)
    d.text((tx, y + L1H - 14), f"Source: {LEADS[0]['source']}", font=f_src,
           fill=GREY)
    y += L1H + 4
    # ---- leads 2-3
    L23H = 148
    panel_w = (CW - 24) // 2
    for j, lead in enumerate(LEADS[1:]):
        px = MX + j * (panel_w + 24)
        art = (px, y, px + panel_w, y + 56)
        scene(d, art, lead["kind"])
        d.rectangle(art, outline=INK, width=1)
        badge(d, art[0] + 5, art[1] + 5, lead["num"])
        yy = y + 60
        sc = status_color(lead["status"])
        d.text((px, yy), f"{lead['city']} · {lead['field']} · ",
               font=f_chip2, fill=INK)
        off = f_chip2.getlength(f"{lead['city']} · {lead['field']} · ")
        d.text((px + off, yy), lead["status"], font=f_chip2, fill=sc)
        yy += 15
        f_h2 = font(SERIF_B, 18)
        d.text((px, yy), lead["head"], font=f_h2, fill=INK)
        yy += 22
        f_s2 = font(SERIF, 11)
        yy = draw_lines(d, wrap(lead["sub"], f_s2, panel_w), px, yy, f_s2,
                        INK, 13)
        yy = draw_lines(d, wrap("Why it matters: " + lead["why"], f_why,
                                panel_w), px, yy + 3, f_why, INK, 13)
        d.text((px, yy + 2), f"Source: {lead['source']}", font=f_src,
               fill=GREY)
    y += L23H + 4
    # ---- KPI strip
    f_kpi_n = font(SERIF_B, 28)
    f_kpi_c = font(SANS, 10)
    kpi_h = 46
    d.rectangle([MX, y, W - MX, y + kpi_h], fill=INK)
    cellw = CW / len(KPI)
    for i, (num, cap) in enumerate(KPI):
        cx = MX + i * cellw
        d.text((cx + 10, y + 4), num, font=f_kpi_n, fill=(255, 255, 255))
        draw_lines(d, wrap(cap, f_kpi_c, cellw - 20), cx + 10, y + 32,
                   f_kpi_c, (220, 220, 210), 11)
        if i:
            d.line([(cx, y + 6), (cx, y + kpi_h - 6)], fill=(90, 90, 90), width=1)
    y += kpi_h + 4
    # ---- small stories: 2 cols x 5 rows
    ROWH = 44
    col_w = (CW - 24) // 2
    f_sh = font(SERIF_B, 13)
    f_ss = font(SERIF, 11)
    f_meta = font(SANS, 10)
    for idx, s in enumerate(SMALL):
        col = idx % 2
        row = idx // 2
        sx = MX + col * (col_w + 24)
        sy = y + row * ROWH
        scene(d, (sx, sy + 1, sx + 42, sy + 43), s["kind"])
        d.rectangle([sx, sy + 1, sx + 42, sy + 43], outline=INK, width=1)
        tx2 = sx + 50
        tw2 = col_w - 50
        head = f"{s['num']}. {s['city']} — {s['head']}"
        assert f_sh.getlength(head) <= tw2, f"small head too wide: {head}"
        d.text((tx2, sy + 1), head, font=f_sh, fill=INK)
        sub = f"{s['sub']} ({s['source']})"
        assert f_ss.getlength(sub) <= tw2, f"small sub too wide: {sub}"
        d.text((tx2, sy + 17), sub, font=f_ss, fill=INK)
        sc = status_color(s["status"])
        d.text((tx2, sy + 31), s["status"], font=f_meta, fill=sc)
    y += 5 * ROWH + 4
    # ---- map + ALSO band
    f_sec = font(SANS_B, 11)
    d.text((MX, y), "WHERE IT HAPPENED — 13 PICTURED STORIES", font=f_sec,
           fill=RED)
    ax0 = MX + 340
    d.text((ax0, y), "ALSO ON FRIDAY — 22 MORE DATED STORIES", font=f_sec,
           fill=RED)
    y += 16
    band_top = y
    # map panel
    map_w, map_h = 310, 116
    d.rectangle([MX, band_top, MX + map_w, band_top + map_h],
                fill=(214, 230, 238))
    def mx(lon):
        return MX + (lon + 180) / 360.0 * map_w
    def my(lat):
        return band_top + (80 - lat) / 135.0 * map_h
    for poly in CONTINENTS:
        pts = [(mx(lon), my(lat)) for lon, lat in poly]
        d.polygon(pts, fill=(232, 222, 196), outline=(150, 140, 120))
    for num, lon, lat, label, dx, dy in MAP_PINS:
        px, py = mx(lon) + dx, my(lat) + dy
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        f_pin = font(SANS_B, 8)
        t = str(num)
        d.text((px - f_pin.getlength(t) / 2, py - 5), t, font=f_pin,
               fill=(255, 255, 255))
    f_leg = font(SANS, 9)
    d.text((MX, band_top + map_h + 4),
           "REPORTED as reported · OFFICIAL authority · CLAIM attributed",
           font=f_leg, fill=GREY)
    # ALSO list: 2 cols x 11 rows
    f_also = font(SERIF, 10)
    also_w = (W - MX - ax0 - 8) // 2
    for i, (num, text) in enumerate(ALSO):
        col = i % 2
        row = i // 2
        ax = ax0 + col * (also_w + 8)
        ay = band_top + row * 11.5
        line = f"{num}. {text}"
        assert f_also.getlength(line) <= also_w, f"ALSO too wide: {line}"
        d.text((ax, ay), line, font=f_also, fill=INK)
    y = band_top + 11 * 11.5 + 6
    # ---- DATE CHECK box
    f_dc_h = font(SANS_B, 11)
    f_dc = font(SERIF, 11)
    dc_lines = wrap("DATE CHECK — " + DATE_CHECK, f_dc, CW - 24)
    dc_h = 18 + len(dc_lines) * 13 + 6
    d.rectangle([MX, y, W - MX, y + dc_h], outline=RED, width=2)
    d.text((MX + 12, y + 5), "DATE CHECK", font=f_dc_h, fill=RED)
    draw_lines(d, dc_lines, MX + 12, y + 20, f_dc, INK, 13)
    y += dc_h + 6
    # ---- footer
    f_ft = font(SERIF, 11)
    d.text((MX, y), ("Every story above happened or was first reported on Friday "
                     "27 November 2026 (UTC). No speculation shown as fact. "
                     "Original vector art & map."),
           font=f_ft, fill=INK)
    y += 15
    f_ft2 = font(SANS, 10)
    d.text((MX, y), ("Sources: Reuters, AP, BBC, Al Jazeera, CNBC, Euronews, Yonhap, "
                     "AFP, Guardian, OilPrice, Japan Times, Kyiv Independent, "
                     "Bloomberg, CBC, Phys.org, France 24."),
           font=f_ft2, fill=GREY)
    y += 14
    print(f"final y = {y} (canvas {H}, slack {H - y})")
    assert y <= H - 4, f"OVERFLOW: final y {y} > {H}"
    return img


def main():
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    small = img.resize((300, 300), Image.LANCZOS)
    small.save(os.path.join(HERE, "entry-300.png"), "PNG")
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
