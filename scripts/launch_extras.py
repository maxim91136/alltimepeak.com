"""AllTimePeak.com public start (Steve 2026-12-11): what every public page of the lab carries, written after all page builds.

- Notice above the footer of every area page: rules may change, report errors by mail (DE and EN; no form, no tracking).
  No BETA tag and no beta wording since 2026-12-15 (Steve: nothing that is published says beta).
- Head: canonical address, og:url/og:type/og:site_name/og:locale, Atom feed link, JSON-LD (inline data block, not a script; publisher is a
  Person like on dreierlabs.com, no Organization, no ™ in structured data).
- "Was ist neu" / "What's new" on the start page and /feed.xml from one list (NEWS below).
- /sitemap.xml and /llms.txt.
- Name search (Steve 2026-12-13): a search button in the bar of every area page; index and box from scripts/search_index.py.
Language: both texts are in the page; CSS shows the one that matches <html lang>, which every page sets when the language switches.
Idempotent: earlier output between the atp markers is replaced. Usage: python3 scripts/launch_extras.py (after legal_pages.py)"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sport_pages
import nav as atpnav   # area navigation in three groups (Steve 2026-12-15)

BASE = "https://alltimepeak.com"
UPDATED = "2026-12-23"
SEARCH_V = ""   # version of site/search.js, set in main()

PAGES = {   # path: (file, DE title, EN title, DE description)
    "/": ("site/index.html", "AllTimePeak.com", "AllTimePeak.com",
          "Wer sich am weitesten vom Rest abgesetzt hat: im Sport, in der Wirtschaft der Länder und in der Geschichte. Gemessen aus frei zugänglichen Daten."),
    "/sport/": ("site/sport/index.html", "Sport", "Sport",
                "Wer setzte sich am weitesten von der Konkurrenz seiner Zeit ab? Gemessen in jeder Sportart, aus frei zugänglichen Daten."),
    "/economy/": ("site/economy/index.html", "Wirtschaft", "Economy",
                  "Der Anteil jedes Landes an der Weltwirtschaft, Jahr für Jahr: wann war sein Gipfel, und wo steht es heute? Daten: Weltbank."),
    "/history/": ("site/history/index.html", "Geschichte", "History",
                  "Physik, Mathematik, Malerei vor 1800 und Universalgeister: wer seinen Zeitgenossen am weitesten voraus war, je Jahrhundert, nur gegen die eigenen Zeitgenossen."),
    "/questions/": ("site/questions/index.html", "Fragen", "Questions",
                    "Welche Frage hatte in ihrer Zeit den größten Vorsprung vor allen anderen? Drei Fenster aus offenen Daten: Bücher seit 1800, KI-Chats, Websuche. Das Gesprochene bleibt eine offene Lücke."),
    "/books/": ("site/books/index.html", "Bücher", "Books",
                "Welches Buch hatte in seiner Zeit den größten Vorsprung? Gemessen an den Wikipedia-Sprachversionen, Einzelbücher und Reihen getrennt, in sieben Epochen. Aus offenen Daten."),
    "/video-games/": ("site/video-games/index.html", "Videospiele", "Video games",
                "Welches Videospiel hatte in seiner Zeit den größten Vorsprung? Gemessen an den Wikipedia-Sprachversionen, Spiele und Reihen getrennt, in sechs Epochen. Aus offenen Daten."),
    "/duel/": ("site/duel/index.html", "Duell", "Duel",
               "Zwei Sportgrößen aus verschiedenen Sportarten: Wer hat sich weiter vom Rest seiner Disziplin abgesetzt? Zehn Runden, aus offenen Daten."),
    "/time-travel/": ("site/time-travel/index.html", "Zeitreise", "Time travel",
                      "Ein Jahr wählen, 1800 bis 2026: Wer lag im Sport, in der Wirtschaft, in Büchern und Videospielen vorn? Aus offenen Daten."),
}

# newest first; one sentence each. Only what is live and true on main.
NEWS = [
    ("2026-12-23", "duell-des-tages",
     "Neu: Duell des Tages und die Gipfelkette", "New: duel of the day and the mountain range of time",
     "Jeden Tag zehn neue Duelle, für alle dieselben, mit Ergebnis zum Teilen. Die Zeitreise zeigt jede Sportgröße als Berg in ihrer Zeit. Jede gemessene Sportart hat jetzt eine eigene kurze Seite.",
     "Ten new duels every day, the same for everyone, with a result to share. Time travel shows every great as a mountain in their time. Every measured sport now has its own short page.", "/duel/"),
    ("2026-12-23", "korrektur",
     "Korrigiert: Fußball und Ski", "Corrected: football and skiing",
     "Drei Zählfehler sind behoben. Im Fußball zählten Titel des falschen Vereins mit (Manchester City und United wurden verwechselt), und einige Spieler mit gleichem Nachnamen liefen als einer, etwa Mario und Maxi Gómez. Im Ski alpin zählten Nations-Cup-Rennen mit. Beispiele: Cristiano Ronaldo 4 statt 6 Meistertitel seit 2009/10, Ingemar Stenmark 86 statt 89 Siege. Kein erster Platz ändert sich (RULES v1.83, v1.84).",
     "Three counting errors are fixed. In football, titles of the wrong club were counted (Manchester City and United were mixed up), and some players with the same surname ran as one, Mario and Maxi Gómez for example. In alpine skiing the Nations Cup races were counted as well. Examples: Cristiano Ronaldo 4 instead of 6 league titles since 2009–10, Ingemar Stenmark 86 instead of 89 wins. No first place changes (RULES v1.83, v1.84).", "/sport/"),
    ("2026-12-19", "app",
     "Neu: die App", "New: the app",
     "AllTimePeak gibt es jetzt für iPhone, iPad und Mac: alle Bereiche offline, dazu Duell und Zeitreise. Kostenlos, ohne Konto und ohne Tracking.",
     "AllTimePeak is now available for iPhone, iPad and Mac: all areas offline, plus duel and time travel. Free, no account, no tracking.", "/"),
    ("2026-12-15", "spielen",
     "Neu: Duell und Zeitreise", "New: Duel and time travel",
     "Zum Mitspielen: Im Duell tippt man, wer sich weiter vom Rest seiner Disziplin abgesetzt hat. Die Zeitreise zeigt für jedes Jahr von 1800 bis 2026, wer im Sport und in den anderen Bereichen vorn lag.",
     "To play along: in the duel you guess who pulled further away from the rest of their discipline. Time travel shows for every year from 1800 to 2026 who led in sport and in the other areas.", "/duel/"),
    ("2026-12-15", "navigation",
     "Neue Navigation: drei Gruppen", "New navigation: three groups",
     "Die sechs Bereiche stehen jetzt in drei Gruppen: Menschen (Sport, Geschichte), Kultur (Bücher, Videospiele) und Welt (Wirtschaft, Fragen). Auf dem Handy öffnet ein Knopf alle Bereiche auf einen Blick. „Spiele“ heißt jetzt „Videospiele“.",
     "The six areas now stand in three groups: People (sport, history), Culture (books, video games) and World (economy, questions). On phones one button opens all areas at a glance. “Games” is now “Video games”.", "/"),
    ("2026-12-15", "spiele",
     "Neu: Videospiele", "New: Video games",
     "Sechster Bereich: Welches Videospiel stand in seiner Zeit vorn? Gemessen an den Wikipedia-Sprachversionen, Spiele und Reihen getrennt, in sechs Epochen von Pong bis heute (RULES V1.0).",
     "Sixth area: which video game stood ahead in its time? Measured by Wikipedia language editions, games and series apart, in six epochs from Pong to today (RULES V1.0).", "/video-games/"),
    ("2026-12-13", "buecher",
     "Neu: Bücher", "New: Books",
     "Fünfter Bereich: Welches Buch stand in seiner Zeit vorn? Gemessen an den Wikipedia-Sprachversionen, Einzelbücher und Reihen getrennt, in sieben Epochen von der Antike bis heute (RULES B1.0).",
     "Fifth area: which book stood ahead in its time? Measured by Wikipedia language editions, single books and series apart, in seven epochs from antiquity to today (RULES B1.0).", "/books/"),
    ("2026-12-13", "fragen-wort-satz",
     "Fragen: Wort oder Satz", "Questions: word or sentence",
     "Der Bereich Fragen zeigt jetzt zwei Sieger je Fenster: das Fragewort und den Fragesatz ab drei Wörtern. In deutschen Büchern führen seit 2000 „Warum?“ und „Was ist passiert?“, an die KI geht zuerst „Who are you?“ (RULES Q1.2).",
     "The questions area now shows two winners per window: the question word and the question sentence of three words or more. In English books since 2000 “Why?” and “What is it?” lead; the AI is first asked “Who are you?” (RULES Q1.2).", "/questions/"),
    ("2026-12-13", "fragen-welt",
     "Fragen: weltweit", "Questions: worldwide",
     "Der Bereich Fragen zählt jetzt in vielen Sprachen: Bücher in sieben Sprachen seit 1800, KI-Chats in jeder Sprache mit Mindestzahl und die Websuche weltweit in neun Sprachen seit 2004 (RULES Q1.1).",
     "The questions area now counts in many languages: books in seven languages since 1800, AI chats in every language with a minimum count and web search worldwide in nine languages since 2004 (RULES Q1.1).", "/questions/"),
    ("2026-12-13", "fragen",
     "Neuer Bereich: Fragen", "New area: Questions",
     "Welche Frage stand in ihrer Zeit am weitesten vorn? Drei Fenster aus offenen Daten, jedes für sich: Bücher seit 1800, KI-Chats und Websuche. Das Gesprochene bleibt eine offene Lücke (RULES Q1.0).",
     "Which question stood furthest ahead in its time? Three windows from open data, each on its own: books since 1800, AI chats and web search. The spoken word stays an open gap (RULES Q1.0).", "/questions/"),
    ("2026-12-13", "namenssuche",
     "Namenssuche", "Name search",
     "Oben in der Leiste: einen Namen tippen und direkt an seinen Platz springen, in Sport und Geschichte. Akzente und kleine Tippfehler sind egal; die Suche läuft im Browser und speichert nichts.",
     "In the top bar: type a name and jump straight to its place, in sport and history. Accents and small typos do not matter; the search runs in the browser and stores nothing.", "/"),
    ("2026-12-12", "hauptwerk",
     "Geschichte: mehr Namen, Jahrhundert des Hauptwerks", "History: more names, century of the main work",
     "Je Jahrhundert stehen jetzt 10 Namen, auf Wunsch mehr oder alle. Und jede Person steht im Jahrhundert ihres Hauptwerks, nicht ihrer Geburt: Einstein im 20. Jahrhundert (RULES H1.9).",
     "Each century now shows 10 names, more or all on request. And each person stands in the century of their main work, not their birth: Einstein in the 20th century (RULES H1.9).", "/history/"),
    ("2026-12-12", "groesste-idee",
     "Geschichte: Größte Idee", "History: Biggest idea",
     "Neue Ansicht in Physik, Mathematik und Malerei: die bekannteste einzelne Idee oder das bekannteste Werk einer Person, gemessen an den Seiten in Wikipedia und Schwesterprojekten über die Idee selbst. Eine Idee statt vieler; die Gesamtwertung bleibt (RULES H1.7).",
     "New view in physics, mathematics and painting: a person's best-known single idea or work, measured by the pages in Wikipedia and its sister projects about the idea itself. One idea instead of many; the combined score stays (RULES H1.7).", "/history/"),
    ("2026-12-11", "start",
     "Öffentlicher Start", "Public launch",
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

NOTE = {
    "de": ("Hinweis", "Regeln und Ergebnisse können sich noch ändern; jede Änderung bekommt ein Datum und einen Grund. "
                   "Fehler gesehen? Bitte melden an <a href=\"mailto:kontakt@alltimepeak.com\">kontakt@alltimepeak.com</a>."),
    "en": ("Note", "Rules and results may still change; every change gets a date and a reason. "
                   "Spotted a mistake? Please report it to <a href=\"mailto:kontakt@alltimepeak.com\">kontakt@alltimepeak.com</a>."),
}

CSS = ("<style>/*atp:launch*/.drs{padding-top:30px}.drs .dr{max-width:900px;margin:0 auto 10px;background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:0 20px}.drs .dr>summary{list-style:none;cursor:pointer;font:800 22px/1.1 var(--disp);padding:16px 0;text-align:center}.drs .dr>summary::-webkit-details-marker{display:none}.drs .dr>summary:after{content:\"  +\";color:var(--gold)}.drs .dr[open]>summary:after{content:\"  −\"}.drs .dr .in{padding:0 0 18px;max-width:72ch;margin:0 auto;text-align:left}.drs .dr p,.drs .dr li{color:var(--mute);font-size:15px}.drs .dr li{margin:0 0 8px}.drs .dr a{color:inherit}*{touch-action:manipulation}@media (max-width:640px){nav.area{min-width:0;flex:1 1 auto;overflow-x:auto;scrollbar-width:none;-webkit-mask:linear-gradient(90deg,#000 88%,transparent)}nav.area::-webkit-scrollbar{display:none}nav.area a{flex:none}}:root[lang=de] [lang=en].atpl,:root[lang=en] [lang=de].atpl{display:none!important}"
       ".atp-note{max-width:760px;margin:56px auto 0;padding:20px 22px;border:1px solid var(--line,#36466f);border-left:4px solid var(--goldf,#f2c46d);"
       "border-radius:14px;background:var(--surf,#1f2a48);color:var(--ink,#f3f5fa);font:15px/1.6 var(--sans,system-ui);text-align:left}"
       ".atp-note b{font:800 20px/1 var(--disp,sans-serif);letter-spacing:.06em;color:var(--gold,#f2c46d);margin-right:8px;text-transform:uppercase}"
       ".atp-note a{color:inherit;font-weight:600}"
       "body>footer{padding-left:20px;padding-right:20px}"
       ".atp-news{max-width:760px;margin:56px auto 0;text-align:left}.atp-news h2{font:800 clamp(28px,4vw,40px)/1 var(--disp,sans-serif);margin:0 0 14px;text-align:center}"
       ".atp-news ol{list-style:none;margin:0;padding:0;display:grid;gap:10px}.atp-news li{background:var(--surf,#1f2a48);border:1px solid var(--line,#36466f);border-radius:14px;padding:14px 18px}"
       ".atp-news time{display:block;font:600 12px/1.2 var(--mono,monospace);color:var(--mute,#bcc6da);margin-bottom:4px}"
       ".atp-news a{font-weight:600}.atp-news p{margin:4px 0 0;color:var(--mute,#bcc6da)}.atp-news .feed{text-align:center;margin-top:12px;font-size:14px;color:var(--mute,#bcc6da)}"
       "@media (max-width:480px){header .wrap{position:relative}.atp-note,.atp-news{margin-top:40px}}"
       ".atp-top{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:50;width:44px;height:44px;border-radius:50%;border:1px solid var(--line,rgba(255,255,255,.2));background:var(--surf,#1c2742);color:var(--gold,#f2c46d);font:700 20px/1 var(--sans,system-ui);box-shadow:0 8px 22px rgba(0,0,0,.35);cursor:pointer;opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .2s,transform .2s}.atp-top.on{opacity:1;pointer-events:auto;transform:none}@media (prefers-reduced-motion:reduce){.atp-top{transition:none}}"
       # name search (search_index.py): button in the bar, panel under the bar, marked row at the target
       ".atp-sb{display:inline-flex;align-items:center;gap:6px;cursor:pointer}.atp-sb[hidden]{display:none}.atp-sb svg{display:block;flex:none}"
       "@media (max-width:640px){.atp-sb span{display:none}.atp-sb{padding:7px 9px!important}}"
       # phone: the extra button must not push the theme switch out of the bar (fits from 360 px; Steve's check width is 390)
       # five areas (Books, 13.12.): smaller link text on phones; under 380 px the theme switch gives way (dark stays the default)
       "@media (max-width:420px){header .wrap{gap:3px!important}.atp-sb{padding:7px 6px!important}.atp-sb svg{width:14px;height:14px}header nav.area a{font-size:11px!important;padding-left:3px!important;padding-right:3px!important}header .tb{padding:7px 7px!important}header .tools{gap:3px!important}header .thm{padding:7px 7px!important}}"
       "@media (max-width:379px){header nav.area a{font-size:10.5px!important;padding-left:2.5px!important;padding-right:2.5px!important}}@media (max-width:339px){header #th,header .tools .thm:last-child{display:none!important}}"
       # four areas (Questions, 13.12.): on phones only the button of the other language shows, it switches; frees the room for the fourth link
       "@media (max-width:480px){header .tb[data-l][aria-pressed=true]{display:none!important}}"
       ".atp-sp{position:fixed;left:0;right:0;top:58px;bottom:0;z-index:21;background:rgba(5,8,18,.55);padding:10px 10px 0;overflow:hidden}.atp-sp[hidden]{display:none}"
       ".atp-sw{max-width:640px;margin:0 auto;background:var(--surf,#1f2a48);border:1px solid var(--line,#36466f);border-radius:16px;padding:12px;box-shadow:0 18px 40px rgba(0,0,0,.45);"
       "font:15px/1.4 var(--sans,system-ui);color:var(--ink,#f3f5fa);text-align:left;max-height:calc(100% - 20px);display:flex;flex-direction:column}"
       ".atp-sf{position:relative;flex:none}.atp-sf input{box-sizing:border-box;width:100%;font:500 17px/1.2 var(--sans,system-ui);padding:12px 44px 12px 14px;border-radius:12px;"
       "border:1px solid var(--line,#36466f);background:var(--bg,#0f1730);color:var(--ink,#f3f5fa);-webkit-appearance:none;appearance:none}"
       ".atp-sf input:focus{outline:2px solid var(--goldf,#f2c46d);outline-offset:1px}.atp-sf input::-webkit-search-cancel-button{display:none}"
       ".atp-sx{position:absolute;right:6px;top:50%;transform:translateY(-50%);width:34px;height:34px;border:0;border-radius:50%;background:none;color:var(--mute,#bcc6da);font:400 24px/1 var(--sans,system-ui);cursor:pointer}"
       ".atp-so{overflow:auto;margin-top:8px;-webkit-overflow-scrolling:touch}.atp-so ul{list-style:none;margin:0;padding:0}"
       ".atp-so a{display:block;padding:9px 12px;border-radius:10px;text-decoration:none;color:inherit}.atp-so li[aria-selected=true] a,.atp-so a:hover{background:var(--surf2,rgba(255,255,255,.07));box-shadow:inset 3px 0 0 var(--goldf,#f2c46d)}"
       ".atp-so b{font-weight:700}.atp-so i{font-style:normal;color:var(--mute,#bcc6da);font-size:14px}.atp-so small{display:block;font:500 13px/1.35 var(--sans,system-ui);color:var(--mute,#bcc6da);margin-top:2px}"
       ".atp-sk{float:right;margin:2px 0 0 10px;font:700 10px/1.6 var(--mono,monospace);letter-spacing:.1em;text-transform:uppercase;color:var(--gold,#f2c46d)}"
       ".atp-sh{margin:6px 4px 4px;color:var(--mute,#bcc6da);font-size:14px}"
       "li.hit,tr.hit td{background:rgba(226,167,59,.3)!important}li.hit{box-shadow:inset 3px 0 0 var(--goldf,#f2c46d);border-radius:6px}tr.hit td:first-child{box-shadow:inset 3px 0 0 var(--goldf,#f2c46d)}</style>")


SEARCH_BTN = ('<!--atp:search--><button class="tb atp-sb" id="atpS" type="button" aria-label="Name suchen" aria-haspopup="dialog" aria-expanded="false" hidden>'
              '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"/>'
              '<path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg><span>Suchen</span></button><!--/atp:search-->')


def both(de, en, tag="span"):
    return f'<{tag} class="atpl" lang="de">{de}</{tag}><{tag} class="atpl" lang="en">{en}</{tag}>'


def date_de(d):
    y, m, dd = d.split("-")
    return f"{dd}.{m}.{y}"


def date_en(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(m)-1]} {y}"


def strip(s):
    s = re.sub(r"<!--atp:nav-->.*?<!--/atp:nav-->", '<nav class="area"></nav>', s, flags=re.S)   # rerun: nav.py writes it anew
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
    return ("<!--atp:head-->" + f'<script src="/search.js?v={SEARCH_V}" defer></script>' + '<script src="/frisch.js" defer></script><script src="/top.js" defer></script><script src="/dl360.js" data-domain="alltimepeak.com" defer></script><meta name="apple-mobile-web-app-title" content="AllTimePeak">' + '<link rel="icon" href="/icon-192.png" sizes="192x192" type="image/png">' + f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:type" content="website">'
            '<meta property="og:site_name" content="AllTimePeak.com"><meta property="og:locale" content="de_DE"><meta property="og:locale:alternate" content="en_GB">'
            '<link rel="alternate" type="application/atom+xml" title="AllTimePeak.com: Was ist neu" href="/feed.xml">'
            f'<script type="application/ld+json">{j}</script>' + CSS + '<script src="/nav.js" defer></script><style>/*atp:nav*/' + atpnav.CSS.replace("\n", "") + "</style><!--/atp:head-->")


def note():
    return ('<!--atp:note--><aside class="atp-note" id="hinweis">' + both(f"<b>{NOTE['de'][0]}</b>{NOTE['de'][1]}", f"<b>{NOTE['en'][0]}</b>{NOTE['en'][1]}", "p")
            + "</aside><!--/atp:note-->")


def news():
    items = "".join(
        f'<li><time datetime="{d}">{both(date_de(d), date_en(d))}</time><a href="{u}">{both(html.escape(td), html.escape(te))}</a>'
        f'<p>{both(html.escape(sd), html.escape(se))}</p></li>' for d, _, td, te, sd, se, u in NEWS[:3])   # newest three (Steve 15.12.: page too bloated); all in the feed
    return ('<!--atp:news--><section class="atp-news" id="neu"><h2>' + both("Was ist neu", "What’s new") + f"</h2><ol>{items}</ol>"
            '<p class="feed">' + both('Alle Neuigkeiten im Feed: <a href="/feed.xml">feed.xml</a> (Atom)', 'Everything new in the feed: <a href="/feed.xml">feed.xml</a> (Atom)') + "</p></section><!--/atp:news-->")


def page(path, fn, de_title, en_title, desc):
    s = strip(open(fn, encoding="utf-8").read())
    assert 'name="robots" content="noindex' not in s, fn + ": still noindex (build_site.LAUNCH)"
    if path == "/history/":   # own preview picture (og_images.py), the page itself still names the sport one
        s = s.replace('<meta property="og:image" content="https://alltimepeak.com/og.png">',
                      '<meta property="og:image" content="https://alltimepeak.com/og/history-de.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')
    s = s.replace("</head>", head(path, de_title, desc) + "</head>", 1)
    # area navigation: the builders' flat list becomes three groups (nav.py)
    s, k = re.subn(r'<nav class="area".*?</nav>', lambda m: atpnav.nav(path), s, count=1, flags=re.S)
    assert k == 1, fn + ": no area nav"
    # name search: a button before the language switch, shown by search.js (hidden without script)
    lb = '<button class="tb" data-l="de">'
    assert s.count(lb) == 1, fn
    s = s.replace(lb, SEARCH_BTN + lb, 1)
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
    urls = list(PAGES) + sport_pages.paths()   # legal pages stay noindex, so they are not listed
    x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    x += "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{UPDATED}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open("site/sitemap.xml", "w", encoding="utf-8").write(x)


LLMS = """# AllTimePeak.com

