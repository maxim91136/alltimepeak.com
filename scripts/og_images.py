"""Link previews (plan phase 1, RULES v1.67): one share page and one preview image per athlete card and per featured duel, plus the
general preview. Pages live at site/a/<slug>/ and site/d/<slug>--<slug>/ and forward to the card or duel on the main page; crawlers read
their own title, text and image. Only numbers already published (build_site.athletes). Usage: python3 scripts/og_images.py"""
import csv, json, math, os, re, sys, unicodedata, urllib.parse
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_site_v13 import athletes

W, H = 1200, 630
# Design "Gipfel" (2026-12-07): the page's palette and its typeface Archivo (SIL OFL, site/fonts), condensed for names.
BG, PANEL, INK, MUTE, GOLD, BLUE, VIOLET, LINE = "#0A1120", "#111C31", "#EEF2F7", "#9DAAC0", "#F2B630", "#78C3EE", "#c79cf2", "#26344F"
INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
SITE = "https://alltimepeak.com"
AXES = ["Dominance", "Robustness", "Aura sport", "Aura world", "Impact sport", "Impact world"]
FD = "/tmp/atp_ogfonts"
STY = {"Head": (800, 70), "Bold": (700, 100), "SemiBold": (600, 100), "Medium": (500, 100), "Regular": (400, 100)}
_CMAP, _CACHE = None, {}


def _fonts():
    """Static instances of the variable Archivo, made at build time (nothing new in the repo)."""
    global _CMAP
    if _CMAP is not None:
        return
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    os.makedirs(FD, exist_ok=True)
    _CMAP = set()
    for k, (wg, wd) in STY.items():
        out = f"{FD}/{k}.ttf"
        if not os.path.exists(out):
            f = TTFont("site/fonts/archivo-latin.woff2"); f.flavor = None
            instancer.instantiateVariableFont(f, {"wght": wg, "wdth": wd}, inplace=True)
            f.save(out)
    _CMAP = set(TTFont(f"{FD}/Head.ttf").getBestCmap())


def font(w, s, text=""):
    """Archivo when it has every letter of the text, else Inter (the latin subset lacks a few letters, e.g. ō)."""
    _fonts()
    arch = all(ord(c) in _CMAP for c in text)
    key = (w, s, arch)
    if key not in _CACHE:
        _CACHE[key] = ImageFont.truetype(f"{FD}/{w}.ttf", s) if arch else ImageFont.truetype(INTER.format("Bold" if w in ("Head", "Bold") else w), s)
    return _CACHE[key]


SPELL = {"ø": "o", "Ø": "O", "æ": "ae", "Æ": "Ae", "ß": "ss", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "œ": "oe"}


def slug(n):
    n = "".join(SPELL.get(c, c) for c in n)
    t = "".join(c for c in unicodedata.normalize("NFKD", n) if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def vals(a):
    return [a["k"] / 3, a["st"], a.get("as", 0) / 3, a.get("aw", 0) / 3, a.get("is", 0) / 3, a.get("iw", 0) / 3]


def logo(d, x, y, s):
    """The peak of the logo, drawn from shapes (scale s)."""
    d.polygon([(x - 95 * s, y), (x - 45 * s, y - 70 * s), (x + 5 * s, y)], fill="#4b93bd")
    d.polygon([(x + 5 * s, y), (x + 55 * s, y - 70 * s), (x + 105 * s, y)], fill="#4b93bd")
    d.polygon([(x - 60 * s, y), (x, y - 120 * s), (x + 60 * s, y)], fill=GOLD)
    d.polygon([(x, y - 120 * s), (x + 60 * s, y), (x, y)], fill="#c98a00")
    cx, cy, r = x, y - 150 * s, 22 * s
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5),
            cy + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=GOLD)


def brand(d):
    logo(d, 64, 78, 0.28)
    d.text((100, 74), "AllTime", font=font("Head", 34), fill=INK, anchor="ls")
    x = 100 + d.textlength("AllTime", font=font("Head", 34))
    d.text((x, 74), "Peak", font=font("Head", 34), fill=GOLD, anchor="ls")
    d.text((x + d.textlength("Peak", font=font("Head", 34)), 74), ".com", font=font("Head", 34), fill=INK, anchor="ls")   # Steve 08.12.: the brand is AllTimePeak.com


