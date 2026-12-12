"""Cut a Gemini icon sheet (icons on plain navy) into single transparent icons.
Usage: python3 scripts/cut_icons.py <sheet.jpg> <outdir> name1 name2 ... (row by row, left to right)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage

def main():
    src, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    a = np.asarray(Image.open(src).convert("RGB")).astype(float)
    bg = np.median(a[:40, :40].reshape(-1, 3), axis=0)
    d = np.abs(a - bg).sum(2); m = d > 60
    m = ndimage.binary_closing(m, iterations=6)
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=14))
    boxes = [s for s in ndimage.find_objects(lab) if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) > 4000]
    # rows by centre y, then x
    cy = lambda s: (s[0].start + s[0].stop) / 2
    boxes.sort(key=cy); rows = []
    for s in boxes:
        if rows and abs(cy(rows[-1][-1]) - cy(s)) < 150: rows[-1].append(s)
        else: rows.append([s])
    order = [s for r in rows for s in sorted(r, key=lambda s: s[1].start)]
    print(len(order), "icons found for", len(names), "names")
    for s, nm in zip(order, names, strict=False):
        y0, y1, x0, x1 = s[0].start, s[0].stop, s[1].start, s[1].stop
        c = a[y0:y1, x0:x1]; dd = np.abs(c - bg).sum(2)
        al = np.clip((dd - 30) / 80, 0, 1)[..., None]
        rgb = np.clip((c - bg * (1 - al)) / np.maximum(al, 1e-3), 0, 255)
        im = Image.fromarray(np.dstack([rgb, al[..., 0] * 255]).astype(np.uint8), "RGBA")
        side = max(im.size); sq = Image.new("RGBA", (side, side), (0, 0, 0, 0)); sq.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
        sq.resize((256, 256), Image.LANCZOS).save(f"{out}/{nm}.png", optimize=True)

main()
