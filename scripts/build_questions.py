"""AllTimePeak.com /questions/ (rules Q1.0 and Q1.1, RULES.md section Questions): builds site/questions/index.html, q-data.js and q.js
from results/questions_books_q1.csv, questions_chats_q1.csv and questions_search_q1.csv. Three windows, each on its own, never
added up; the spoken questions are the named gap. No inline script (lab CSP).
Usage: python3 scripts/build_questions.py (after questions_chats.py; books and search come from the Ngram Viewer and Google Trends, see RULES Q2, Q4)"""
import csv, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

EPOCHS = ["1800", "1850", "1900", "1950", "2000"]
EPOCH_END = {"1800": 1849, "1850": 1899, "1900": 1949, "1950": 1999, "2000": 2019}
TOP_BOOKS = 5
TOP_CHATS = 10


def rd(fn):
    return list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))


MULTI_WORD = {"¿Por qué?"}   # Q1.2: one question word of the fixed list, printed as two words


def one_word(q):
    return q in MULTI_WORD or len(q.replace("¿", "").replace("?", "").split()) == 1


def data():
    books, words, sents = {}, {}, {}
    for r in rd("questions_books_q1"):
        q, v = r["question"], float(r["per_million"])
        if int(r["rank"]) <= TOP_BOOKS:
            books.setdefault(r["lang"], {}).setdefault(r["epoch"], []).append([q, v])
        if one_word(q):   # Q1.2 question word: one-word questions of the Q1.1 lists
            l = words.setdefault(r["lang"], {}).setdefault(r["epoch"], [])
            if len(l) < TOP_BOOKS:
                l.append([q, v])
    for r in rd("questions_books_sentences_q12"):   # Q1.2 question sentence: three words
        if int(r["rank"]) <= TOP_BOOKS:
            sents.setdefault(r["lang"], {}).setdefault(r["epoch"], []).append([r["question"], float(r["per_million"])])
    for d in (books, words, sents):
        for lang in d:
            assert set(d[lang]) == set(EPOCHS), (lang, d[lang].keys())
    chats, below, cword = {}, [], []
    for r in rd("questions_chats_q1"):
        if r["kind"] == "word" and r["rank"] == "1":   # Q1.2 question word in chats: one-word messages
            cword.append([r["lang"], r["question"], int(r["users"]), r["shown"] == "yes"])
        if r["kind"] != "sentence":   # Q1.2: the chat list shows question sentences (three words or more)
            continue
        if r["shown"] != "yes":
            if r["rank"] == "1":
                below.append([r["lang"], int(r["users"])])
            continue
        c = chats.setdefault(r["lang"], {"top": [], "q": int(r["questions_total"]), "u": int(r["users_total"])})
        if int(r["rank"]) <= TOP_CHATS:
            c["top"].append([r["question"], int(r["users"])])
    below.sort(key=lambda x: (-x[1], x[0]))
    cword.sort(key=lambda x: (-x[2], x[0]))
    terms = []
    for r in rd("questions_search_q1"):
        terms.append([r["lang"], r["term"], float(r["mean"]), r["ambiguous"] == "yes", json.loads(r["yearly"])])
    terms.sort(key=lambda t: -t[2])
    years = list(range(2004, 2004 + len(terms[0][4])))
    return {"b": books, "bw": words, "bs": sents, "cw": cword, "e": {k: [int(k), v] for k, v in EPOCH_END.items()}, "c": chats, "cb": below, "cmin": 30,
            "s": {"t": terms, "y": years, "to": rd("questions_search_q1")[0]["to"]}}