def ridge(d, top):
    """The start page's mountain profile of the top 30, quiet in the background."""
    if not top:
        return
    vs = [v for _, v in top]; mx, mn = max(vs), min(vs) - 0.15
    base, hi, n = H, 330, len(top); half = max(1, math.ceil((n - 1) / 2))
    pts = sorted((W / 2 + (0 if i == 0 else (-1 if i % 2 else 1)) * math.ceil(i / 2) * (W / 2) / half, base - (v - mn) / (mx - mn or 1) * (base - hi)) for i, (_, v) in enumerate(top))
    poly = [(0, base)] + pts + [(W, base)]
    d.polygon(poly, fill=(120, 195, 238, 22))
    d.line(poly[1:-1], fill=(120, 195, 238, 70), width=2)


def star(d, cx, cy, R, polys):
    pt = lambda i, r: (cx + r * math.cos(-math.pi / 2 + i * math.pi / 3), cy + r * math.sin(-math.pi / 2 + i * math.pi / 3))
    for f in (1 / 3, 2 / 3, 1):
        d.polygon([pt(i, R * f) for i in range(6)], outline=LINE, width=2)
    for i, t in enumerate(AXES):
        d.line([(cx, cy), pt(i, R)], fill=LINE, width=2)
        x, y = pt(i, R + 30)
        d.text((x, y), t, font=font("Medium", 18), fill=MUTE, anchor="mm")
    for v, col, fill in polys:
        p = [pt(i, R * max(0.04, min(1, x))) for i, x in enumerate(v)]
        d.polygon(p, fill=fill, outline=col, width=4)


def footer(d, text="The GOAT, from open data."):
    d.rectangle([(0, H - 64), (W, H)], fill=PANEL)
    d.line([(0, H - 64), (W, H - 64)], fill=LINE, width=2)
    d.text((64, H - 24), "alltimepeak.com", font=font("Bold", 26), fill=INK, anchor="ls")
    d.text((W - 64, H - 24), text, font=font("Medium", 24), fill=MUTE, anchor="rs")


def fit(d, text, weight, size, maxw, low=30):
    while size > low and d.textlength(text, font=font(weight, size, text)) > maxw:
        size -= 2
    return font(weight, size, text)


def save(im, path):
    im.convert("RGB").quantize(96).save(path, optimize=True)


def levels():
    lv, order = {}, ["GOAT", "Apex", "Alpha", "Hunter", "Elite"]
    for r in csv.DictReader(open("results/ladder_v1.csv", encoding="utf-8")):
        grp = "s" if r["level"] in ("Hunter", "Elite") else "x"
        cur = lv.setdefault(r["player"], {})
        if grp not in cur or order.index(r["level"]) < order.index(cur[grp]):
            cur[grp] = r["level"]
    return {n: [x for x in (v.get("x"), v.get("s")) if x] for n, v in lv.items()}


def page(path, title, desc, img, target, script=None, lang="en"):
    os.makedirs(path, exist_ok=True)
    e = lambda s: s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    go = f'<meta http-equiv="refresh" content="0;url={e(target)}">'   # no inline script (CSP script-src 'self')
    open(os.path.join(path, "index.html"), "w", encoding="utf-8").write(
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{e(title)}</title>'
        f'<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
        f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
        f'<meta property="og:image" content="{SITE}{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        f'<meta property="og:type" content="website">{go}</head>'
        f'<body style="background:{BG};color:{INK};font-family:system-ui"><a href="{e(target)}" style="color:{GOLD}">{e(title)}</a></body></html>')


def rivals(n, A, top3):
    """Same as the card's duel chips (build_site.py rivals()): best of the same field, then the first three of the index."""
    out = [x for x in top3 if x != n]
    same = sorted((x for x in A if x != n and A[x]["f"] == A[n]["f"]), key=lambda x: int(A[x].get("fr") or 99))
    if same and same[0] not in out:
        out.insert(0, same[0])
    return out[:3]


FAMOUS = [("Michael Phelps", "Lionel Messi"), ("Lionel Messi", "Cristiano Ronaldo"), ("Michael Jordan", "LeBron James"), ("Roger Federer", "Novak Djokovic"),
          ("Don Bradman", "Michael Phelps"), ("Serena Williams", "Steffi Graf"), ("Usain Bolt", "Michael Phelps"), ("Wayne Gretzky", "Michael Jordan")]


