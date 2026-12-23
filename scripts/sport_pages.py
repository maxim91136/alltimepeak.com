"""One page per measured sport in German (/sport/<slug>/) and English (/en/sport/<slug>/), so a sport can be found, linked and shared
with its own title and preview picture. Values, orders, gaps and texts come from site/data.js, nothing is computed here. The frame (head,
navigation, note, footer) is taken from the finished duel page, so this runs after launch_extras.py. Reads without JavaScript.
Usage: python3 scripts/sport_pages.py [--og]   (--og also draws the preview pictures site/og/sport/<slug>-<de|en>.jpg)"""
import html, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_play

BASE = "https://alltimepeak.com"
T = {
    "de": dict(home="Sport", kick="SPORT", h="{s}: Wer lag am weitesten vorn?", title="{s}: Wer lag am weitesten vorn? – AllTimePeak.com",
               desc="{s}: Wer hat sich am weitesten von der Konkurrenz der eigenen Zeit abgesetzt? Die Ranglisten aus frei zugänglichen Daten ({f}).",
               sub="Vorsprung heißt: Abstand zum Rest der eigenen Disziplin. Aus frei zugänglichen Daten.",
               tie="Rechnerisch gleichauf: {n}.", gap="Lücke", miss="Was fehlt", open="Im Messpult öffnen", all="Alle Sportarten",
               more="Weitere Sportarten", model="Ein Ergebnis ist ein Modell, kein Beweis. Regeln, Quellen und Lizenzen stehen im Bereich Sport.", dec=",",
               imp=("/impressum", "Impressum"), dat=("/datenschutz", "Datenschutz")),
    "en": dict(home="Sport", kick="SPORT", h="{s}: who was furthest ahead?", title="{s}: who was furthest ahead? – AllTimePeak.com",
               desc="{s}: who pulled furthest away from the competition of their own time? The rankings from openly available data ({f}).",
               sub="Lead means: distance to the rest of their discipline. From openly available data.",
               tie="Level by calculation: {n}.", gap="Gap", miss="What is missing", open="Open the console", all="All sports",
               more="More sports", model="Every result is a model, not a proof. Rules, sources and licences are in the sport section.", dec=".",
               imp=("/en/legal", "Legal notice"), dat=("/en/privacy", "Privacy")),
}
AREA_EN = {"aHist": "History", "aBk": "Books", "aGm": "Video games", "aEco": "Economy", "aQ": "Questions"}
CSS = """<style>/*atp:sportpage*/.sp-ico{display:block;margin:0 auto 6px;width:96px;height:96px}.sp-f{margin:34px 0 0}.sp-f h2,.sp-h{font:800 30px/1.1 var(--disp);text-align:center;margin:0 0 14px}
.sp-l{list-style:none;margin:0;padding:0;display:grid;gap:8px}.sp-l .pl-row{position:relative;overflow:hidden}.sp-l .pl-row::before{content:"";position:absolute;left:0;bottom:0;height:3px;width:var(--w);background:var(--goldf)}
.sp-n{text-align:center;color:var(--mute);font-size:15px;margin:12px auto 0;max-width:60ch}.sp-c{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:0;padding:0;list-style:none}
.sp-c a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--surf);color:var(--ink);text-decoration:none;font-weight:600;font-size:15px}.sp-c a:hover{border-color:var(--gold)}.sp-m{margin:44px 0 0;text-align:center}</style>"""

e = html.escape


def slug(g):
    return re.sub(r"[^a-z0-9]+", "-", g.lower()).strip("-")


def sports():
    return [d for d in build_play.consts("data.js", "DATA")["DATA"] if any(f["st"] == "ok" for f in d["fields"])]


def path(g, lang):
    return ("/en" if lang == "en" else "") + "/sport/" + slug(g) + "/"


def paths():
    return [path(d["g"], lg) for d in sports() for lg in ("de", "en")]


def field(d, f, lang):
    t, i = T[lang], int(lang == "de")
    name = (f.get("pd") if i else f["p"]) or f["p"]
    name = name[:1].upper() + name[1:]
    if f["st"] != "ok":
        return f'<section class="sp-f"><h2>{e(name)}</h2><p class="sp-n"><b>{t["gap"]}.</b> {e((f.get("why") or ["", ""])[i])}</p></section>'
    top = [(n, x) for n, x, *_ in f["top"] if x > 0]
    rows = "".join(
        f'<li><a class="pl-row" style="--w:{100 * x / top[0][1]:.1f}%" href="/sport/{"?lang=en" if lang == "en" else ""}#a={build_url(n)}"><span class="pl-nr{" gold" if k == 0 else ""}">{k + 1}</span>'
        f'<span class="pl-m"><b>{e(n)}</b></span><em>{f"{x:.2f}".replace(".", t["dec"])}</em></a></li>' for k, (n, x) in enumerate(top))
    tie = t["tie"].format(n=", ".join(e(n) for n, _ in top[:1 + f["tn"]])) if f.get("tie") else ""
    return f'<section class="sp-f"><h2>{e(name)}</h2><ol class="sp-l">{rows}</ol>{"<p class=sp-n>" + tie + "</p>" if tie else ""}</section>'


