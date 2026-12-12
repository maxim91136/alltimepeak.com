"""AllTimePeak.com public start (Steve 2026-12-11): what every public page of the lab carries, written after all page builds.

- Beta: a BETA tag beside the logo on every area page and a notice above the footer (DE and EN, report errors by mail; no form, no tracking).
- Head: canonical address, og:url/og:type/og:site_name/og:locale, Atom feed link, JSON-LD (inline data block, not a script; publisher is a
  Person like on dreierlabs.com, no Organization, no ™ in structured data).
- "Was ist neu" / "What's new" on the start page and /feed.xml from one list (NEWS below).
- /sitemap.xml and /llms.txt.
Language: both texts are in the page; CSS shows the one that matches <html lang>, which every page sets when the language switches.
Idempotent: earlier output between the atp markers is replaced. Usage: python3 scripts/launch_extras.py (after legal_pages.py)"""
import html, json, re

BASE = "https://alltimepeak.com"
UPDATED = "2026-12-12"

PAGES = {   # path: (file, DE title, EN title, DE description)
    "/": ("site/index.html", "AllTimePeak.com", "AllTimePeak.com",
          "Wer sich am weitesten vom Rest abgesetzt hat: im Sport, in der Wirtschaft der Länder und in der Geschichte. Gemessen aus frei zugänglichen Daten."),
    "/sport/": ("site/sport/index.html", "Sport", "Sport",
                "Wer setzte sich am weitesten von der Konkurrenz seiner Zeit ab? Gemessen in jeder Sportart, aus frei zugänglichen Daten."),
    "/economy/": ("site/economy/index.html", "Wirtschaft", "Economy",
                  "Der Anteil jedes Landes an der Weltwirtschaft, Jahr für Jahr: wann war sein Gipfel, und wo steht es heute? Daten: Weltbank."),
    "/history/": ("site/history/index.html", "Geschichte", "History",
                  "Physik, Mathematik, Malerei vor 1800 und Universalgeister: wer seinen Zeitgenossen am weitesten voraus war, je Jahrhundert, nur gegen die eigenen Zeitgenossen."),
}

# newest first; one sentence each. Only what is live and true on main.
NEWS = [
    ("2026-12-12", "hauptwerk",
     "Geschichte: mehr Namen, Jahrhundert des Hauptwerks", "History: more names, century of the main work",
     "Je Jahrhundert stehen jetzt 10 Namen, auf Wunsch mehr oder alle. Und jede Person steht im Jahrhundert ihres Hauptwerks, nicht ihrer Geburt: Einstein im 20. Jahrhundert (RULES H1.9).",
     "Each century now shows 10 names, more or all on request. And each person stands in the century of their main work, not their birth: Einstein in the 20th century (RULES H1.9).", "/history/"),
    ("2026-12-12", "groesste-idee",
     "Geschichte: Größte Idee", "History: Biggest idea",
     "Neue Ansicht in Physik, Mathematik und Malerei: die bekannteste einzelne Idee oder das bekannteste Werk einer Person, gemessen an den Seiten in Wikipedia und Schwesterprojekten über die Idee selbst. Eine Idee statt vieler; die Gesamtwertung bleibt (RULES H1.7).",
     "New view in physics, mathematics and painting: a person's best-known single idea or work, measured by the pages in Wikipedia and its sister projects about the idea itself. One idea instead of many; the combined score stays (RULES H1.7).", "/history/"),
    ("2026-12-11", "start",
     "Start als öffentliche Beta", "Public beta",
     "AllTimePeak.com ist offen: Sport, Wirtschaft und Geschichte, gemessen aus frei zugänglichen Daten. Regeln können sich noch ändern.",
     "AllTimePeak.com is open: sport, economy and history, measured from open data. Rules may still change.", "/"),
    ("2026-12-11", "bekannt-fuer",
     "Geschichte: „Bekannt für“", "History: “Known for”",
     "Unter jedem Namen stehen bis zu drei bekannte Werke aus Wikidata, nur als Hinweis, ohne Einfluss auf die Wertung.",
     "Under each name, up to three notable works from Wikidata, as a pointer only; they do not enter the score.", "/history/"),
    ("2026-12-10", "quellen",
     "Quellen unter jeder Ansicht", "Sources under every view",
     "Die Quellen und Lizenzen stehen jetzt unten in jeder Ansicht des Sportbereichs.",
     "Sources and licences now sit at the foot of every view of the sport area.", "/sport/"),
]

