"""AllTimePeak.com /games/ header pictures: takes the books header (mountain range with open-book constellation, Google Flow
13 Dec 2026), removes the book constellation (OpenCV inpainting) and draws a constellation of a plain direction cross in its
place: a symmetric plus, arm width to full span 1 : φ² (golden ratio), 12 corner stars and one centre star. No game figure,
no logo. Writes site/img/games-1400.webp, games-2400.webp, games-m.webp.
Usage: python3 scripts/games_header.py   (needs opencv-python-headless, numpy, Pillow)"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter

PHI = (1 + 5 ** .5) / 2
# per picture: book constellations as boxes (x0, y0, x1, y1) in pixels, measured on the books pictures of 13 Dec 2026
BOXES = {"1400": [(70, 105, 305, 275)], "2400": [(120, 180, 523, 471)], "m": [(120, 195, 510, 465), (1215, 240, 1480, 420)]}

SHIFT = {"1400": [(250, 0)], "2400": [(430, 0)], "m": [(420, 0), (0, -205)]}   # where the empty sky is taken from


def gold_mask(a, box):
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1].astype(int)
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    m = ((r > 95) & (r - b > 25) & (g > 70)) | ((r > 200) & (g > 190) & (b > 150))
    mask = np.zeros(a.shape[:2], np.uint8)
    mask[y0:y1, x0:x1] = m.astype(np.uint8) * 255
    return cv2.dilate(mask, np.ones((7, 7), np.uint8), iterations=2)


def star(d, x, y, s, col):
    d.polygon([(x, y - s), (x + s * .22, y - s * .22), (x + s, y), (x + s * .22, y + s * .22), (x, y + s), (x - s * .22, y + s * .22),
               (x - s, y), (x - s * .22, y - s * .22)], fill=col)
    d.ellipse([x - s * .28, y - s * .28, x + s * .28, y + s * .28], fill=(255, 250, 230, 255))


def cross(im, cx, cy, W):
    k = 4   # supersampling
    w = W / PHI ** 2
    h, a = W / 2, w / 2
    pts = [(-a, -h), (a, -h), (a, -a), (h, -a), (h, a), (a, a), (a, h), (-a, h), (-a, a), (-h, a), (-h, -a), (-a, -a)]
    pad = int(W * .25)
    size = (int(W + 2 * pad) * k,) * 2
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = size[0] / 2
    P = [(c + x * k, c + y * k) for x, y in pts]
    lw = max(1, round(W / 110)) * k
    d.line(P + [P[0]], fill=(232, 196, 120, 190), width=lw, joint="curve")
    for i, (x, y) in enumerate(P):
        star(d, x, y, W * (.065 if i % 3 == 0 else .05) * k, (255, 214, 140, 255))
    star(d, c, c, W * .09 * k, (255, 222, 150, 255))
    glow = lay.filter(ImageFilter.GaussianBlur(W * .03 * k))
    out = Image.alpha_composite(glow, lay).resize((size[0] // k, size[1] // k), Image.LANCZOS)
    im.alpha_composite(out, (int(cx - out.width / 2), int(cy - out.height / 2)))


def main():
    for name in ("1400", "2400", "m"):
        src = Image.open(f"site/img/books-{name}.webp").convert("RGB")
        a = np.array(src)
        mask = np.zeros(a.shape[:2], np.uint8)
        for b in BOXES[name]:
            mask |= gold_mask(a, b)
        clean = cv2.inpaint(a, mask, 9, cv2.INPAINT_TELEA)
        # the faint page lines of the book survive the gold mask: cover each box with empty sky from beside it, feathered
        for (x0, y0, x1, y1), (dx, dy) in zip(BOXES[name], SHIFT[name], strict=False):
            e = int((y1 - y0) * .12)
            X0, Y0, X1, Y1 = x0 - e, y0 - e, x1 + e, y1 + e
            patch = clean[Y0 + dy:Y1 + dy, X0 + dx:X1 + dx].astype(float)
            f = np.zeros((Y1 - Y0, X1 - X0), float)
            f[e:-e, e:-e] = 1
            # match the patch's colour to the sky around the box (smooth offset, so no darker square shows)
            here = cv2.GaussianBlur(clean[Y0:Y1, X0:X1].astype(float), (0, 0), e * 2)
            there = cv2.GaussianBlur(patch, (0, 0), e * 2)
            ring = f[..., None] < .5
            patch = np.clip(patch + ((here - there) * ring).sum((0, 1)) / ring.sum(), 0, 255)
            f = cv2.GaussianBlur(f, (0, 0), e / 2.5)[..., None]
            clean[Y0:Y1, X0:X1] = (patch * f + clean[Y0:Y1, X0:X1] * (1 - f)).astype(np.uint8)
        im = Image.fromarray(clean).convert("RGBA")
        for x0, y0, x1, y1 in BOXES[name]:
            cross(im, (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) * .9)
        im.convert("RGB").save(f"site/img/games-{name}.webp", quality=86, method=6)
        print(name, im.size)


if __name__ == "__main__":
    main()