def build_url(n):
    from urllib.parse import quote
    return quote(n, safe="!'()*")   # as encodeURIComponent


def page(frame, d, lang, every, v):
    t, i, g = T[lang], int(lang == "de"), d["g"]
    name = d["gd"] if i else g
    fields = ", ".join((f.get("pd") if i else f["p"]) or f["p"] for f in d["fields"] if f["st"] == "ok")
    url, other = BASE + path(g, lang), BASE + path(g, "en" if i else "de")
    title, desc = t["title"].format(s=name), t["desc"].format(s=name, f=fields)
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(title)}</title>", frame, count=1)
    s = re.sub(r'(<html lang=")[^"]*', lambda m: m.group(1) + lang, s, count=1)
    for k, val in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:url"', url),
                   ('property="og:image"', f"{BASE}/og/sport/{slug(g)}-{lang}.jpg"), ('property="og:locale"', "de_DE" if i else "en_GB"),
                   ('property="og:locale:alternate"', "en_GB" if i else "de_DE")):
        s, n = re.subn(rf'(<meta {k} content=")[^"]*', lambda m, val=val: m.group(1) + e(val), s, count=1)
        assert n == 1, k
    de_url, en_url = (url, other) if i else (other, url)
    s = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{url}"><link rel="alternate" hreflang="de" href="{de_url}">'
               f'<link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="x-default" href="{en_url}">', s, count=1)
    site = {"@type": "WebSite", "name": "AllTimePeak.com", "url": BASE + "/"}
    person = {"@type": "Person", "name": "Steve Dreier", "url": "https://dreierlabs.com"}
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": url, "inLanguage": lang, "description": desc, "isPartOf": site,
          "publisher": person, "author": person, "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Sport", "item": BASE + "/sport/"}, {"@type": "ListItem", "position": 2, "name": name, "item": url}]}}
    s = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m.group(1) + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + m.group(2), s, count=1, flags=re.S)
    s = s.replace("<!--atp:head-->", CSS + "<!--atp:head-->", 1)
    miss = "".join(f"<li>{e(m[i])}</li>" for m in d["miss"])
    main = (f'<main id="m"><section class="hero wrap pl-hero"><img class="sp-ico" src="/img/sport/{slug(g)}.webp" alt="" width="96" height="96"><p class="kick">{t["kick"]}</p>'
            f'<h1>{e(t["h"].format(s=name))}</h1><p class="sub">{t["sub"]}</p></section><div class="wrap pl">'
            + "".join(field(d, f, lang) for f in d["fields"])
            + f'<p class="sp-m"><a class="pl-btn on" href="/sport/?lang={lang}#s={build_url(g)}">{t["open"]}</a></p>'
            + (f'<section class="sp-f"><h2>{t["miss"]}</h2><p class="sp-n">{" · ".join(e(m[i]) for m in d["miss"])}</p></section>' if miss else "")
            + f'<p class="sp-n">{t["model"]}</p><nav class="sp-f" aria-label="{t["more"]}"><p class="sp-h">{t["more"]}</p><ul class="sp-c">'
            + "".join(f'<li><a href="{path(x["g"], lang)}">{e(x["gd"] if i else x["g"])}</a></li>'
                      for x in sorted(every, key=lambda x: (x["gd"] if i else x["g"]).lower()) if x["g"] != g)
            + "</ul></nav></div></main>")
    s = s.replace('<main id="m"></main>', main, 1)
    s = s.replace('<a href="/sport/">', '<a href="/sport/" aria-current="true">', 1)
    s = s.replace('<body data-page="duel">', "<body>", 1).replace('<span class="atpl" lang="de">Duell</span><span class="atpl" lang="en">Duel</span>',
                                                                  '<span class="atpl" lang="de">Sport</span><span class="atpl" lang="en">Sport</span>', 1)
    if not i:
        for k, val in AREA_EN.items():
            s = re.sub(rf'(id="{k}">)[^<]*', lambda m, val=val: m.group(1) + val, s, count=1)
    s = re.sub(r'<a href="/impressum" id="fImp">[^<]*</a><a href="/datenschutz" id="fDat">[^<]*</a><p id="fSrc"></p>',
               f'<a href="{t["imp"][0]}">{t["imp"][1]}</a><a href="{t["dat"][0]}">{t["dat"][1]}</a>', s, count=1)
    s = re.sub(r'(<button class="tb" data-l="(de|en)")', lambda m: m.group(1) + f' aria-pressed="{str(m.group(2) == lang).lower()}"', s)
    s = re.sub(r'<script src="/play-data\.js[^"]*"></script><script src="/play\.js[^"]*"></script>', f'<script src="/sport-page.js?v={v}"></script>', s, count=1)
    assert "/sport-page.js" in s and main in s
    fn = "site" + path(g, lang)
    os.makedirs(fn, exist_ok=True)
    open(fn + "index.html", "w", encoding="utf-8").write(s)