BETA = {
    "de": ("Beta", "AllTimePeak.com ist neu und noch nicht fertig. Regeln und Ergebnisse können sich noch ändern; jede Änderung bekommt ein Datum und einen Grund. "
                   "Fehler gesehen? Bitte melden an <a href=\"mailto:kontakt@alltimepeak.com\">kontakt@alltimepeak.com</a>."),
    "en": ("Beta", "AllTimePeak.com is new and not finished. Rules and results may still change; every change gets a date and a reason. "
                   "Spotted a mistake? Please report it to <a href=\"mailto:kontakt@alltimepeak.com\">kontakt@alltimepeak.com</a>."),
}

CSS = ("<style>/*atp:launch*/:root[lang=de] [lang=en].atpl,:root[lang=en] [lang=de].atpl{display:none!important}"
       ".atp-beta{display:inline-flex;align-items:center;font:700 11px/1 var(--sans,system-ui);letter-spacing:.12em;padding:5px 8px;border-radius:999px;"
       "border:1px solid var(--goldf,#f2c46d);color:var(--goldf,#f2c46d);text-decoration:none;white-space:nowrap;margin-left:2px}"
       "header:not(.solid) .atp-beta{color:#fff;border-color:rgba(255,255,255,.7);background:rgba(10,15,30,.35)}"
       ".atp-note{max-width:760px;margin:56px auto 0;padding:20px 22px;border:1px solid var(--line,#36466f);border-left:4px solid var(--goldf,#f2c46d);"
       "border-radius:14px;background:var(--surf,#1f2a48);color:var(--ink,#f3f5fa);font:15px/1.6 var(--sans,system-ui);text-align:left}"
       ".atp-note b{font:800 20px/1 var(--disp,sans-serif);letter-spacing:.06em;color:var(--goldf,#f2c46d);margin-right:8px;text-transform:uppercase}"
       ".atp-note a{color:inherit;font-weight:600}"
       ".atp-news{max-width:760px;margin:56px auto 0;text-align:left}.atp-news h2{font:800 clamp(28px,4vw,40px)/1 var(--disp,sans-serif);margin:0 0 14px;text-align:center}"
       ".atp-news ol{list-style:none;margin:0;padding:0;display:grid;gap:10px}.atp-news li{background:var(--surf,#1f2a48);border:1px solid var(--line,#36466f);border-radius:14px;padding:14px 18px}"
       ".atp-news time{display:block;font:600 12px/1.2 var(--mono,monospace);color:var(--mute,#bcc6da);margin-bottom:4px}"
       ".atp-news a{font-weight:600}.atp-news p{margin:4px 0 0;color:var(--mute,#bcc6da)}.atp-news .feed{text-align:center;margin-top:12px;font-size:14px;color:var(--mute,#bcc6da)}"
       "@media (max-width:480px){header .wrap{position:relative}/* phone: off the ibex logo (Steve 11.12.), a small quiet tag hanging under the bar on the right */.atp-beta,header:not(.solid) .atp-beta{position:absolute;right:14px;top:calc(100% + 6px);margin:0;font-size:9px;letter-spacing:.14em;padding:3px 7px;background:rgba(10,15,30,.45);color:rgba(255,255,255,.82);border:1px solid rgba(255,255,255,.35)}.atp-scrolled .atp-beta{display:none}.atp-note,.atp-news{margin-top:40px}}"
       ".atp-top{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:50;width:44px;height:44px;border-radius:50%;border:1px solid var(--line,rgba(255,255,255,.2));background:var(--surf,#1c2742);color:var(--gold,#f2c46d);font:700 20px/1 var(--sans,system-ui);box-shadow:0 8px 22px rgba(0,0,0,.35);cursor:pointer;opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .2s,transform .2s}.atp-top.on{opacity:1;pointer-events:auto;transform:none}@media (prefers-reduced-motion:reduce){.atp-top{transition:none}}</style>")