from build_economy import CSS as _ECO
# same top band as sport and economy (Steve 13.12.: all four areas alike); own picture, summit pinned at the same pixel
# (x 1565, row 442 of 2400 x 1260) as economy-2400.webp, so the economy rules apply unchanged
# the picture's top edge can show inside the band (text block taller than economy): a fade layer (rows 0-200) hides it
FADE = "linear-gradient(180deg,#070b18,rgba(7,11,24,0)) left 0 bottom calc(590 * var(--iw) / 2400) / 100% calc(200 * var(--iw) / 2400) no-repeat,"
BAND = re.search(r"/\* one top band.*?\.hero \.pic\{margin-top:-54px\}", _ECO, re.S).group(0).replace(",url(/img/economy-", "," + FADE + "url(/img/questions-")
CSS = r"""
:root{--bg:#141c33;--bg2:#1a2440;--surf:#1f2a48;--surf2:#28365c;--line:#36466f;--ink:#f3f5fa;--mute:#bcc6da;--gold:#f2c46d;--goldf:#f2c46d;--you:#8cc8ff;--youf:#8cc8ff;--on:#141c33;--hdr:rgba(20,28,51,.9);
 --disp:"Barlow Condensed","Arial Narrow",sans-serif;--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace;color-scheme:dark}
:root[data-theme=light]{--bg:#eef2f8;--bg2:#e4eaf4;--surf:#ffffff;--surf2:#eef2f8;--line:#cdd6e6;--ink:#141c33;--mute:#4a5571;--gold:#8a5a00;--goldf:#e2a73b;--you:#1d5bc2;--youf:#2f6fd8;--on:#ffffff;--hdr:rgba(238,242,248,.92);color-scheme:light}
*,*:before,*:after{box-sizing:border-box}[hidden]{display:none!important}
h1,h2,h3{text-wrap:balance}p,li{text-wrap:pretty}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--sans)}
a{color:inherit}button{font:inherit;color:inherit;cursor:pointer}
:focus-visible{outline:3px solid var(--you);outline-offset:3px;border-radius:6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;z-index:20;background:var(--hdr);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header .wrap{display:flex;align-items:center;gap:10px;height:58px}
.brand{display:flex;align-items:center;gap:8px;text-decoration:none;font:800 21px/1 var(--disp);white-space:nowrap}.brand svg{width:30px;height:auto}.brand i{font-style:normal;opacity:.7}
nav.area{display:flex;gap:4px;margin-left:10px}nav.area a{text-decoration:none;font:600 14px/1 var(--sans);padding:8px 12px;border-radius:999px;color:var(--mute)}
nav.area a[aria-current]{background:var(--surf2);color:var(--ink)}
.sp{flex:1}.tb{font:600 13px/1 var(--sans);border:1px solid var(--line);background:var(--surf);padding:8px 11px;border-radius:999px}.tb[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.hero{text-align:center;padding:54px 20px 8px}
.kick{font:600 13px/1.2 var(--sans);letter-spacing:.14em;color:var(--mute);margin:0 0 10px}
h1{font:800 clamp(44px,8vw,88px)/.95 var(--disp);margin:0 0 12px;letter-spacing:-.01em}
.sub{max-width:640px;margin:0 auto 18px;color:var(--mute);font-size:18px}
section.wrap{padding:72px 20px 10px}section.hero{padding-top:54px}
h2{font:800 clamp(30px,4.6vw,46px)/1 var(--disp);margin:0 0 8px;text-align:center}
.lead{text-align:center;color:var(--mute);max-width:640px;margin:0 auto 20px}
.gap{max-width:760px;margin:26px auto 0;border:2px dashed var(--line);border-radius:22px;padding:22px 26px;text-align:left;display:grid;grid-template-columns:auto 1fr;gap:6px 18px;align-items:center}
.gap .q{font:800 64px/1 var(--disp);color:var(--mute);grid-row:span 2}.gap b{font:800 24px/1.1 var(--disp);letter-spacing:.02em}.gap p{margin:0;color:var(--mute)}
.wins{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;max-width:900px;margin:26px auto 0}
.wins a{display:block;text-decoration:none;background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:16px 18px;text-align:left}
.wins a:hover{border-color:var(--goldf)}.wins .n{font:800 30px/1 var(--disp);color:var(--gold)}.wins b{display:block;font:700 18px/1.2 var(--sans);margin:6px 0 2px}.wins span{font-size:14px;color:var(--mute)}
.views{display:flex;justify-content:center;gap:4px;margin:0 auto 18px;width:max-content;padding:4px;border:1px solid var(--line);border-radius:999px;background:var(--surf)}
.views button{border:0;background:none;padding:8px 14px;border-radius:999px;font:600 14px/1 var(--sans)}.views button[aria-pressed=true]{background:var(--gold);color:var(--on)}.views button:disabled{opacity:.4;cursor:default}
/* leader card: 1.618 : 1 (golden ratio, Steve 13.12.) */
.lead2{display:grid;grid-template-columns:1.618fr 1fr;gap:12px;max-width:900px;margin:0 auto 14px}
.lc{background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:24px 26px;text-align:center;display:flex;flex-direction:column;justify-content:center}
.lc .k{font:600 12px/1.2 var(--sans);letter-spacing:.14em;color:var(--mute);margin:0 0 8px}
.lc .big{font:800 clamp(40px,7vw,72px)/1 var(--disp);color:var(--gold);margin:0;overflow-wrap:anywhere}
.lc .x{font:800 clamp(48px,8vw,84px)/1 var(--disp);color:var(--youf);margin:0}.lc .x small{display:block;font:600 14px/1.3 var(--sans);color:var(--mute);margin-top:6px}
.lc p{margin:8px 0 0;color:var(--mute);font-size:14px}
.eps{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;max-width:1080px;margin:0 auto}
.ep{background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:14px 14px 10px}
.ep h3{font:800 22px/1 var(--disp);margin:0 0 4px;text-align:center}.ep .lx{font:600 12px/1.2 var(--mono);color:var(--mute);text-align:center;margin:0 0 10px}
ol.qb{list-style:none;margin:0;padding:0}ol.qb li{padding:7px 0;border-top:1px solid var(--line)}ol.qb li:first-child{border-top:0}
ol.qb .t{display:flex;justify-content:space-between;gap:8px;font-weight:600;font-size:15px}ol.qb .t span:last-child{font:600 12px var(--mono);color:var(--mute);white-space:nowrap}
ol.qb li.f .t span:first-child{color:var(--gold)}
.st{height:6px;border-radius:99px;background:var(--surf2);margin-top:5px;position:relative;overflow:hidden}.st i{position:absolute;left:0;top:0;bottom:0;border-radius:99px;background:var(--mute)}
li.f .st i{background:var(--goldf)}
.list{max-width:760px;margin:0 auto;background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:14px 22px}
.list ol.qb li{display:grid;grid-template-columns:2em minmax(0,1fr);gap:8px;align-items:center;padding:9px 0}.list ol.qb .r{font:700 14px var(--mono);color:var(--mute)}
.sk{font:600 12px/1.4 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--mute);margin:6px 0 4px;text-align:center}
.note{color:var(--mute);font-size:14px;margin:12px auto 0;max-width:760px;text-align:center}
.how{max-width:760px;margin:0 auto}.how li{margin:0 0 10px}
footer{padding:40px 0 60px;color:var(--mute);font-size:14px;text-align:center}footer a{margin:0 8px}footer p{max-width:760px;margin:10px auto}
@media (max-width:900px){.eps{grid-template-columns:repeat(2,minmax(0,1fr))}.eps .ep:last-child{grid-column:span 2}}
@media (max-width:640px){nav.area a{padding:7px 9px;font-size:13px}.brand span{display:none}.wins{gap:8px}.wins a{padding:12px 10px}.wins b{font-size:15px}.wins span{font-size:12px}.lead2,.pair,.wins{grid-template-columns:1fr}.ep{padding:12px 10px 8px}.ep h3{font-size:19px}ol.qb .t{font-size:13.5px}
 .gap{grid-template-columns:1fr;text-align:center}.gap .q{grid-row:auto}.list{padding:10px 14px}}
@media (max-width:480px){header .wrap{gap:6px;padding:0 10px}nav.area{margin-left:2px;gap:0}nav.area a{padding:7px 6px!important;font-size:12.5px!important}.tb{padding:7px 8px;font-size:12px}.brand svg{width:26px}}
.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:0 auto 18px;max-width:900px}
.chips button{border:1px solid var(--line);background:var(--surf);padding:8px 13px;border-radius:999px;font:600 14px/1 var(--sans)}.chips button[aria-pressed=true]{background:var(--gold);color:var(--on);border-color:var(--gold)}
.world{max-width:900px;margin:0 auto;background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:8px 20px}
.wr{display:grid;grid-template-columns:1fr 1fr 1.618fr 1.618fr 1fr;gap:10px;padding:10px 0;border-top:1px solid var(--line);align-items:center;font-size:15px}
.wr.h{border-top:0;font:600 12px var(--sans);letter-spacing:.08em;color:var(--mute);text-transform:uppercase}.wr .ln{font-weight:600}.wr b{font-weight:700}.wr b.g{color:var(--gold)}.mu{color:var(--mute);font-size:13px}
.few{max-width:760px;margin:14px auto 0;color:var(--mute);font-size:14px;text-align:center}.few p{margin:6px 0}.fl{display:flex;flex-wrap:wrap;justify-content:center;gap:6px}
.fl span{background:var(--surf);border:1px solid var(--line);border-radius:999px;padding:4px 10px}.fl i{font-style:normal;font-family:var(--mono);color:var(--ink)}
.h3{font:800 26px/1.1 var(--disp);text-align:center;margin:34px 0 4px}
.chart{width:100%;max-width:1000px;display:block;margin:0 auto;overflow:visible}.chart .ax{stroke:var(--line)}.chart .gr{stroke:var(--line);stroke-dasharray:2 5}.chart .gt{fill:var(--mute);font:600 11px var(--mono)}.chart .nm{font:700 15px var(--sans)}
.two{display:grid;grid-template-columns:1.618fr 1fr;gap:12px;max-width:1000px;margin:24px auto 0}.two .list{max-width:none;margin:0;align-self:start}
.list ol.qb:not(.rk) li{grid-template-columns:minmax(0,1fr)}.list small{color:var(--mute);font-weight:400}li.am .t span:first-child{color:var(--mute)}li.am .st i{background:repeating-linear-gradient(45deg,var(--line) 0 4px,transparent 4px 8px)}
.sk{font:600 12px/1.4 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--mute);margin:6px 0 4px;text-align:center}
/* Q1.2: two winners per window, word and sentence side by side (equal halves, symmetric) */
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px;max-width:900px;margin:0 auto 14px}.pair .lc{justify-content:flex-start}@media (max-width:640px){.pair{grid-template-columns:1fr}}.pair .big{font-size:clamp(34px,5.4vw,60px)}
.lc.gp{background:none;border:2px dashed var(--line)}.lc.gp .big{color:var(--mute)}.lc p b{color:var(--youf);font-weight:700}
.wins .wv{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 10px;margin-top:12px;padding-top:10px;border-top:1px solid var(--line);align-items:baseline}
.wins .wv em{font:600 11px/1.2 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--mute);font-style:normal}.wins .wv strong{font:700 16px/1.25 var(--sans);color:var(--gold);overflow-wrap:anywhere}.wins .wv strong.no{color:var(--mute);font-weight:600;font-size:14px}
@media (max-width:640px){.wr{grid-template-columns:1fr 1fr;gap:2px 10px;font-size:14px}.wr.h{display:none}.wr .ln{grid-column:1/-1;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute)}
 .wr span[data-k]:before{content:attr(data-k) ": ";display:block;font:600 11px var(--sans);letter-spacing:.06em;color:var(--mute)}.two{grid-template-columns:1fr}.world{padding:4px 14px}}
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AllTimePeak.com – Welche Frage stand vorn? Fragen in Büchern, KI-Chats und Suche</title>
<meta name="description" content="Welche Frage hatte in ihrer Zeit den größten Vorsprung vor allen anderen? Drei Fenster aus offenen Daten: Bücher seit 1800, KI-Chats, Websuche. Das Gesprochene bleibt eine offene Lücke.">
__ROBOTS__<meta property="og:title" content="AllTimePeak.com – Welche Frage stand vorn?"><meta property="og:description" content="Die meistgestellten Fragen in Büchern seit 1800, an KI-Chats und in der Websuche, jedes Fenster für sich. Aus offenen Daten."><meta property="og:image" content="https://alltimepeak.com/og.png"><link rel="icon" href="/favicon.ico"><style>__FONTS____CSS__</style></head><body>
<header><div class="wrap"><a class="brand" href="/" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a>
<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a><a href="/history/" id="aHist">Geschichte</a><a href="/questions/" aria-current="page" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a><a href="/video-games/" id="aGm">Videospiele</a></nav>
<span class="sp"></span><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="tb" id="th" aria-label="Hell oder dunkel">☾</button></div></header>
<main id="m"></main>
<footer><a href="/impressum" id="fImp">Impressum</a><a href="/datenschutz" id="fDat">Datenschutz</a><p id="fSrc"></p><p class="dl"><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p></footer>
<script src="/questions/q-data.js?v=__VD__"></script><script src="/questions/q.js?v=__VJ__"></script></body></html>
"""

