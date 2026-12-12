"""Gold coins for the history area, drawn here from simple shapes (no portraits, no foreign pictures).

Each symbol is a height map: a raised rim, a flat field and the symbol in relief. Light from the upper left
gives the embossed look of the sport and country coins. Writes site/img/hist/<name>.webp (112 x 112, RGBA).
Usage: python3 scripts/history_coins.py
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 1024                     # drawing size, scaled down at the end
C = S / 2
OUT = os.path.join(os.path.dirname(__file__), "..", "site", "img", "hist")


def canvas():
    return Image.new("L", (S, S), 0)


def ellipse_ring(d, cx, cy, rx, ry, ang, w):
    """Outline of a rotated ellipse as a polyline of width w."""
    pts = []
    for i in range(361):
        t = math.radians(i)
        x, y = rx * math.cos(t), ry * math.sin(t)
        a = math.radians(ang)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    d.line(pts, fill=255, width=w, joint="curve")


def physics():
    im = canvas(); d = ImageDraw.Draw(im)
    for ang in (0, 60, 120):
        ellipse_ring(d, C, C, 310, 115, ang, 38)
    d.ellipse((C - 78, C - 78, C + 78, C + 78), fill=255)
    for ang, t in ((0, 35), (60, 160), (120, 280)):   # electrons on the orbits
        a, tt = math.radians(ang), math.radians(t)
        x, y = 300 * math.cos(tt), 110 * math.sin(tt)
        ex, ey = C + x * math.cos(a) - y * math.sin(a), C + x * math.sin(a) + y * math.cos(a)
        d.ellipse((ex - 40, ey - 40, ex + 40, ey + 40), fill=255)
    return im


def mathematics():
    """Compass (dividers) drawing an arc, with a small triangle."""
    im = canvas(); d = ImageDraw.Draw(im)
    top = (C, 210)
    d.ellipse((C - 42, 150, C + 42, 234), fill=255)                  # hinge
    d.rectangle((C - 14, 110, C + 14, 160), fill=255)                # handle
    l, r = (C - 190, 760), (C + 190, 760)
    d.line([top, l], fill=255, width=58)
    d.line([top, r], fill=255, width=58)
    d.polygon([(l[0] - 12, l[1] - 30), (l[0] + 22, l[1] - 18), (l[0] - 4, l[1] + 40)], fill=255)   # needle
    d.polygon([(r[0] - 22, r[1] - 18), (r[0] + 12, r[1] - 30), (r[0] + 4, r[1] + 40)], fill=255)   # lead
    d.arc((C - 300, 520, C + 300, 900), 200, 340, fill=255, width=28)                              # drawn arc
    d.line([(C - 120, 520), (C + 120, 520)], fill=255, width=34)                                    # cross bar
    return im


def painting():
    """Palette with paint dabs and a brush."""
    im = canvas(); d = ImageDraw.Draw(im)
    d.ellipse((C - 330, C - 230, C + 300, C + 250), fill=255)
    d.ellipse((C + 60, C + 40, C + 190, C + 170), fill=0)            # thumb hole
    d.ellipse((C + 140, C + 120, C + 380, C + 330), fill=0)          # notch
    dabs = canvas(); dd = ImageDraw.Draw(dabs)
    for x, y in ((-200, -60), (-110, -150), (10, -170), (120, -110), (-210, 80)):
        dd.ellipse((C + x - 46, C + y - 40, C + x + 46, C + y + 40), fill=255)
    brush = canvas(); bd = ImageDraw.Draw(brush)
    a, b = (C - 40, C + 120), (C + 300, C - 300)
    bd.line([a, b], fill=255, width=46)
    bd.polygon([(a[0] - 40, a[1] + 10), (a[0] + 6, a[1] - 34), (a[0] - 130, a[1] + 150)], fill=255)  # bristles
    return im, dabs, brush


def breadth():
    """Universal minds: laurel wreath around a quill."""
    im = canvas(); d = ImageDraw.Draw(im)
    R = 320
    def leaf(x, y, ang, L=92, W=34):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for k in range(0, 21):
            t = k / 20; w = W * math.sin(math.pi * t)
            pts.append((x + ca * L * t - sa * w, y + sa * L * t + ca * w))
        for k in range(20, -1, -1):
            t = k / 20; w = W * math.sin(math.pi * t)
            pts.append((x + ca * L * t + sa * w, y + sa * L * t - ca * w))
        d.polygon(pts, fill=255)
    for side in (-1, 1):
        pts = [(C + side * R * math.sin(math.radians(t)), C + R * math.cos(math.radians(t))) for t in range(25, 150)]
        d.line(pts, fill=255, width=24, joint="curve")
        for _i, t in enumerate(range(35, 150, 19)):
            tt = math.radians(t)
            x, y = C + side * R * math.sin(tt), C + R * math.cos(tt)
            tang = math.atan2(-R * math.sin(tt), side * R * math.cos(tt))   # direction of growth (upwards)
            leaf(x, y, tang + 0.75 * side)
            leaf(x, y, tang - 0.75 * side)
        top = math.radians(150)
        leaf(C + side * R * math.sin(top), C + R * math.cos(top), math.atan2(-math.sin(top), side * math.cos(top)))
    quill = canvas(); q = ImageDraw.Draw(quill)
    tip, end = (C - 120, C + 230), (C + 150, C - 260)
    vx, vy = end[0] - tip[0], end[1] - tip[1]; n = math.hypot(vx, vy); ux, uy = vx / n, vy / n; px, py = -uy, ux
    vane = []
    for k in range(0, 101, 4):
        s = k / 100
        w = 130 * math.sin(math.pi * min(1, s * 1.15)) ** 0.8 if s > 0.25 else 0
        vane.append((tip[0] + vx * s + px * w * 0.8, tip[1] + vy * s + py * w * 0.8))
    for k in range(100, -1, -4):
        s = k / 100
        w = 130 * math.sin(math.pi * min(1, s * 1.15)) ** 0.8 if s > 0.25 else 0
        vane.append((tip[0] + vx * s - px * w * 0.55, tip[1] + vy * s - py * w * 0.55))
    q.polygon(vane, fill=255)
    q.line([tip, end], fill=255, width=24)
    return im, quill


def history():
    """Area coin: hourglass between two columns."""
    im = canvas(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((C - 200, 190, C + 200, 240), 20, fill=255)
    d.rounded_rectangle((C - 200, 784, C + 200, 834), 20, fill=255)
    d.polygon([(C - 160, 240), (C + 160, 240), (C + 18, 505), (C - 18, 505)], fill=255)
    d.polygon([(C - 18, 519), (C + 18, 519), (C + 160, 784), (C - 160, 784)], fill=255)
    hole = canvas(); h = ImageDraw.Draw(hole)                       # glass inside, sand left in relief
    h.polygon([(C - 120, 262), (C + 120, 262), (C + 10, 490), (C - 10, 490)], fill=255)
    h.polygon([(C - 10, 534), (C + 10, 534), (C + 120, 762), (C - 120, 762)], fill=255)
    sand = canvas(); s = ImageDraw.Draw(sand)
    s.polygon([(C - 62, 380), (C + 62, 380), (C + 10, 490), (C - 10, 490)], fill=255)
    s.polygon([(C - 120, 762), (C + 120, 762), (C + 30, 650), (C - 30, 650)], fill=255)
    s.line([(C, 490), (C, 650)], fill=255, width=8)
    for x in (C - 290, C + 290):                                    # columns with fluting
        d.rectangle((x - 46, 300, x + 46, 760), fill=255)
        d.rectangle((x - 66, 270, x + 66, 304), fill=255)
        d.rectangle((x - 66, 756, x + 66, 790), fill=255)
        for k in (-24, 0, 24):
            hole_d = ImageDraw.Draw(hole); hole_d.line([(x + k, 320), (x + k, 740)], fill=255, width=9)
    return im, hole, sand


def blur(m, r):
    return np.asarray(m.filter(ImageFilter.GaussianBlur(r)), dtype=float) / 255


def coin(layers):
    """layers: list of (mask image, height, blur radius). Returns RGBA image S x S."""
    y, x = np.mgrid[0:S, 0:S]
    r = np.hypot(x - C + .5, y - C + .5) / (S / 2)
    disc = np.clip((0.985 - r) * S / 2, 0, 1)
    rim = np.clip(1 - np.abs(r - 0.93) / 0.055, 0, 1) ** 0.6 * 1.0          # raised rim
    edge = np.clip((r - 0.865) / 0.02, 0, 1) * np.clip((0.995 - r) / 0.02, 0, 1)
    h = 0.55 * rim * edge + 0.06 * (1 - r ** 2)                            # field slightly domed
    inner = (r < 0.86).astype(float)
    for m, ht, br in layers:
        h += ht * blur(m, br) * inner
    gy, gx = np.gradient(h * 110)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    nx, ny = -gx * nz, -gy * nz
    L = np.array([-0.5, -0.6, 0.62]); L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hv = L + np.array([0, 0, 1]); Hv /= np.linalg.norm(Hv)
    spec = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** 40
    occ = 0
    for m, ht, br in layers:
        if ht > 0:
            occ += np.clip(blur(m, br * 3) - blur(m, br * 0.6), 0, 1) * inner
    g = 0.18 + 0.85 * lam - 0.14 * r ** 3 - 0.35 * occ                                  # tone 0..1
    lo, mid, hi = np.array([92, 60, 18]), np.array([206, 156, 72]), np.array([255, 232, 160])
    g3 = g[..., None]
    col = np.where(g3 < 0.6, lo + (mid - lo) * (g3 / 0.6), mid + (hi - mid) * ((g3 - 0.6) / 0.4))
    col = col + 255 * 0.45 * spec[..., None]
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, disc * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main():
    os.makedirs(OUT, exist_ok=True)
    pi, dabs, brush = painting()
    wreath, quill = breadth()
    hg, hole, sand = history()
    coins = {
        "physics": [(physics(), 0.16, 7)],
        "mathematics": [(mathematics(), 0.16, 7)],
        "painting": [(pi, 0.11, 9), (dabs, 0.06, 6), (brush, 0.12, 6)],
        "breadth": [(wreath, 0.13, 7), (quill, 0.15, 7)],
        "history": [(hg, 0.15, 7), (hole, -0.08, 5), (sand, 0.05, 5)],
    }
    for name, layers in coins.items():
        im = coin(layers).resize((112, 112), Image.LANCZOS)
        im.save(os.path.join(OUT, name + ".webp"), "WEBP", quality=88, method=6)
    print("coins written:", ", ".join(coins))


if __name__ == "__main__":
    main()