def both(de, en, tag="span"):
    return f'<{tag} class="atpl" lang="de">{de}</{tag}><{tag} class="atpl" lang="en">{en}</{tag}>'


def date_de(d):
    y, m, dd = d.split("-")
    return f"{dd}.{m}.{y}"


def date_en(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(m)-1]} {y}"


def strip(s):
    s = re.sub(r"<!--atp:[a-z]+-->.*?<!--/atp:[a-z]+-->", "", s, flags=re.S)
    return s


def head(path, de_title, desc):
    url = BASE + path
    ld = {"@context": "https://schema.org"}
    person = {"@type": "Person", "name": "Steve Dreier", "url": "https://dreierlabs.com"}
    if path == "/":
        ld.update({"@type": "WebSite", "name": "AllTimePeak.com", "url": url, "inLanguage": ["de", "en"], "description": desc,
                   "publisher": person, "author": person})
    else:
        ld.update({"@type": "WebPage", "name": f"AllTimePeak.com – {de_title}", "url": url, "inLanguage": ["de", "en"], "description": desc,
                   "isPartOf": {"@type": "WebSite", "name": "AllTimePeak.com", "url": BASE + "/"}, "publisher": person, "author": person})
    j = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return ("<!--atp:head-->" + '<script src="/frisch.js" defer></script><script src="/top.js" defer></script><script src="/dl360.js" data-domain="alltimepeak.com" defer></script><meta name="apple-mobile-web-app-title" content="AllTimePeak">' + '<link rel="icon" href="/icon-192.png" sizes="192x192" type="image/png">' + f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:type" content="website">'
            '<meta property="og:site_name" content="AllTimePeak.com"><meta property="og:locale" content="de_DE"><meta property="og:locale:alternate" content="en_GB">'
            '<link rel="alternate" type="application/atom+xml" title="AllTimePeak.com: Was ist neu" href="/feed.xml">'
            f'<script type="application/ld+json">{j}</script>' + CSS + "<!--/atp:head-->")


def note():
    return ('<!--atp:note--><aside class="atp-note" id="beta">' + both(f"<b>{BETA['de'][0]}</b>{BETA['de'][1]}", f"<b>{BETA['en'][0]}</b>{BETA['en'][1]}", "p")
            + "</aside><!--/atp:note-->")


def news():
    items = "".join(
        f'<li><time datetime="{d}">{both(date_de(d), date_en(d))}</time><a href="{u}">{both(html.escape(td), html.escape(te))}</a>'
        f'<p>{both(html.escape(sd), html.escape(se))}</p></li>' for d, _, td, te, sd, se, u in NEWS)
    return ('<!--atp:news--><section class="atp-news" id="neu"><h2>' + both("Was ist neu", "What’s new") + f"</h2><ol>{items}</ol>"
            '<p class="feed">' + both('Als Feed: <a href="/feed.xml">feed.xml</a> (Atom)', 'As a feed: <a href="/feed.xml">feed.xml</a> (Atom)') + "</p></section><!--/atp:news-->")


def page(path, fn, de_title, en_title, desc):
    s = strip(open(fn, encoding="utf-8").read())
    assert 'name="robots" content="noindex' not in s, fn + ": still noindex (build_site.LAUNCH)"
    if path == "/history/":   # own preview picture (og_images.py), the page itself still names the sport one
        s = s.replace('<meta property="og:image" content="https://alltimepeak.com/og.png">',
                      '<meta property="og:image" content="https://alltimepeak.com/og/history-de.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')
    s = s.replace("</head>", head(path, de_title, desc) + "</head>", 1)
    # BETA tag right after the logo link
    m = re.search(r'<a class="brand"[^>]*>.*?</a>', s, flags=re.S)
    assert m, fn
    tag = '<!--atp:tag--><a class="atp-beta" href="#beta" title="Beta" aria-label="Beta">BETA</a><!--/atp:tag-->'
    s = s[:m.end()] + tag + s[m.end():]
    block = (news() if path == "/" else "") + note()
    wrapped = block.replace("<!--atp:note-->", '<!--atp:note--><div class="wrap">', 1).replace("<!--/atp:note-->", "</div><!--/atp:note-->", 1)
    if path == "/":
        s = s.replace('</div></main>\n<footer>', block + '</div></main>\n<footer>', 1)
        assert block in s, "start page layout changed"
    else:
        i = s.rfind("<footer")
        s = s[:i] + (wrapped if path != "/sport/" else block) + s[i:]
    open(fn, "w", encoding="utf-8").write(s)