> Who pulled furthest away from the competition of their own time? AllTimePeak.com measures it in six areas, only from openly available data and by rules fixed before computing: sport (each athlete against the best of the same sport and seasons), the economy of nations (each country's share of the world economy and its own peak), historical figures (physics, mathematics, painting before 1800, universal minds; each person only against contemporaries born up to 50 years apart) and questions (which question led in books since 1800, in AI chats and in web search, in many languages, each window on its own; spoken questions are a named gap), books (which book is known in the most Wikipedia languages compared with the books of its epoch, single books and series apart) and video games (which game is known in the most Wikipedia languages compared with the games of its epoch, games and series apart). Publishers' own sales figures appear only as side information. Public since 11 December 2026; rules and results may still change, every change gets a date and a reason. A result is a model, not a proof. There is no all-time list across sports, eras or centuries. Bilingual German and English. No tracking, no cookies, no accounts.

## Pages

- [Start](https://alltimepeak.com/): the six areas in three groups: People (sport, history), Culture (books, video games), World (economy, questions)
- [Sport](https://alltimepeak.com/sport/): field rankings per sport, a console with four building blocks (dominance, best spell, years at the top, titles), named gaps where no fair open measure exists, sources and licences at the foot
- One page per measured sport, English at https://alltimepeak.com/en/sport/tennis/ and German at https://alltimepeak.com/sport/tennis/ (same pattern for every sport, all listed in the sitemap)
- [Economy](https://alltimepeak.com/economy/): share of the world economy per country, in purchasing power from 1990 and in US dollars from 1960 (World Bank, CC BY 4.0); each country's peak and where it stands today
- [History](https://alltimepeak.com/history/): who was furthest ahead of their contemporaries in each century (of the main work) in physics, mathematics, painting before 1800 and as universal minds (Wikidata CC0, museum open access CC0)
- [Questions](https://alltimepeak.com/questions/): which question stood furthest ahead of all others in its window: whole question sentences in Google Books Ngram per epoch since 1800, in seven languages, first questions in AI chats in every language (WildChat-1M, ODC-BY, distinct users, minimum 30), the most searched question words worldwide in nine languages (Google Trends since 2004); never added up; spoken questions are a named gap
- [Books](https://alltimepeak.com/books/): per epoch from antiquity to today, the single book and the series with the most Wikipedia language editions (Wikidata CC0, retrieved 13 Dec 2026), with the lead over number 2; series show their number of volumes; sales only as side information where the publisher states them; translations are a named gap
- [Video games](https://alltimepeak.com/video-games/): per epoch from the 1950s to today, the video game and the series with the most Wikipedia language editions (Wikidata CC0, retrieved 15 Dec 2026), with the lead over number 2; series show their number of games, franchises that began as a game are marked; sales only as side information where the publisher states them
- [Duel](https://alltimepeak.com/duel/): a guessing game of ten rounds, the same ten for everyone each day; two athletes from different sports, which one has the bigger lead over the rest of their discipline (values of the sport area)
- [Time travel](https://alltimepeak.com/time-travel/): pick a year from 1800 to 2026; the athletes with the biggest lead active that year, and who led in economy, history, books, video games and questions
- [What's new (Atom feed)](https://alltimepeak.com/feed.xml)
- [Legal notice](https://alltimepeak.com/en/legal) · [Privacy](https://alltimepeak.com/en/privacy)

## Method and licence

The method for sport and historical figures is the Dreier Peak Index, an open model by Steve Dreier (Dreier Labs). Rules, texts and own results are CC BY 4.0; credit as: "Dreier Peak Index by Steve Dreier (Dreier Labs), AllTimePeak.com, CC BY 4.0". The names are not part of the licence. The economy area uses a plain measure (share of the world economy) and is not part of the index.

## How to cite

Name the page and its date, for example: "AllTimePeak.com, sport, model 1.6b, as of 23 Dec 2026". Every page states its model and data date in the footer.

## Contact

Errors and questions: kontakt@alltimepeak.com. AllTimePeak.com is an independent, non-commercial project by Steve Dreier (Dreier Labs, https://dreierlabs.com).
"""


def main():
    global SEARCH_V
    import search_index
    SEARCH_V, n, size = search_index.build()
    for path, (fn, de_t, en_t, desc) in PAGES.items():
        page(path, fn, de_t, en_t, desc)
    feed()
    sitemap()
    open("site/llms.txt", "w", encoding="utf-8").write(LLMS)
    print("launch extras:", len(PAGES), "pages,", len(NEWS), "news entries, feed.xml, sitemap.xml, llms.txt, search", n, "names", size // 1024, "KB")


if __name__ == "__main__":
    main()
