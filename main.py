#!/usr/bin/env python3
"""Wordless Standoff: a robot vacuum duels one stubborn sock at high noon.

Draws one wordless visual-comedy picture with Pillow only and writes it to
/output/entry.png (falling back to ./output/entry.png when /output is not
writable, e.g. a local preview run). No text is drawn anywhere in the image.
"""
import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SS = 2                 # supersample factor, downscaled for clean edges
W = H = 1024
rng = random.Random(3859)

INK = (58, 38, 30)         # warm dark-brown outline, never pure black
CREAM = (250, 238, 214)


def sc(points):
    return [(x * SS, y * SS) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SS, H * SS), CREAM)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(box(*b), fill=fill, outline=outline, width=width * SS)

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon(sc(pts), fill=fill)
        if outline:
            self.d.line(sc(pts + [pts[0]]), fill=outline, width=width * SS,
                        joint="curve")

    def line(self, pts, fill=INK, width=4):
        self.d.line(sc(pts), fill=fill, width=width * SS, joint="curve")
        for x, y in (pts[0], pts[-1]):          # round caps
            self.circle(x, y, width / 2, fill=fill)

    def arc(self, b, start, end, fill=INK, width=4):
        self.d.arc(box(*b), start, end, fill=fill, width=width * SS)

    def rrect(self, b, radius, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(box(*b), radius * SS, fill=fill,
                                 outline=outline, width=width * SS)


def vertical_gradient(c, top, bottom, y0=0, y1=H):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        c.d.line([(0, y * SS), (W * SS, y * SS)], fill=col, width=SS)


def blurred_background(c):
    """Sofa, lamp and plant silhouettes, blurred so the duel owns focus."""
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # sofa back + arms, muted sage
    d.rounded_rectangle(box(120, 470, 920, 700), 60 * SS, fill=(140, 152, 128, 255))
    d.rounded_rectangle(box(90, 540, 230, 720), 50 * SS, fill=(124, 138, 112, 255))
    d.rounded_rectangle(box(800, 540, 940, 720), 50 * SS, fill=(124, 138, 112, 255))
    for x in (300, 520, 720):                    # cushion seams
        d.line(sc([(x, 500), (x, 680)]), fill=(112, 126, 100, 255), width=6 * SS)
    # floor lamp, right rear
    d.line(sc([(955, 300), (955, 700)]), fill=(110, 84, 62, 255), width=8 * SS)
    d.polygon(sc([(905, 300), (1005, 300), (985, 210), (925, 210)]),
              fill=(238, 205, 150, 255))
    # houseplant, left rear
    d.polygon(sc([(40, 700), (120, 700), (108, 610), (52, 610)]),
              fill=(176, 96, 66, 255))
    for ang in (-70, -40, -12, 18, 48):
        ex = 80 + 120 * math.cos(math.radians(ang - 90))
        ey = 610 + 150 * math.sin(math.radians(ang - 90))
        d.line(sc([(80, 615), (ex, ey)]), fill=(96, 130, 84, 255), width=13 * SS)
        d.ellipse(box(ex - 26, ey - 16, ex + 26, ey + 16), fill=(110, 146, 94, 255))
    # picture frame with a plain sun disc (no text, no letters)
    d.rounded_rectangle(box(430, 90, 640, 260), 10 * SS, fill=(146, 104, 72, 255))
    d.rounded_rectangle(box(448, 108, 622, 242), 6 * SS, fill=(246, 226, 188, 255))
    d.ellipse(box(500, 130, 570, 200), fill=(232, 158, 74, 255))
    d.polygon(sc([(448, 242), (530, 180), (622, 242)]), fill=(168, 140, 104, 255))
    layer = layer.filter(ImageFilter.GaussianBlur(7 * SS))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), layer).convert("RGB"),
                (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def room(c):
    vertical_gradient(c, (252, 231, 196), (240, 205, 160), 0, 700)
    # noon window light shaft falling across the rug
    shaft = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shaft)
    sd.polygon(sc([(180, 0), (560, 0), (900, 1024), (430, 1024)]),
               fill=(255, 226, 150, 92))
    sd.polygon(sc([(620, 0), (760, 0), (1024, 760), (1024, 1024), (980, 1024)]),
               fill=(255, 232, 170, 60))
    shaft = shaft.filter(ImageFilter.GaussianBlur(18 * SS))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), shaft).convert("RGB"),
                (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    blurred_background(c)
    # wooden floor with plank grain
    c.poly([(0, 690), (W, 690), (W, H), (0, H)], fill=(196, 146, 96))
    for i in range(9):
        y = 706 + i * 38
        c.line([(0, y), (W, y)], fill=(168, 118, 74), width=3)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(700, H)
        ln = rng.uniform(24, 90)
        c.line([(x, y), (x + ln, y + rng.uniform(-2, 2))],
               fill=(rng.randint(150, 185), rng.randint(104, 132), 70), width=2)
    c.line([(0, 690), (W, 690)], fill=(150, 104, 66), width=6)


def rug(c):
    """The duelling street: a patterned terracotta rug in perspective."""
    outer = [(120, 700), (904, 700), (1006, 1006), (18, 1006)]
    c.poly(outer, fill=(178, 84, 60), outline=(122, 52, 38), width=7)
    inner = [(168, 732), (856, 732), (934, 972), (90, 972)]
    c.poly(inner, fill=(196, 102, 70), outline=(240, 198, 140), width=5)
    # diamond pattern rows, shrinking with perspective
    for row, y in enumerate((782, 842, 908)):
        size = 20 + row * 7
        span = 700 + row * 60
        for i in range(7):
            x = 512 + (i - 3) * span / 6
            c.poly([(x, y - size), (x + size, y), (x, y + size), (x - size, y)],
                   fill=(226, 160, 104), outline=(150, 72, 48), width=3)
            c.circle(x, y, size * 0.28, fill=(122, 52, 38))
    # worn centre line down the "street" between the duellists
    for y in range(748, 970, 46):
        c.line([(512, y), (512, y + 24)], fill=(244, 210, 156, 170), width=7)
    # carpet fibres: thousands of tiny strokes for real surface detail
    mask = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(mask).polygon(sc(inner), fill=255)
    fibres = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fibres)
    for _ in range(5200):
        x, y = rng.uniform(60, 964), rng.uniform(726, 980)
        tone = rng.choice([(214, 122, 82), (168, 78, 54), (232, 150, 104),
                           (150, 66, 46)])
        fd.line(sc([(x, y), (x + rng.uniform(-5, 5), y - rng.uniform(3, 8))]),
                fill=tone + (150,), width=SS)
    fibres.putalpha(Image.composite(fibres.getchannel("A"),
                                    Image.new("L", fibres.size, 0), mask))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), fibres).convert("RGB"),
                (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def long_shadow(c, pts, alpha=88):
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(sc(pts), fill=(70, 36, 26, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(10 * SS))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), layer).convert("RGB"),
                (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def dust_puff(c, cx, cy, r, alpha=150):
    for dx, dy, rr in ((0, 0, r), (-r * .7, r * .25, r * .65),
                       (r * .7, r * .2, r * .7), (0, -r * .45, r * .6)):
        c.circle(cx + dx, cy + dy, rr, fill=(238, 220, 196, alpha))
        c.arc((cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr),
              200, 340, fill=(196, 168, 138, alpha), width=3)


def vacuum(c):
    """Big round robot vacuum, left: narrowed sensor eyes, bristle-arm
    raised and hovering like a gunslinger's hand over its holster wheel."""
    long_shadow(c, [(120, 812), (470, 812), (700, 902), (330, 902)])
    cx, cy = 282, 612
    # lower bumper + main disc body (3/4 view, flat like a real robot vacuum)
    c.ellipse((cx - 252, cy - 84, cx + 252, cy + 212), fill=(38, 52, 58),
              outline=INK, width=8)
    c.ellipse((cx - 252, cy - 168, cx + 252, cy + 148), fill=(52, 92, 102),
              outline=INK, width=8)
    # glossy top plate with concentric rings
    c.ellipse((cx - 210, cy - 156, cx + 210, cy + 92), fill=(84, 138, 148),
              outline=(34, 66, 74), width=5)
    c.ellipse((cx - 160, cy - 128, cx + 160, cy + 54), fill=(104, 162, 170),
              outline=(62, 110, 120), width=4)
    c.arc((cx - 198, cy - 150, cx + 120, cy + 34), 150, 262,
          fill=(214, 240, 240, 210), width=13)          # noon highlight sweep
    # lidar turret, tilted toward the sock
    c.ellipse((cx - 100, cy - 216, cx + 40, cy - 134), fill=(44, 74, 84),
              outline=INK, width=7)
    c.ellipse((cx - 86, cy - 206, cx + 26, cy - 150), fill=(70, 116, 128),
              outline=(34, 66, 74), width=4)
    c.circle(cx + 2, cy - 178, 15, fill=(255, 176, 84), outline=INK, width=4)
    c.circle(cx - 3, cy - 183, 5, fill=(255, 246, 220))
    # dustbin seam + buttons + speckled shell texture
    c.arc((cx - 220, cy - 60, cx + 220, cy + 150), 18, 162,
          fill=(30, 48, 54), width=5)
    for bx in (-150, -108):
        c.circle(cx + bx, cy - 96, 13, fill=(240, 198, 120), outline=INK, width=4)
    for _ in range(420):
        ang, rad = rng.uniform(0, 6.283), math.sqrt(rng.random())
        x, y = cx + 232 * rad * math.cos(ang), cy - 24 + 158 * rad * math.sin(ang)
        c.circle(x, y, rng.uniform(1.2, 2.6),
                 fill=(rng.randint(70, 140), rng.randint(130, 185),
                       rng.randint(140, 190), 120))
    # --- face: narrowed eyes glaring right, gritted grille mouth ---
    for ex in (cx + 62, cx + 158):
        c.ellipse((ex - 40, cy - 34, ex + 40, cy + 30), fill=(252, 250, 240),
                  outline=INK, width=6)
        c.circle(ex + 20, cy - 2, 15, fill=(40, 30, 26))       # pupil locked right
        c.circle(ex + 25, cy - 8, 5, fill=(255, 255, 255))
        c.poly([(ex - 44, cy - 40), (ex + 44, cy - 40), (ex + 44, cy - 16),
                (ex - 44, cy + 2)], fill=(52, 92, 102))        # heavy lid, squint
        c.line([(ex - 46, cy - 38), (ex + 46, cy - 14)], fill=INK, width=10)
    c.line([(cx + 16, cy - 74), (cx + 104, cy - 46)], fill=INK, width=13)  # brows
    c.line([(cx + 116, cy - 46), (cx + 206, cy - 74)], fill=INK, width=13)
    # gritted teeth grille
    c.rrect((cx + 62, cy + 58, cx + 196, cy + 104), 16, fill=(246, 240, 224),
            outline=INK, width=6)
    for i in range(1, 5):
        x = cx + 62 + i * 27
        c.line([(x, cy + 60), (x, cy + 102)], fill=INK, width=4)
    c.line([(cx + 64, cy + 81), (cx + 194, cy + 81)], fill=INK, width=4)
    # sweat bead of effort on the shell
    c.poly([(cx - 196, cy - 128), (cx - 178, cy - 92), (cx - 214, cy - 92)],
           fill=(150, 205, 235), outline=(70, 130, 170), width=4)
    c.circle(cx - 196, cy - 96, 17, fill=(150, 205, 235),
             outline=(70, 130, 170), width=4)
    # holster wheel the bristle hand hovers over
    c.circle(cx + 196, cy + 176, 42, fill=(30, 40, 46), outline=INK, width=7)
    c.circle(cx + 196, cy + 176, 18, fill=(150, 160, 164), outline=INK, width=4)
    c.circle(cx - 168, cy + 182, 38, fill=(30, 40, 46), outline=INK, width=7)
    c.circle(cx - 168, cy + 182, 16, fill=(150, 160, 164), outline=INK, width=4)
    # --- raised bristle-arm: elbow cocked, fingers splayed, hovering ---
    shoulder, elbow, wrist = (cx + 226, cy + 66), (cx + 302, cy - 6), (cx + 318, cy - 118)
    c.line([shoulder, elbow], fill=(38, 52, 58), width=34)
    c.line([shoulder, elbow], fill=(84, 138, 148), width=20)
    c.line([elbow, wrist], fill=(38, 52, 58), width=30)
    c.line([elbow, wrist], fill=(84, 138, 148), width=17)
    c.circle(*elbow, 21, fill=(240, 198, 120), outline=INK, width=5)
    c.circle(*shoulder, 24, fill=(240, 198, 120), outline=INK, width=5)
    # bristle fingers, twitching over the holster
    for i, ang in enumerate((-108, -76, -44, -14, 18)):
        ln = 74 - abs(i - 2) * 8
        ex = wrist[0] + ln * math.cos(math.radians(ang))
        ey = wrist[1] + ln * math.sin(math.radians(ang))
        mx = wrist[0] + ln * .55 * math.cos(math.radians(ang - 9))
        my = wrist[1] + ln * .55 * math.sin(math.radians(ang - 9))
        c.line([wrist, (mx, my), (ex, ey)], fill=(196, 140, 62), width=13)
        c.line([wrist, (mx, my), (ex, ey)], fill=(246, 206, 130), width=7)
    c.circle(*wrist, 24, fill=(240, 198, 120), outline=INK, width=6)
    for dx, dy in ((-34, -88), (6, -104), (44, -84)):   # twitch motion ticks
        c.line([(wrist[0] + dx, wrist[1] + dy),
                (wrist[0] + dx * 1.35, wrist[1] + dy - 22)], fill=INK, width=6)
    # spinning side brush underneath, kicking up dust
    hub = (cx - 206, cy + 206)
    for ang in range(0, 360, 36):
        ex = hub[0] + 58 * math.cos(math.radians(ang))
        ey = hub[1] + 26 * math.sin(math.radians(ang))
        c.line([hub, (ex, ey)], fill=(246, 206, 130), width=8)
    c.circle(*hub, 15, fill=(240, 198, 120), outline=INK, width=4)
    dust_puff(c, 66, 846, 40)
    dust_puff(c, 150, 876, 30, 120)


def sock_shape():
    """Upright sock silhouette: tall leg, heel jaw, toe bent like a boot
    planted toward the vacuum."""
    return [
        (758, 292), (850, 292), (868, 308), (872, 430), (878, 580),
        (904, 668), (912, 756), (884, 812), (760, 820), (656, 814),
        (606, 786), (592, 736), (612, 696), (668, 678), (730, 672),
        (736, 580), (738, 430), (740, 308),
    ]


def sock(c):
    long_shadow(c, [(640, 820), (908, 820), (986, 906), (712, 906)])
    pts = sock_shape()
    mask = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(mask).polygon(sc(pts), fill=255)
    body = Image.new("RGBA", (W * SS, H * SS), (246, 222, 172, 255))
    bd = ImageDraw.Draw(body)
    # knitted chevron rows over the whole sock
    for y in range(300, 830, 17):
        tone = (232, 202, 148, 255) if (y // 17) % 2 else (250, 232, 192, 255)
        for x in range(610, 930, 22):
            bd.line(sc([(x, y), (x + 11, y + 8), (x + 22, y)]), fill=tone,
                    width=4 * SS)
    # bold red stripes down the leg
    for y in (452, 512, 572):
        bd.rectangle(box(610, y, 930, y + 30), fill=(198, 64, 54, 255))
        bd.rectangle(box(610, y + 30, 930, y + 38), fill=(250, 240, 220, 255))
    # ribbed cuff at the top
    bd.rectangle(box(610, 292, 930, 392), fill=(198, 64, 54, 255))
    for x in range(626, 920, 24):
        bd.line(sc([(x, 296), (x, 388)]), fill=(162, 44, 40, 255), width=7 * SS)
    bd.rectangle(box(610, 376, 930, 392), fill=(250, 240, 220, 255))
    # red toe cap + heel patch
    bd.ellipse(box(566, 666, 706, 840), fill=(198, 64, 54, 255))
    bd.ellipse(box(836, 650, 940, 826), fill=(222, 120, 84, 255))
    # patched knee with a dashed stitch border (stubborn, much-repaired;
    # dashes only, never letter-like marks in a wordless picture)
    bd.rounded_rectangle(box(792, 596, 862, 662), 10 * SS, fill=(120, 152, 132, 255))
    for x in range(800, 852, 14):
        bd.line(sc([(x, 604), (x + 8, 604)]), fill=(250, 240, 220, 255), width=3 * SS)
        bd.line(sc([(x, 654), (x + 8, 654)]), fill=(250, 240, 220, 255), width=3 * SS)
    for y in range(612, 648, 14):
        bd.line(sc([(800, y), (800, y + 8)]), fill=(250, 240, 220, 255), width=3 * SS)
        bd.line(sc([(854, y), (854, y + 8)]), fill=(250, 240, 220, 255), width=3 * SS)
    body.putalpha(mask)
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), body).convert("RGB"),
                (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.poly(pts, outline=INK, width=8)
    # cuff rim + heel "jaw" crease, set in a challenging line
    c.line([(752, 292), (856, 292)], fill=INK, width=9)
    c.arc((716, 618, 902, 812), 96, 196, fill=(150, 92, 58), width=6)
    c.line([(632, 702), (706, 682)], fill=(150, 44, 40), width=6)  # toe-cap seam
    # --- face on the leg: eyes locked left, jaw set, refusing to move ---
    for ex in (772, 840):
        c.ellipse((ex - 30, 404, ex + 30, 464), fill=(252, 250, 240),
                  outline=INK, width=6)
        c.circle(ex - 15, 436, 12, fill=(40, 30, 26))       # pupil locked left
        c.circle(ex - 19, 430, 4, fill=(255, 255, 255))
    c.line([(736, 392), (800, 416)], fill=INK, width=12)     # furrowed brows
    c.line([(876, 392), (812, 416)], fill=INK, width=12)
    c.line([(776, 490), (838, 490)], fill=INK, width=9)      # flat, set mouth
    c.line([(776, 490), (766, 502)], fill=INK, width=7)      # corners dug in,
    c.line([(838, 490), (848, 502)], fill=INK, width=7)      # never a smile
    c.circle(748, 472, 15, fill=(240, 150, 120, 130))        # strained cheeks
    c.circle(866, 472, 15, fill=(240, 150, 120, 130))
    # sweat bead flying off the cuff: holding ground is hard work
    c.poly([(706, 330), (724, 364), (688, 364)], fill=(150, 205, 235),
           outline=(70, 130, 170), width=4)
    c.circle(706, 368, 16, fill=(150, 205, 235), outline=(70, 130, 170), width=4)
    # little arms: left fist raised toward the vacuum, right akimbo
    c.line([(742, 548), (684, 580)], fill=INK, width=26)
    c.line([(742, 548), (684, 580)], fill=(246, 222, 172), width=16)
    c.circle(672, 586, 27, fill=(246, 222, 172), outline=INK, width=6)
    for dx in (-14, 0, 14):
        c.arc((672 + dx - 10, 566, 672 + dx + 10, 590), 180, 360, fill=INK, width=4)
    c.line([(874, 548), (934, 600), (892, 652)], fill=INK, width=26)
    c.line([(874, 548), (934, 600), (892, 652)], fill=(246, 222, 172), width=16)
    c.circle(888, 656, 24, fill=(246, 222, 172), outline=INK, width=6)
    # planted toe: tapping arcs + kicked-up dust, ground held
    for r in (34, 56):
        c.arc((588 - r, 716 - r // 2, 588 + r, 716 + r), 110, 215, fill=INK, width=6)
    dust_puff(c, 618, 842, 34)
    dust_puff(c, 900, 846, 28, 120)
    # lint balls clinging to the leg
    for x, y in ((756, 640), (852, 430), (766, 356)):
        c.circle(x, y, 9, fill=(252, 246, 232, 220), outline=(196, 172, 140), width=3)


def referee(c):
    """Small dust-bunny referee between them, both hands up: hold it."""
    cx, cy = 522, 756
    long_shadow(c, [(466, 842), (584, 842), (634, 894), (514, 894)], alpha=70)
    # raised arms first, palms out toward each duellist
    c.line([(cx - 34, cy + 6), (cx - 84, cy - 58)], fill=(120, 112, 104), width=17)
    c.line([(cx + 34, cy + 6), (cx + 84, cy - 58)], fill=(120, 112, 104), width=17)
    for hx in (cx - 92, cx + 92):
        c.circle(hx, cy - 66, 19, fill=(168, 158, 146), outline=INK, width=5)
        for dx in (-11, 0, 11):
            c.line([(hx + dx, cy - 80), (hx + dx * 1.3, cy - 100)], fill=INK, width=5)
    # fluffy body: cluster of grey puffs with stray hairs
    for dx, dy, r in ((0, 0, 56), (-40, 22, 38), (40, 22, 38), (-26, -34, 36),
                      (26, -34, 36), (0, 40, 42)):
        c.circle(cx + dx, cy + dy, r, fill=(176, 166, 154), outline=(110, 100, 90),
                 width=4)
    for _ in range(90):
        ang = rng.uniform(0, 6.283)
        x0, y0 = cx + 52 * math.cos(ang), cy + 52 * math.sin(ang)
        c.line([(x0, y0), (x0 + 13 * math.cos(ang), y0 + 13 * math.sin(ang))],
               fill=(140, 130, 118), width=3)
    # long ears, one flopped in panic
    c.ellipse((cx - 58, cy - 152, cx - 22, cy - 58), fill=(176, 166, 154),
              outline=INK, width=5)
    c.ellipse((cx - 48, cy - 138, cx - 32, cy - 74), fill=(240, 190, 190))
    c.ellipse((cx + 18, cy - 128, cx + 96, cy - 78), fill=(176, 166, 154),
              outline=INK, width=5)
    c.ellipse((cx + 34, cy - 116, cx + 82, cy - 88), fill=(240, 190, 190))
    # referee cap with stripes (no letters, wordless)
    c.arc((cx - 46, cy - 104, cx + 46, cy - 28), 180, 360, fill=INK, width=30)
    for dx in (-28, 0, 28):
        c.line([(cx + dx, cy - 96), (cx + dx, cy - 66)], fill=(250, 246, 236), width=9)
    c.ellipse((cx - 58, cy - 74, cx + 58, cy - 50), fill=(44, 40, 40),
              outline=INK, width=4)
    # worried face glancing between the two, whistle at the mouth
    for ex in (cx - 20, cx + 20):
        c.ellipse((ex - 13, cy - 40, ex + 13, cy - 12), fill=(252, 250, 240),
                  outline=INK, width=4)
        c.circle(ex - 4, cy - 26, 6, fill=(40, 30, 26))
    c.line([(cx - 34, cy - 52), (cx - 8, cy - 44)], fill=INK, width=6)
    c.line([(cx + 34, cy - 52), (cx + 8, cy - 44)], fill=INK, width=6)
    c.circle(cx, cy + 8, 11, fill=(120, 60, 50), outline=INK, width=4)   # O mouth
    c.rrect((cx + 8, cy + 2, cx + 40, cy + 20), 7, fill=(210, 214, 218),
            outline=INK, width=4)                                        # whistle
    c.circle(cx + 30, cy + 11, 5, fill=(90, 96, 102))
    c.line([(cx - 30, cy - 48), (cx + 12, cy + 4)], fill=(150, 60, 54), width=4)
    # little feet braced apart
    c.ellipse((cx - 62, cy + 66, cx - 8, cy + 92), fill=(150, 140, 128),
              outline=INK, width=5)
    c.ellipse((cx + 8, cy + 66, cx + 62, cy + 92), fill=(150, 140, 128),
              outline=INK, width=5)


def tumbleweed(c, cx=580, cy=916, r=50):
    """A mini tumbleweed of hair and dust crossing between the duellists."""
    for dx in (-164, -114, -68):                     # motion trail
        c.arc((cx + dx - 28, cy - 34, cx + dx + 28, cy + 34), 100, 260,
              fill=(120, 78, 50, 190), width=6)
    for _ in range(64):
        a1, a2 = rng.uniform(0, 6.283), rng.uniform(0, 6.283)
        p1 = (cx + r * math.cos(a1), cy + r * .82 * math.sin(a1))
        p2 = (cx + r * math.cos(a2), cy + r * .82 * math.sin(a2))
        mid = ((p1[0] + p2[0]) / 2 + rng.uniform(-14, 14),
               (p1[1] + p2[1]) / 2 + rng.uniform(-14, 14))
        c.line([p1, mid, p2],
               fill=rng.choice([(112, 76, 44), (150, 108, 64), (92, 62, 38)]),
               width=5)
    c.arc((cx - r, cy - r * .82, cx + r, cy + r * .82), 0, 360,
          fill=(92, 62, 38), width=6)


def atmosphere(c):
    # dust motes drifting in the noon shaft
    for _ in range(240):
        x, y = rng.uniform(120, 980), rng.uniform(40, 900)
        c.circle(x, y, rng.uniform(1.4, 3.4), fill=(255, 240, 200, rng.randint(70, 170)))
    # tension ticks in the charged gap between the faces
    for x, y, ang in ((512, 430, -30), (548, 470, 0), (512, 512, 30)):
        ex = x + 34 * math.cos(math.radians(ang))
        ey = y + 34 * math.sin(math.radians(ang))
        c.line([(x, y), (ex, ey)], fill=INK, width=7)


def grain(img):
    """Fine photographic grain so flat fills carry real surface detail."""
    # Gentle grain only: stronger noise blew the PNG past the 1 MiB gate.
    noise = Image.effect_noise((W, H), 11).convert("L")
    overlay = Image.merge("RGBA", (noise, noise, noise,
                                   Image.new("L", (W, H), 13)))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def draw():
    c = Canvas()
    room(c)
    rug(c)
    vacuum(c)
    sock(c)
    referee(c)
    tumbleweed(c)
    atmosphere(c)
    img = c.img.resize((W, H), Image.LANCZOS)
    img = grain(img)
    # Palette-quantise to 256 colours: keeps every drawn detail and the
    # grain, while landing the PNG well inside the 1 MiB gate (the raw
    # true-colour render with carpet fibres and knit rows exceeds it).
    return img.quantize(colors=256, method=Image.Quantize.MEDIANCUT)


def main():
    img = draw()
    candidates = [Path("/output/entry.png"), Path("output/entry.png")]
    for out in candidates:
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            img.save(out, "PNG", optimize=True)
            print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.png anywhere")


if __name__ == "__main__":
    main()