def feed():
    e = "".join(
        f"  <entry>\n    <title>{html.escape(td)}</title>\n    <id>tag:alltimepeak.com,{d}:{k}</id>\n"
        f'    <link rel="alternate" type="text/html" href="{BASE}{u}"/>\n    <updated>{d}T00:00:00Z</updated>\n'
        f"    <summary>{html.escape(sd)}</summary>\n  </entry>\n" for d, k, td, te, sd, se, u in NEWS)
    x = ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="de">\n'
         "  <title>AllTimePeak.com: Was ist neu</title>\n  <subtitle>Änderungen an alltimepeak.com, ein Satz je Eintrag.</subtitle>\n"
         f"  <id>tag:alltimepeak.com,2026:neu</id>\n  <updated>{NEWS[0][0]}T00:00:00Z</updated>\n"
         f'  <link rel="self" type="application/atom+xml" href="{BASE}/feed.xml"/>\n  <link rel="alternate" type="text/html" href="{BASE}/"/>\n'
         "  <author><name>Steve Dreier</name></author>\n" + e + "</feed>\n")
    open("site/feed.xml", "w", encoding="utf-8").write(x)


def sitemap():
    urls = list(PAGES)   # legal pages stay noindex, so they are not listed
    x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    x += "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{UPDATED}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open("site/sitemap.xml", "w", encoding="utf-8").write(x)


LLMS = """# AllTimePeak.com

> Who pulled furthest away from the competition of their own time? AllTimePeak.com measures it in three areas, only from openly available data and by rules fixed before computing: sport (each athlete against the best of the same sport and seasons), the economy of nations (each country's share of the world economy and its own peak) and historical figures (physics, mathematics, painting before 1800, universal minds; each person only against contemporaries born up to 50 years apart). Public beta since 11 December 2026: rules and results may still change. A result is a model, not a proof. There is no all-time list across sports, eras or centuries. Bilingual German and English. No tracking, no cookies, no accounts.

## Pages

- [Start](https://alltimepeak.com/): the three areas
- [Sport](https://alltimepeak.com/sport/): field rankings per sport, a console with four building blocks (dominance, best spell, years at the top, titles), named gaps where no fair open measure exists, sources and licences at the foot
- [Economy](https://alltimepeak.com/economy/): share of the world economy per country, in purchasing power from 1990 and in US dollars from 1960 (World Bank, CC BY 4.0); each country's peak and where it stands today
- [History](https://alltimepeak.com/history/): who was furthest ahead of their contemporaries in each birth century in physics, mathematics, painting before 1800 and as universal minds (Wikidata CC0, museum open access CC0)
- [What's new (Atom feed)](https://alltimepeak.com/feed.xml)
- [Legal notice](https://alltimepeak.com/en/legal.html) · [Privacy](https://alltimepeak.com/en/privacy.html)

## Method and licence

The method for sport and historical figures is the Dreier Peak Index, an open model by Steve Dreier (Dreier Labs). Rules, texts and own results are CC BY 4.0; credit as: "Dreier Peak Index by Steve Dreier (Dreier Labs), AllTimePeak.com, CC BY 4.0". The names are not part of the licence. The economy area uses a plain measure (share of the world economy) and is not part of the index.

## How to cite

Name the page and its date, for example: "AllTimePeak.com, sport, model 1.6a, as of 11 Dec 2026". Every page states its model and data date in the footer.

## Contact

Errors and questions: kontakt@alltimepeak.com. AllTimePeak.com is an independent, non-commercial project by Steve Dreier (Dreier Labs, https://dreierlabs.com).
"""


def main():
    for path, (fn, de_t, en_t, desc) in PAGES.items():
        page(path, fn, de_t, en_t, desc)
    feed()
    sitemap()
    open("site/llms.txt", "w", encoding="utf-8").write(LLMS)
    print("launch extras:", len(PAGES), "pages,", len(NEWS), "news entries, feed.xml, sitemap.xml, llms.txt")


if __name__ == "__main__":
    main()