def duel_img(x, y, a, b, top, path):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im, "RGBA")
    ridge(d, top); brand(d)
    star(d, 930, 300, 150, [(vals(b), BLUE, (120, 195, 238, 50)), (vals(a), GOLD, (242, 182, 48, 60))])
    d.text((64, 150), "Who is greater?", font=font("SemiBold", 28), fill=MUTE, anchor="ls")
    d.text((64, 238), x, font=fit(d, x, "Head", 84, 640, 40), fill=GOLD, anchor="ls")
    d.text((64, 286), "vs", font=font("Medium", 28), fill=MUTE, anchor="ls")
    d.text((64, 370), y, font=fit(d, y, "Head", 84, 640, 40), fill=BLUE, anchor="ls")
    w = x if a["g"] >= b["g"] else y
    d.text((64, 448), f'{a["g"]:.2f} : {b["g"]:.2f}', font=font("Head", 64), fill=INK, anchor="ls")
    lab = f"Peak score  ·  {w.split()[-1]} ahead"
    d.text((64, 492), lab, font=font("SemiBold", 26, lab), fill=MUTE, anchor="ls")
    footer(d, "Build your own duel.")
    save(im, path)
    return w


def main():
    """Model 1.4: one preview per language (Steve, 2026-12-09: LinkedIn in German, X in English). Share links:
    alltimepeak.com/de/ and alltimepeak.com/en/ – each carries its own title, text and image and opens the page in that
    language. No GOAT across sports, no athlete or duel pages (removed)."""
    import shutil
    for d_ in ("site/a", "site/d", "site/og/a", "site/og/d"):
        if os.path.isdir(d_):
            shutil.rmtree(d_)
    os.makedirs("site/og", exist_ok=True)
    T = {"en": ("Who pulled furthest away", "from the competition?", "Measured against the competition of their time.",
                "AllTimePeak.com – who pulled furthest away from the competition?",
                "Who pulled furthest away from the competition? Measured within each sport, as far as open data go. More data exist. They are just not openly available.",
                "Every result is a model, not a proof."),
         "de": ("Wer setzte sich am weitesten", "von der Konkurrenz ab?", "Gemessen gegen die Konkurrenz der eigenen Zeit.",
                "AllTimePeak.com – wer setzte sich am weitesten von der Konkurrenz ab?",
                "Wer setzte sich am weitesten von der Konkurrenz ab? Gemessen in jeder Sportart, so weit frei zugängliche Daten reichen. Die Daten für mehr gibt es. Sie sind nur nicht frei zugänglich.",
                "Ein Ergebnis ist ein Modell, kein Beweis.")}
    for lg, (l1, l2, l3, title, desc, foot) in T.items():
        # the G.O.A.T. on the All-Time Peak (picture by Gemini, 09.12.2026), text centred like the page
        # own picture for sport (Steve 09.12.: the start page and sport must not look the same), else the ibex
        src = "assets/sport.jpg" if os.path.exists("assets/sport.jpg") else "assets/peak.jpg"
        pic = Image.open(src).convert("RGB")
        sc = max(W / pic.width, H / pic.height); pic = pic.resize((round(pic.width * sc), round(pic.height * sc)), Image.LANCZOS)
        y0 = 20 if src.endswith("peak.jpg") else 0; x0 = (pic.width - W) // 2
        pic = pic.crop((x0, y0, x0 + W, y0 + H))
        im = pic.copy(); d = ImageDraw.Draw(im, "RGBA")
        for y in range(H):   # darken the sky behind the question and the clouds behind the punchline
            a_ = int(170 * max(0, 1 - y / 250) + 200 * max(0, (y - 470) / 160))
            d.line([(0, y), (W, y)], fill=(7, 11, 20, min(a_, 215)))
        # brand line with the ibex logo (Gemini, 09.12.2026) in front, the pair centred
        bf = fit(d, "ALLTIMEPEAK.COM", "Head", 26, 600); tw = d.textlength("ALLTIMEPEAK.COM", font=bf)
        lg_ = Image.open("assets/badges/logo-ibex.png").convert("RGBA"); lh = 46; lg_ = lg_.resize((round(lg_.width * lh / lg_.height), lh), Image.LANCZOS)
        x0 = round(W / 2 - (lg_.width + 12 + tw) / 2); im.paste(lg_, (x0, 52 - lh // 2 - 4), lg_)
        d.text((x0 + lg_.width + 12, 52), "ALLTIMEPEAK.COM", font=bf, fill=GOLD, anchor="lm")
        d.text((W // 2, 118), l1, font=fit(d, l1, "Head", 70, 1080), fill=INK, anchor="mm")
        d.text((W // 2, 192), l2, font=fit(d, l2, "Head", 70, 1080), fill=INK, anchor="mm")
        d.text((W // 2, 548), l3, font=fit(d, l3, "Head", 40, 1080), fill=GOLD, anchor="mm")
        d.text((W // 2, 596), "alltimepeak.com  ·  " + foot, font=fit(d, "alltimepeak.com  ·  " + foot, "Head", 22, 1000), fill=(200, 208, 222), anchor="mm")
        save(im, f"site/og/{lg}.png")
        page(f"site/{lg}", title, desc, f"/og/{lg}.png", f"/?lang={lg}", lang=lg)
    areas()
    shutil.copy("site/og/en.png", "site/og.png")   # the plain address shows the English preview
    json.dump([], open("results/og_duels_v1.json", "w"))
    print("previews: /de/ and /en/")



def area_img(pic_path, crop_y, line1, line2, line3, foot, path, mirror=False):
    """Preview for an area page in the look of the sport preview: picture, brand line with the ibex, question, punchline."""
    pic = Image.open(pic_path).convert("RGB")
    if mirror:
        pic = pic.transpose(Image.FLIP_LEFT_RIGHT)
    sc = max(W / pic.width, H / pic.height); pic = pic.resize((round(pic.width * sc), round(pic.height * sc)), Image.LANCZOS)
    y0 = min(max(0, crop_y), pic.height - H); x0 = (pic.width - W) // 2
    im = pic.crop((x0, y0, x0 + W, y0 + H)); d = ImageDraw.Draw(im, "RGBA")
    for y in range(H):
        a_ = int(170 * max(0, 1 - y / 250) + 200 * max(0, (y - 470) / 160))
        d.line([(0, y), (W, y)], fill=(7, 11, 20, min(a_, 215)))
    bf = fit(d, "ALLTIMEPEAK.COM", "Head", 26, 600); tw = d.textlength("ALLTIMEPEAK.COM", font=bf)
    lg_ = Image.open("assets/badges/logo-ibex.png").convert("RGBA"); lh = 46; lg_ = lg_.resize((round(lg_.width * lh / lg_.height), lh), Image.LANCZOS)
    bx = round(W / 2 - (lg_.width + 12 + tw) / 2); im.paste(lg_, (bx, 52 - lh // 2 - 4), lg_)
    d.text((bx + lg_.width + 12, 52), "ALLTIMEPEAK.COM", font=bf, fill=GOLD, anchor="lm")
    if line2:
        d.text((W // 2, 112), line1, font=fit(d, line1, "Head", 62, 1080), fill=INK, anchor="mm")
        d.text((W // 2, 176), line2, font=fit(d, line2, "Head", 62, 1080), fill=INK, anchor="mm")
    else:
        d.text((W // 2, 150), line1, font=fit(d, line1, "Head", 110, 1080), fill=INK, anchor="mm")
    d.text((W // 2, 548), line3, font=fit(d, line3, "Head", 40, 1080), fill=GOLD, anchor="mm")
    d.text((W // 2, 596), "alltimepeak.com  ·  " + foot, font=fit(d, "alltimepeak.com  ·  " + foot, "Head", 22, 1000), fill=(200, 208, 222), anchor="mm")
    save(im, path)


def areas():
    """Previews of the start page and the economy page, German and English (texts as on the pages)."""
    START = {"de": ("Ganz oben.", "", "Sport, Wirtschaft, Geschichte. Aus frei zugänglichen Daten.", "Ein Ergebnis ist ein Modell, kein Beweis."),
             "en": ("Right at the top.", "", "Sport, economy, history. Measured from open data.", "Every result is a model, not a proof.")}
    ECO = {"de": ("Wer stand am höchsten", "in der Weltwirtschaft?", "Gipfel und Stand heute, für 28 Länder.", "Daten: Weltbank, CC BY 4.0"),
           "en": ("Who stood highest", "in the world economy?", "Peak and today, for 28 countries.", "Data: World Bank, CC BY 4.0")}
    HIST = {"de": ("Wer war seinen", "Zeitgenossen voraus?", "Physik, Mathematik, Malerei, Universalgeister.", "Nur gegen die eigene Zeit. Daten: Wikidata, CC0"),
            "en": ("Who was ahead of", "their contemporaries?", "Physics, mathematics, painting, universal minds.", "Only against their own time. Data: Wikidata, CC0")}
    for lg in ("de", "en"):
        area_img("assets/peak.jpg", 20, *START[lg], f"site/og/start-{lg}.png")
        if os.path.exists("assets/economy.jpg"):
            area_img("assets/economy.jpg", 0, *ECO[lg], f"site/og/economy-{lg}.png")
            # history has no picture of its own: the same range, mirrored (public start 11.12.2026)
            area_img("assets/economy.jpg", 0, *HIST[lg], f"site/og/history-{lg}.png", mirror=True)

if __name__ == "__main__":
    main()