def og(every):
    """Preview pictures in the look of the sport preview: same picture, the sport's medal and name, no result."""
    import tempfile
    from fontTools.ttLib import TTFont
    from PIL import Image, ImageDraw, ImageFont
    tmp = os.path.join(tempfile.mkdtemp(), "disp.ttf")
    f = TTFont("site/fonts/barlow-condensed-latin-800-normal.woff2")
    f.flavor = None
    f.save(tmp)
    font = lambda n: ImageFont.truetype(tmp, n)
    W, H = 1200, 630
    pic = Image.open("assets/sport.jpg").convert("RGB")
    k = max(W / pic.width, H / pic.height)
    pic = pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS)
    x = (pic.width - W) // 2
    pic = pic.crop((x, 0, x + W, H))
    shade = ImageDraw.Draw(pic, "RGBA")
    for y in range(H):
        shade.line([(0, y), (W, y)], fill=(7, 11, 20, min(225, int(200 * max(0, 1 - y / 420) + 210 * max(0, (y - 470) / 160)))))
    ibex = Image.open("assets/badges/logo-ibex.png").convert("RGBA")
    ibex = ibex.resize((round(ibex.width * 52 / ibex.height), 52), Image.LANCZOS)
    os.makedirs("site/og/sport", exist_ok=True)
    for d in every:
        medal = Image.open(f"site/img/sport/{slug(d['g'])}.webp").convert("RGBA").resize((104, 104), Image.LANCZOS)
        for lang, name, q, foot in (("de", d["gd"], "Wer lag am weitesten vorn?", "Gemessen aus frei zugänglichen Daten"),
                                    ("en", d["g"], "Who was furthest ahead?", "Measured from openly available data")):
            im = pic.copy()
            dr = ImageDraw.Draw(im)
            im.paste(medal, (W // 2 - 52, 18), medal)
            n = 104
            while dr.textlength(name, font=font(n)) > 1040:
                n -= 4
            dr.text((W // 2, 160), name, font=font(n), fill="#F2C46D", anchor="mm")
            dr.text((W // 2, 282), q, font=font(60), fill="#FFFFFF", anchor="mm")
            tw = dr.textlength("AllTimePeak.com", font=font(40))
            x0 = round(W / 2 - (ibex.width + 14 + tw) / 2)
            im.paste(ibex, (x0, 520), ibex)
            dr.text((x0 + ibex.width + 14, 550), "AllTimePeak.com", font=font(40), fill="#FFFFFF", anchor="lm")
            dr.text((W // 2, 598), foot, font=font(24), fill="#C9D2E2", anchor="mm")
            im.save(f"site/og/sport/{slug(d['g'])}-{lang}.jpg", quality=80, optimize=True, progressive=True)


def main():
    import hashlib
    every = sports()
    frame = open("site/duel/index.html", encoding="utf-8").read()
    v = hashlib.sha1(open("site/sport-page.js", "rb").read(), usedforsecurity=False).hexdigest()[:10]
    for root in ("site/sport", "site/en/sport"):   # a sport that is no longer measured loses its page
        for n in os.listdir(root) if os.path.isdir(root) else []:
            if os.path.isdir(f"{root}/{n}") and n not in {slug(d["g"]) for d in every}:
                shutil.rmtree(f"{root}/{n}")
    for d in every:
        for lang in ("de", "en"):
            page(frame, d, lang, every, v)
    if "--og" in sys.argv:
        og(every)
    print("sport pages:", len(every), "sports in two languages")


if __name__ == "__main__":
    main()