JS = r"""
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',bc=null,cc=null,bv='s';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
// language names: book corpora and search by code, chats by the dataset's English name
const LN={en:['Englisch','English'],de:['Deutsch','German'],fr:['Französisch','French'],es:['Spanisch','Spanish'],it:['Italienisch','Italian'],ru:['Russisch','Russian'],iw:['Hebräisch','Hebrew'],pt:['Portugiesisch','Portuguese'],hi:['Hindi','Hindi'],ar:['Arabisch','Arabic'],id:['Indonesisch','Indonesian'],ja:['Japanisch','Japanese'],zh:['Chinesisch','Chinese']};
const NAME2={English:'en',German:'de',French:'fr',Spanish:'es',Italian:'it',Russian:'ru',Hebrew:'iw',Portuguese:'pt',Hindi:'hi',Arabic:'ar',Indonesian:'id',Japanese:'ja',Chinese:'zh'};
const XDE={Tswana:'Setswana',Sotho:'Sesotho',Persian:'Persisch',Korean:'Koreanisch',Ukrainian:'Ukrainisch',Macedonian:'Mazedonisch',Somali:'Somali',Vietnamese:'Vietnamesisch',Polish:'Polnisch',Czech:'Tschechisch',Turkish:'Türkisch',Dutch:'Niederländisch',Swedish:'Schwedisch',Romanian:'Rumänisch',Hungarian:'Ungarisch',Finnish:'Finnisch',Danish:'Dänisch',Belarusian:'Belarussisch',Basque:'Baskisch',Greek:'Griechisch',Bulgarian:'Bulgarisch',Serbian:'Serbisch',Croatian:'Kroatisch',Slovak:'Slowakisch',Slovenian:'Slowenisch',Latin:'Latein',Welsh:'Walisisch',Afrikaans:'Afrikaans',Esperanto:'Esperanto',Bokmal:'Norwegisch',Tagalog:'Tagalog',Thai:'Thailändisch',Malay:'Malaiisch',Kazakh:'Kasachisch',Uzbek:'Usbekisch'};
const ln=c=>LN[c]?LN[c][lang==='de'?0:1]:c,lnName=n=>NAME2[n]?ln(NAME2[n]):(lang==='de'&&XDE[n]?XDE[n]:n);
const T={de:{
 ti:'AllTimePeak.com – Welche Frage stand vorn? Fragen in Büchern, KI-Chats und Suche',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',imp:'Impressum',dat:'Datenschutz',
 kick:'FRAGEN · WORT UND SATZ · DREI FENSTER',h1:'Welche Frage stand vorn?',
 sub:'Ein Wort oder ein Satz? Beides, getrennt gezählt: das Fragewort und der Fragesatz ab drei Wörtern, jeweils mit dem größten Vorsprung in seiner Zeit. Gemessen wird, was Menschen aufgeschrieben haben: in Büchern aus sieben Sprachen, in Chats mit einer KI und in der weltweiten Suche. Jedes Fenster steht für sich, nichts wird zusammengezählt.',
 gapB:'Die größte Lücke: das Gesprochene',gapP:'Die meisten Fragen fallen am Küchentisch, im Büro, im Bett und werden nirgends gespeichert. Ob „Was gibt’s zu essen?“ dort vorn liegt, kann niemand messen. Darum steht es hier nicht als Ergebnis.',
 w:[['Bücher','7 Sprachen · 1800 bis 2019','#buecher'],['KI-Chats','68 Sprachen · 2023 bis 2024','#chats'],['Websuche','9 Sprachen · 2004 bis heute','#suche']],
 pW:'Fragewort',pS:'Fragesatz',gp:'Lücke',
 wH:'Weltübersicht',wL:'Je Sprache: Fragewort und Fragesatz in Büchern (2000 bis 2019), der erste Fragesatz an die KI (ab {m} Nutzern) und das stärkste eindeutige Fragewort in der Suche (mehrdeutige Wörter wie „was“ oder „como“ ausgenommen).',wB:'Bücher · Wort',wBs:'Bücher · Satz',wC:'KI-Chat · Satz',wS:'Suche · Wort',none:'–',few:'zu wenig Daten',
 sumB:'„Warum?“ führt 2000 bis 2019 in {k} von {n} Sprachen.',
 bH:'Bücher',bL:'Fragewörter und ganze Fragesätze, je Epoche. Bücher sind meist Romane: Das ist Dialog, den Autoren schreiben, nicht Sprache von der Straße.',
 lead:'Vorn {a} bis {b}',ahead:'Vorsprung auf Platz 2',vs:'<b>{x}</b> vor {q}',bV:['Fragewort','Fragesatz','Alle Fragen'],
 bEs:'Spanische Fragen beginnen mit „¿“, das einen eigenen Baustein belegt: Drei Wörter passen nicht mehr in den Korpus.',streak:'Vorn in {k} von {n} Epochen seit 1800.',before:'Davor vorn: {q}.',
 bN:'Werte: Vorkommen je Million Wortfolgen gleicher Länge, Schnitt der Jahre.',bNen:' „Is there objection?“ stammt aus gedruckten Parlamentsprotokollen, auch das sind Bücher im Korpus.',bNes:' Spanische Fragen beginnen mit „¿“, darum höchstens zwei Wörter.',bNs:' Fragesätze: genau drei Wörter, die Grenze des Korpus. Wort- und Satzwerte sind nicht vergleichbar.',
 cH:'KI-Chats',cL:'Die erste Frage, mit der Menschen ein Gespräch mit einem Chatbot beginnen, in jeder Sprache gleich gezählt: Nachricht mit Fragezeichen am Ende, jeder Nutzer nur einmal.',
 cK:'Erste Frage an die Maschine',users:'{n} Nutzer',
 cTot:'{q} verschiedene Fragen von {u} Nutzern. WildChat, April 2023 bis April 2024.',
 cwFew:'Kein Fragewort aus einem Wort erreicht {m} Nutzer. Vorn: „{q}“ mit {n}.',cwNo:'Diese Sprache schreibt ohne Leerzeichen: Es gibt keine Wortzählung, nur Sätze.',
 cMin:'Mindestgrenze: Eine Sprache wird nur gezeigt, wenn ihr führender Fragesatz von mindestens {m} verschiedenen Nutzern kam. Darunter, mit der Zahl der Nutzer des führenden Fragesatzes:',
 sH:'Websuche weltweit',sL:'Welches Fragewort steckt in den meisten Suchen der Welt? 54 Fragewörter aus neun Sprachen, verkettet über einen gemeinsamen Anker, Google Trends weltweit, 2004 bis heute.',
 sK:'In den meisten Suchen',sGap:'Google Trends misst Suchwörter, keine ganzen Fragen. Eine offene Rangliste ganzer Suchfragen gibt es nicht; geschlossene Schätzungen von SEO-Werkzeugen werden nicht verwendet.',sAh:'Vorsprung auf Platz 2',sAmb:'mehrdeutig',sAmbT:'Grau: Wörter, die in ihrer Sprache auch etwas anderes heißen (wie = so wie, como = als). Sie zählen mit, können aber nicht Spitzenreiter sein.',
 sTH:'Verlauf der fünf stärksten',sTL:'Jahresschnitt, stärkstes Wort im Schnitt aller Jahre = 100.',sLH:'Stärkstes eindeutiges Fragewort je Sprache',
 sN:'Relatives Interesse bei Google, weltweit, Schnitt der Monate 2004 bis {to}, stärkstes Wort = 100. Google vergleicht höchstens fünf Begriffe auf einmal; „why“ steht in jeder Abfrage und verbindet alle. „<1“ heißt: zu selten für einen Wert.',
 howH:'So wird gemessen',how:[
 '<b>Vorsprung.</b> Wie bei Sport und Geschichte zählt der Abstand zum Rest der eigenen Zeit: der Wert der ersten Frage geteilt durch den der zweiten. Es gibt keine Liste über alle Zeiten.',
 '<b>Drei Fenster, nie addiert.</b> Bücher, Chats und Suche zählen verschiedene Menschen, Jahre und Arten zu schreiben. Jedes Fenster steht für sich.',
 '<b>Wort oder Satz.</b> Zwei Sieger je Fenster, nie vermischt: das Fragewort (eine Frage aus einem Wort, etwa „Warum?“) und der Fragesatz (ab drei Wörtern, etwa „Who are you?“). Fragen aus zwei Wörtern („Warum nicht?“) zählen zu keinem und stehen in den vollen Listen. In Büchern hat ein Fragesatz genau drei Wörter, gesucht mit zwölf festen Anfangswörtern je Sprache, ihren fünf häufigsten zweiten Wörtern und jedem dritten Wort, das der Korpus liefert.',
 '<b>Bücher.</b> Google Books Ngram, Korpus 2019, in Englisch, Deutsch, Französisch, Spanisch, Italienisch, Russisch und Hebräisch. Eine Frage ist ein ganzer Satz aus ein bis drei Wörtern mit Fragezeichen; längere Sätze sind als ganzer Satz nicht zählbar (der Korpus endet bei fünf Bausteinen). Gesucht wird mit acht festen Fragewörtern je Sprache und einem offenen Platzhalter für Ein-Wort-Fragen, je Epoche neu; einzelne Buchstaben und Zahlen vor dem Fragezeichen sind Seiten- oder Abkürzungszeichen und fallen weg. Chinesisch ist eine Lücke: Der Korpus kennt dort kein Satzende-Fragezeichen.',
 '<b>KI-Chats.</b> WildChat-1M (Allen Institute for AI): rund 838.000 echte Gespräche mit einem frei zugänglichen Chatbot, 68 Sprachen. Gezählt wird die erste Nachricht, wenn sie mit einem Fragezeichen endet und höchstens 12 Wörter hat (40 Zeichen in Sprachen ohne Leerzeichen), jeder Nutzer nur einmal.',
 '<b>Websuche.</b> Google Trends zählt jede Suche, die das Fragewort enthält, und liefert nur relative Werte. Alle Abfragen enthalten „why“ als Anker; jedes Wort wird über das Verhältnis der Anker-Mittelwerte auf eine Skala gebracht. Geschlossene Schätzungen aus SEO-Werkzeugen werden nicht verwendet.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES Q1.0 bis Q1.2, 13.12.2026). Auffrischung einmal im Jahr.'],
 limH:'Was das nicht zeigt',lim:['Das Gesprochene. Es ist der größte Teil aller Fragen und wird nirgends gespeichert.','Längere Fragesätze. Bücher zählen Sätze nur bis drei Wörter, Spanisch gar nicht; die Websuche kennt keine ganzen Fragen.','Bücher sind gedruckte Sprache, vor allem Romane, und überwiegend aus Europa und Nordamerika. Chinesische Bücher fehlen.','Die Chat-Daten stammen von einem einzigen Dienst, vor allem auf Englisch und Chinesisch und von technisch interessierten Menschen. Sie sind nicht die Welt.','Die Suche zeigt Google. In China ist Google gesperrt, in Russland und Südkorea sind andere Suchmaschinen groß. Fragewörter haben oft eine zweite Bedeutung; Google zählt jede Suche mit dem Wort.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Google Books Ngram Viewer (frei nutzbar mit Quellenangabe, books.google.com/ngrams), WildChat-1M (Allen Institute for AI, ODC-BY), Data source: Google Trends. Abruf 13.12.2026. Regeln: RULES Q1.0 bis Q1.2.'},
 en:{
 ti:'AllTimePeak.com – Which question stood ahead? Questions in books, AI chats and search',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',imp:'Legal notice',dat:'Privacy',
 kick:'QUESTIONS · WORD AND SENTENCE · THREE WINDOWS',h1:'Which question stood ahead?',
 sub:'A word or a sentence? Both, counted apart: the question word and the question sentence of three words or more, each with the biggest lead in its time. What is measured is what people wrote down: in books in seven languages, in chats with an AI and in worldwide search. Each window stands on its own; nothing is added up.',
 gapB:'The biggest gap: the spoken word',gapP:'Most questions are asked at the table, at work, at home, and are stored nowhere. Whether “What’s for dinner?” leads there, nobody can measure. So it does not appear here as a result.',
 w:[['Books','7 languages · 1800 to 2019','#buecher'],['AI chats','68 languages · 2023 to 2024','#chats'],['Web search','9 languages · 2004 to today','#suche']],
 pW:'Question word',pS:'Question sentence',gp:'Gap',
 wH:'World overview',wL:'Per language: question word and question sentence in books (2000 to 2019), the first question sentence to the AI (from {m} users) and the strongest unambiguous question word in search (words with a second meaning, such as German “was” or Portuguese “como”, left out).',wB:'Books · word',wBs:'Books · sentence',wC:'AI chat · sentence',wS:'Search · word',none:'–',few:'too few data',
 sumB:'“Why?” leads in {k} of {n} languages, 2000 to 2019.',
 bH:'Books',bL:'Question words and whole question sentences, per epoch. Books are mostly novels: this is dialogue written by authors, not speech from the street.',
 lead:'Ahead {a} to {b}',ahead:'lead over number 2',vs:'<b>{x}</b> ahead of {q}',bV:['Word','Sentence','All questions'],
 bEs:'Spanish questions open with “¿”, which takes a token of its own: three words no longer fit into the corpus.',streak:'Ahead in {k} of {n} epochs since 1800.',before:'Ahead before: {q}.',
 bN:'Values: occurrences per million word sequences of the same length, mean of the years.',bNen:' “Is there objection?” comes from printed parliamentary records, which are books in the corpus too.',bNes:' Spanish questions open with “¿”, so at most two words.',bNs:' Question sentences: exactly three words, the limit of the corpus. Word and sentence values cannot be compared.',
 cH:'AI chats',cL:'The first question people open a chatbot conversation with, counted the same way in every language: a message ending in a question mark, each user once.',
 cK:'First question to the machine',users:'{n} users',
 cTot:'{q} distinct questions from {u} users. WildChat, April 2023 to April 2024.',
 cwFew:'No one-word question reaches {m} users. Ahead: “{q}” with {n}.',cwNo:'This language is written without spaces: there is no word count, only sentences.',
 cMin:'Threshold: a language is shown only if its leading question sentence came from at least {m} distinct users. Below it, with the number of users of the leading question sentence:',
 sH:'Worldwide web search',sL:'Which question word is in the most searches in the world? 54 question words from nine languages, chained through one common anchor, Google Trends worldwide, 2004 to today.',
 sK:'In the most searches',sGap:'Google Trends measures search words, not whole questions. There is no open ranking of whole search questions; closed estimates from SEO tools are not used.',sAh:'lead over number 2',sAmb:'ambiguous',sAmbT:'Grey: words that also mean something else in their language (wie = like, como = as). They are counted but cannot lead.',
 sTH:'The five strongest over time',sTL:'Yearly mean, strongest word over all years = 100.',sLH:'Strongest unambiguous word per language',
 sN:'Relative interest on Google, worldwide, mean of the months 2004 to {to}, strongest word = 100. Google compares at most five terms at once; “why” is in every query and links them all. “<1” means too rare for a value.',
 howH:'How it is measured',how:[
 '<b>Lead.</b> As in sport and history, what counts is the distance to the rest of its own time: the value of the first question divided by that of the second. There is no all-time list.',
 '<b>Three windows, never added.</b> Books, chats and search count different people, years and kinds of writing. Each window stands on its own.',
 '<b>Word or sentence.</b> Two winners per window, never mixed: the question word (a question of one word, such as “Why?”) and the question sentence (three words or more, such as “Who are you?”). Two-word questions (“Why not?”) belong to neither and stay in the full lists. In books a question sentence has exactly three words, searched with twelve fixed opening words per language, their five most frequent second words and every third word the corpus returns.',
 '<b>Books.</b> Google Books Ngram, 2019 corpus, in English, German, French, Spanish, Italian, Russian and Hebrew. A question is a whole sentence of one to three words ending in a question mark; longer sentences cannot be counted whole (the corpus stops at five tokens). Eight fixed question words per language plus an open slot for one-word questions, again for every epoch; single letters and numbers before the question mark are page or abbreviation marks and are dropped. Chinese is a gap: that corpus has no sentence-final question mark.',
 '<b>AI chats.</b> WildChat-1M (Allen Institute for AI): about 838,000 real conversations with a freely available chatbot, 68 languages. The first message counts if it ends in a question mark and has at most 12 words (40 characters in languages without spaces), each user once.',
 '<b>Web search.</b> Google Trends counts every search containing the question word and gives only relative values. Every query holds “why” as anchor; each word is put on one scale by the ratio of the anchor’s means. Closed estimates from SEO tools are not used.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES Q1.0 to Q1.2, 13 Dec 2026). Refreshed once a year.'],
 limH:'What this does not show',lim:['The spoken word. It is most of all questions and is stored nowhere.','Longer question sentences. Books count sentences only up to three words, Spanish not at all; web search knows no whole questions.','Books are printed language, mostly novels, and mostly from Europe and North America. Chinese books are missing.','The chat data come from a single service, mostly in English and Chinese and from technically minded people. They are not the world.','Search means Google. Google is blocked in China; in Russia and South Korea other search engines are large. Question words often have a second meaning; Google counts every search with the word.','A result is a model, not a proof.'],
 src:'Data: Google Books Ngram Viewer (free to use with credit, books.google.com/ngrams), WildChat-1M (Allen Institute for AI, ODC-BY), Data source: Google Trends. Retrieved 13 Dec 2026. Rules: RULES Q1.0 to Q1.2.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s},
 int=n=>n.toLocaleString(lang==='de'?'de-DE':'en-GB'),cap=s=>s.charAt(0).toUpperCase()+s.slice(1);
const qs=s=>esc(s);
const xr=(a,b)=>{const r=b>0?a/b:0;return r<1.01?'=':num(r,r<10?1:0)+'×'};
const BL=Object.keys(Q.b),EP=Object.keys(Q.e),LE=EP[EP.length-1];
const isWhy=q=>/^(Why|Warum|Pourquoi|¿Por qué|Perché|Почему|למה|מדוע)\?$/.test(q);
function bars(list,f,cls,dim){const mx=list[0][1];return `<ol class="qb ${cls||''}">${list.map((r,i)=>`<li class="${i?'':'f'}${dim&&dim(r)?' am':''}">${cls==='rk'?`<span class="r">${i+1}</span>`:''}<div><div class="t"><span>${f(r)}</span><span>${r.v}</span></div><div class="st"><i style="width:${Math.max(.5,100*r[1]/mx).toFixed(1)}%"></i></div></div></li>`).join('')}</ol>`}
const card=(k,big,p,gp)=>`<div class="lc${gp?' gp':''}"><p class="k">${k}</p><p class="big">${big}</p><p>${p}</p></div>`;
const quo=s=>lang==='de'?'„'+s+'“':'“'+s+'”';
const vs=(a,b)=>fill(T[lang].vs,{x:xr(a[1],b[1]),q:quo(qs(b[0]))});
const cw=c=>Q.cw.find(x=>x[0]===c);
const chips=(k,list,cur,lab)=>`<div class="chips" role="group">${list.map(c=>`<button data-${k}="${c}" aria-pressed="${cur===c}">${lab(c)}</button>`).join('')}</div>`;
function world(){const t=T[lang],S=Q.s.t,codes=['en','zh','es','pt','fr','de','ru','ar','hi','id','ja','it','iw'];
 const chat=c=>{const n=Object.keys(Q.c).find(k=>NAME2[k]===c);if(n)return quo(esc(cap(Q.c[n].top[0][0])));const b=Q.cb.find(x=>NAME2[x[0]]===c);return b?`<span class="mu">${t.few} (${b[1]})</span>`:t.none};
 const srch=c=>{const l=S.filter(x=>x[0]===c&&!x[3]);return l.length?esc(l[0][1]):t.none};
 return `<div class="world"><div class="wr h"><span></span><span>${t.wB}</span><span>${t.wBs}</span><span>${t.wC}</span><span>${t.wS}</span></div>${codes.map(c=>`<div class="wr"><span class="ln">${ln(c)}</span><span class="wb" data-k="${t.wB}">${Q.bw[c]?`<b class="${isWhy(Q.bw[c][LE][0][0])?'g':''}">${qs(Q.bw[c][LE][0][0])}</b>`:t.none}</span><span data-k="${t.wBs}">${Q.bs[c]?`<b>${qs(Q.bs[c][LE][0][0])}</b>`:Q.b[c]?`<span class="mu">${t.gp}</span>`:t.none}</span><span data-k="${t.wC}">${chat(c)}</span><span data-k="${t.wS}">${srch(c)}</span></div>`).join('')}</div>
 <p class="note">${fill(t.sumB,{k:BL.filter(c=>isWhy(Q.bw[c][LE][0][0])).length,n:BL.length})}</p>`}
function books(){const t=T[lang],W=Q.bw[bc],S=Q.bs[bc],top=W[LE][0][0],st=EP.filter(e=>W[e][0][0]===top),pre=EP.filter(e=>W[e][0][0]!==top);
 const before=pre.length?' '+fill(t.before,{q:[...new Set(pre.map(e=>qs(W[e][0][0])+' ('+Q.e[e][0]+'–'+Q.e[e][1]+')'))].join(', ')}):'';
 const per=`${Q.e[LE][0]}–${Q.e[LE][1]} · ${ln(bc).toUpperCase()}`,sst=S?EP.filter(e=>S[e][0][0]===S[LE][0][0]).length:0;
 const v=bv==='s'&&!S?'w':bv,L=v==='w'?W:v==='s'?S:Q.b[bc];
 const eps=EP.map(e=>{const l=L[e];return `<div class="ep"><h3>${Q.e[e][0]}–${Q.e[e][1]}</h3><p class="lx">${qs(l[0][0])} · ${xr(l[0][1],l[1][1])}</p>${bars(l.map(r=>Object.assign([r[0],r[1]],{v:num(r[1],2)})),r=>qs(r[0]))}</div>`}).join('');
 return chips('bc',BL,bc,ln)+`<div class="pair">${card(t.pW.toUpperCase()+' · '+per,qs(top),vs(W[LE][0],W[LE][1])+'. '+fill(t.streak,{k:st.length,n:EP.length})+before)}
 ${S?card(t.pS.toUpperCase()+' · '+per,qs(S[LE][0][0]),vs(S[LE][0],S[LE][1])+'. '+fill(t.streak,{k:sst,n:EP.length})):card(t.pS.toUpperCase()+' · '+ln(bc).toUpperCase(),t.gp,t.bEs,1)}</div>
 <div class="views" role="group">${t.bV.map((x,i)=>`<button data-bv="${'wsa'[i]}" aria-pressed="${v==='wsa'[i]}"${i===1&&!S?' disabled':''}>${x}</button>`).join('')}</div>
 <div class="eps">${eps}</div><p class="note">${t.bN}${v==='s'?t.bNs:''}${bc==='en'&&v==='a'?t.bNen:''}${bc==='es'&&v==='a'?t.bNes:''}</p>`}
function chats(){const t=T[lang],K=Object.keys(Q.c),C=Q.c[cc],l=C.top,w=cw(cc),k=' · '+lnName(cc).toUpperCase();
 return chips('cc',K,cc,lnName)+`<div class="pair">${w&&w[3]?card(t.pW.toUpperCase()+k,quo(esc(cap(w[1]))),fill(t.users,{n:int(w[2])})):card(t.pW.toUpperCase()+k,cap(t.few),w?fill(t.cwFew,{m:Q.cmin,q:esc(cap(w[1])),n:w[2]}):t.cwNo,1)}
 ${card(t.pS.toUpperCase()+k,quo(esc(cap(l[0][0]))),fill(t.users,{n:int(l[0][1])})+' · '+fill(t.vs,{x:xr(l[0][1],l[1][1]),q:quo(esc(cap(l[1][0])))}))}</div>
 <div class="list">${bars(l.map(r=>Object.assign([r[0],r[1]],{v:int(r[1])})),r=>esc(cap(r[0])),'rk')}</div>
 <p class="note">${fill(t.cTot,{q:int(C.q),u:int(C.u)})}</p>
 <div class="few"><p>${fill(t.cMin,{m:Q.cmin})}</p><p class="fl">${Q.cb.filter(x=>x[1]>=3).map(x=>`<span>${esc(lnName(x[0]))} <i>${x[1]}</i></span>`).join('')}</p></div>`}
function chart(){const t=T[lang],S=Q.s.t,Y=Q.s.y,top=S.slice(0,5),mx=Math.max(...S.map(x=>x[2])),W=Math.min(1000,innerWidth-40),H=Math.round(W/1.618),P=36,R=W<600?70:96,B=H-28;
 const vmax=Math.max(...top.flatMap(x=>x[4]))*1.08,X=i=>P+(W-P-R)*i/(Y.length-1),V=v=>B-(B-12)*v/vmax,cols=['var(--goldf)','var(--youf)','#e98fb3','#7fd1b0','#b9a3f0'];
 let g='';for(const v of [25,50,75,100,125,150].filter(v=>v*mx/100<vmax))g+=`<line class="gr" x1="${P}" x2="${W-R}" y1="${V(v*mx/100)}" y2="${V(v*mx/100)}"/><text class="gt" x="${P-6}" y="${V(v*mx/100)+4}" text-anchor="end">${v}</text>`;
 const ends=[];top.forEach((x,k)=>{g+=`<path fill="none" stroke="${cols[k]}" stroke-width="${k?2:3.2}" d="${x[4].map((v,i)=>(i?'L':'M')+X(i).toFixed(1)+' '+V(v).toFixed(1)).join('')}"/>`;ends.push([k,V(x[4][x[4].length-1])])});
 ends.sort((a,b)=>a[1]-b[1]);for(let i=1;i<ends.length;i++)if(ends[i][1]-ends[i-1][1]<16)ends[i][1]=ends[i-1][1]+16;
 for(const [k,y] of ends)g+=`<text class="nm" x="${X(Y.length-1)+8}" y="${y+5}" style="fill:${cols[k]}">${esc(top[k][1])}</text>`;
 for(const [i,y] of Y.entries())if(i===0||i===Y.length-1||y%5===0&&i>2&&i<Y.length-3)g+=`<text class="gt" x="${X(i)}" y="${H-6}" text-anchor="middle">${y}</text>`;
 return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t.sTH)}"><line class="ax" x1="${P}" x2="${W-R}" y1="${B}" y2="${B}"/>${g}</svg>`}
function search(){const t=T[lang],S=Q.s.t,mx=S[0][2],ok=S.filter(x=>!x[3]),L=ok[0],sec=ok[1];
 const per=[...new Set(S.map(x=>x[0]))].map(c=>S.find(x=>x[0]===c&&!x[3])||S.find(x=>x[0]===c)).sort((a,b)=>b[2]-a[2]);
 const v=x=>{const p=100*x[2]/mx;return p<1?'<1':num(p,0)};
 return `<div class="pair">${card(t.pW.toUpperCase()+' · 2004–'+Q.s.to,esc(L[1]),ln(L[0])+' · '+fill(t.vs,{x:xr(L[2],sec[2]),q:quo(esc(sec[1]))}))}${card(t.pS.toUpperCase(),t.gp,t.sGap,1)}</div>
 <h3 class="h3">${t.sTH}</h3><p class="lead">${t.sTL}</p>${chart()}
 <div class="two"><div class="list"><p class="sk">TOP 15 · 54</p>${bars(S.slice(0,15).map(x=>Object.assign([x[1],x[2]],{v:v(x),a:x[3],l:x[0]})),r=>esc(r[0])+` <small>· ${ln(r.l)}${r.a?' · '+t.sAmb:''}</small>`,'rk',r=>r.a)}</div>
 <div class="list"><p class="sk">${t.sLH}</p>${bars(per.map(x=>Object.assign([x[1],x[2]],{v:v(x),a:x[3],l:x[0]})),r=>`${ln(r.l)}: <b>${esc(r[0])}</b>`,'',r=>r.a)}</div></div>
 <p class="note">${t.sAmbT} ${fill(t.sN,{to:Q.s.to})}</p>`}
function wv(i){const t=T[lang],r=(k,x,no)=>`<em>${k}</em><strong${no?' class="no"':''}>${x}</strong>`,b=Q.b[lang]?lang:'en',ok=Q.s.t.filter(x=>!x[3]),E=Q.c.English.top[0][0],w=cw('English');
 if(i===0)return r(t.pW,qs(Q.bw[b][LE][0][0]))+r(t.pS,Q.bs[b]?qs(Q.bs[b][LE][0][0]):t.gp,!Q.bs[b]);
 if(i===1)return r(t.pW,w&&w[3]?quo(esc(cap(w[1]))):t.few,!(w&&w[3]))+r(t.pS,quo(esc(cap(E))));
 return r(t.pW,esc(ok[0][1]))+r(t.pS,t.gp,1)}
const dr=(id,h,x)=>`<details class="dr" id="${id}"${OPEN[id]?' open':''}><summary>${h}</summary><div class="in">${x}</div></details>`,OPEN={};
document.addEventListener('toggle',e=>{const d=e.target;if(d.classList&&d.classList.contains('dr'))OPEN[d.id]=d.open},true);
const ul=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join('')}</ul>`;
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 if(!bc)bc=Q.b[lang]?lang:'en';if(!cc)cc=Object.keys(Q.c).find(k=>NAME2[k]===lang)||'English';
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☀':'☾';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=lang==='de'?'Bücher':'Books';$('aGm').textContent=lang==='de'?'Videospiele':'Video games';$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div>
 <div class="wins">${t.w.map((w,i)=>`<a href="${w[2]}"><span class="n">${i+1}</span><b>${w[0]}</b><span>${w[1]}</span><span class="wv">${wv(i)}</span></a>`).join('')}</div></section>
 <section class="wrap" id="welt"><h2>${t.wH}</h2><p class="lead">${fill(t.wL,{m:Q.cmin})}</p>${world()}</section>
 <section class="wrap" id="buecher"><h2>${t.bH}</h2><p class="lead">${t.bL}</p>${books()}</section>
 <section class="wrap" id="chats"><h2>${t.cH}</h2><p class="lead">${t.cL}</p>${chats()}</section>
 <section class="wrap" id="suche"><h2>${t.sH}</h2><p class="lead">${t.sL}</p>${search()}</section>
 <section class="wrap drs">${dr('d-how',t.howH,ul(t.how))}${dr('d-gap',t.gapB,`<p>${t.gapP}</p>`)}${dr('d-lim',t.limH,ul(t.lim))}</section>`}
document.addEventListener('click',e=>{const v=e.target.closest('[data-bv]');if(v){bv=v.dataset.bv;const y=scrollY;render();scrollTo(0,y);return}
 const b=e.target.closest('[data-bc]');if(b){bc=b.dataset.bc;const y=scrollY;render();scrollTo(0,y);return}
 const c=e.target.closest('[data-cc]');if(c){cc=c.dataset.cc;const y=scrollY;render();scrollTo(0,y);return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;bc=null;cc=null;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
let RZ=0,LW=innerWidth;addEventListener('resize',()=>{clearTimeout(RZ);RZ=setTimeout(()=>{if(Math.abs(innerWidth-LW)>40){LW=innerWidth;const y=scrollY;render();scrollTo(0,y)}},150)});
render();
"""


def main():
    D = data()
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    import build_site as bs
    os.makedirs("site/questions", exist_ok=True)
    dj = "const Q=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("site/questions/q-data.js", "w", encoding="utf-8").write(dj)
    js = "/* global Q -- defined in q-data.js, loaded first */\n" + JS
    open("site/questions/q.js", "w", encoding="utf-8").write(js)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS + BAND).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js)))
    open("site/questions/index.html", "w", encoding="utf-8").write(page)
    print("questions page:", len(D["b"]), "book languages;", len(D["c"]), "chat languages shown,", len(D["cb"]), "below threshold;",
          len(D["s"]["t"]), "search words")


if __name__ == "__main__":
    main()
