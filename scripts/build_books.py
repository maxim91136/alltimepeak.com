"""AllTimePeak.com /books/ (rule B1.0, RULES.md section Books): builds site/books/index.html, b-data.js and b.js from
results/books_b1.csv. Two lists per epoch, never mixed: single books and series (with their number of volumes). Sales and
translations are the named gaps. No inline script (lab CSP).
Usage: python3 scripts/build_books.py (after books_data.py)"""
import csv, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

EPOCHS = [("0", None, 499), ("500", 500, 1499), ("1500", 1500, 1799), ("1800", 1800, 1899), ("1900", 1900, 1949),
          ("1950", 1950, 1999), ("2000", 2000, None)]
TOP = 10


VIEWS = "data/raw/views/views_2025-12_2026-11.csv"   # B5/V5 tie-break: Wikipedia page views, all languages, Dec 2025 to Nov 2026


def views():
    return {r["qid"]: int(r["views"]) for r in csv.DictReader(open(VIEWS, encoding="utf-8"))}


def untie(lst, pv, n):
    """B5/V5: equal Wikipedia languages are ordered by page views of the last 12 months; every place is given once."""
    lst.sort(key=lambda w: (-w[4], -pv.get(w[0], 0)))
    for a, b in list(zip(lst, lst[1:], strict=False))[:n]:   # only places shown (and the cut after place n) must be decided
        assert a[4] != b[4] or pv.get(a[0], 0) != pv.get(b[0], 0), ("tie without page views", a[0], b[0])
    return lst


# Wikidata labels that read like a catalogue entry, shown the way readers know the work (display only)
NAMES = {"Die Chroniken von Narnia-Heptalogie": "Die Chroniken von Narnia", "Pokémon-Franchise": "Pokémon", "Mario-Franchise": "Mario"}


def data():
    rows = list(csv.DictReader(open("results/books_b1.csv", encoding="utf-8")))
    for r in rows:
        r["title_de"] = NAMES.get(r["title_de"], r["title_de"])
    ser = {r["id"]: r for r in rows if r["list"] == "series"}
    one = lambda r: [r["id"], r["title_de"], r["title_en"], int(r["year"]) if r["year"] else None, int(r["wikipedias"]),
                     r["author_de"], r["author_en"], int(r["volumes"]) if r["volumes"] else 0,
                     [ser[r["series"]]["title_de"], ser[r["series"]]["title_en"]] if r["series"] in ser else None,
                     1 if r["year_source"] == "missing" else 0]   # 1: year from the fixed table, an approximate date
    ranked = [r for r in rows if r["rank"]]
    ep = {}
    for k, _, _ in EPOCHS:
        ep[k] = {kind: [one(r) for r in ranked if r["epoch"] == k and r["list"] == kind and int(r["rank"]) <= TOP]
                 for kind in ("single", "series")}
    top = {kind: [one(r) for r in rows if r["list"] == kind and not r["folded_into"] and r["year"]][:15] for kind in ("single", "series")}
    pv = views()
    for k in ep:
        for kind in ep[k]:
            untie(ep[k][kind], pv, 5)
    for kind in top:
        untie(top[kind], pv, 10)
    folded = sum(1 for r in rows if r["folded_into"])
    return {"e": {k: [a, b] for k, a, b in EPOCHS}, "ep": ep, "top": top, "n": len([r for r in rows if not r["folded_into"]]),
            "fold": folded, "nod": len([r for r in rows if not r["year"] and not r["folded_into"]]), "date": "2026-12-13", "sales": sales()}


def sales():
    """B1.1: publisher sales as side info only, never ranked: {qid: [prefix, million units, as_of, publisher, count, url]}."""
    out = {}
    for r in csv.DictReader(open("data/raw/books/sales.csv", encoding="utf-8")):
        assert r["units_m"] and r["as_of"] and r["publisher"] and r["url"].startswith("https://"), r
        out[r["qid"]] = [r["prefix"], float(r["units_m"]), r["as_of"], r["publisher"], r["count"], r["url"]]
    return out


from build_questions import CSS as QCSS, FADE, _ECO
BAND = re.search(r"/\* one top band.*?\.hero \.pic\{margin-top:-54px\}", _ECO, re.S).group(0).replace(",url(/img/economy-", "," + FADE + "url(/img/books-")
CSS = QCSS + r""".tabs{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:20px 0 26px}.tabs button{font:600 13px/1 var(--sans);color:var(--ink);background:var(--surf);border:1px solid var(--line);border-radius:999px;padding:10px 16px;cursor:pointer}.tabs button[aria-pressed=true]{border-color:var(--goldf);color:var(--gold);box-shadow:0 0 0 1px var(--goldf) inset}
.vh{margin:-2px 0 8px;text-align:center;font:500 12.5px/1.3 var(--sans);color:var(--mute)}.short{margin:12px 0 0;font:500 13px/1.45 var(--sans);color:var(--mute)}#heute .two.eq{grid-template-columns:1fr 1fr}@media (max-width:640px){#heute .two.eq{grid-template-columns:1fr}}
.sa{margin:6px 0 0;font:500 12.5px/1.35 var(--sans);color:var(--mute)}.sa a{color:inherit}

/* epoch ridge: one card per epoch, single book on top, series below (Steve 13.12.: single volumes and whole series apart) */
.ridge{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;max-width:1180px;margin:26px auto 0;padding:0 20px}
.rc{display:block;text-decoration:none;background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:14px 12px 12px;text-align:center;cursor:pointer;font:inherit;color:inherit}
.rc:hover,.rc[aria-pressed=true]{border-color:var(--goldf)}.rc[aria-pressed=true]{box-shadow:0 0 0 1px var(--goldf) inset}
.rc .ey{font:600 11px/1.2 var(--mono);color:var(--mute);margin:0 0 8px}.rc .t1{font:800 19px/1.05 var(--disp);color:var(--gold);margin:0;overflow-wrap:anywhere;hyphens:auto}
.rc .v{font:600 12px/1.3 var(--mono);color:var(--mute);margin:4px 0 0}.rc .t2{font:700 13px/1.2 var(--sans);margin:10px 0 0;padding-top:8px;border-top:1px solid var(--line);overflow-wrap:anywhere;hyphens:auto}
.rc i.lb,.rc .t2 i{display:block;font:600 10px/1.2 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--mute);font-style:normal;margin-bottom:3px}.rc .t2.no{color:var(--mute);font-weight:600}
.meta{color:var(--mute);font-weight:400;font-size:12.5px}.vb{display:inline-block;font:700 11px/1 var(--mono);color:var(--on);background:var(--youf);border-radius:99px;padding:3px 7px;margin-left:6px;vertical-align:1px}
.list ol.qb li{padding:10px 0}.list .t span:first-child{min-width:0}.list ol.qb .t span.meta{white-space:normal;font:400 12.5px var(--sans);color:var(--mute)!important}.list ol.qb .t span.vb{color:var(--on)!important}
#sieger{padding:60px 0 10px}.rc{display:flex;flex-direction:column;justify-content:flex-start}.rc .t2{margin-top:auto}.rc .v{margin-bottom:10px}
#epoche .two.eq{grid-template-columns:1fr 1fr}#epoche .ld{text-align:center;margin:0 0 10px;color:var(--mute);font-size:13.5px}#epoche .ld b{color:var(--you)}
@media (max-width:1000px){.ridge{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:640px){.ridge{grid-template-columns:repeat(2,minmax(0,1fr));padding:0 14px}.ridge .rc:last-child{grid-column:span 2}.rc .t1{font-size:17px}#epoche .two.eq{grid-template-columns:1fr}}
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AllTimePeak.com – Welches Buch stand vorn? Einzelbücher und Reihen in sieben Epochen</title>
<meta name="description" content="Welches Buch hatte in seiner Zeit den größten Vorsprung vor allen anderen? Gemessen an den Wikipedia-Sprachversionen, Einzelbücher und Reihen getrennt, sieben Epochen. Aus offenen Daten.">
__ROBOTS__<meta property="og:title" content="AllTimePeak.com – Welches Buch stand vorn?"><meta property="og:description" content="Die am weitesten verbreiteten Bücher jeder Epoche, Einzelbücher und Reihen getrennt. Aus offenen Daten."><meta property="og:image" content="https://alltimepeak.com/og.png"><link rel="icon" href="/favicon.ico"><style>__FONTS____CSS__</style></head><body>
<header><div class="wrap"><a class="brand" href="/" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a>
<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a><a href="/history/" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" aria-current="page" id="aBk">Bücher</a><a href="/video-games/" id="aGm">Videospiele</a></nav>
<span class="sp"></span><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="tb" id="th" aria-label="Hell oder dunkel">☾</button></div></header>
<main id="m"></main>
<footer><a href="/impressum" id="fImp">Impressum</a><a href="/datenschutz" id="fDat">Datenschutz</a><p id="fSrc"></p><p class="dl"><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p></footer>
<script src="/books/b-data.js?v=__VD__"></script><script src="/books/b.js?v=__VJ__"></script></body></html>
"""

JS = r"""
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',ec='2000';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{
 ti:'AllTimePeak.com – Welches Buch stand vorn? Einzelbücher und Reihen in sieben Epochen',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',bk:'Bücher',imp:'Impressum',dat:'Datenschutz',
 kick:'BÜCHER · TOP 10 · EINZELBUCH UND REIHE',h1:'Welches Buch stand vorn?',
 sub:'Gemessen an der Zahl der Wikipedia-Sprachen mit einem Artikel über das Buch. Oben die Top 10 aller Zeiten, darunter jede Epoche.',
 gapB:'Verkäufe: nur als Randinfo',gapP:'Wie oft ein Buch verkauft oder gelesen wurde, zählt niemand offen. Wo ein Verlag selbst eine weltweite Zahl nennt, steht sie als Randinfo am Buch, mit Verlag und Stand, und ändert keinen Platz. Für alte Werke wie Bibel, Koran oder Don Quijote gibt es keine solche Zahl, viele wurden verschenkt. Angaben wie „fünf Milliarden Bibeln“ sind Schätzungen und stehen hier nicht.',sold:'verkauft',mio:'Mio.',over:'über',per:'laut',asof:'Stand',
 rH:'Nach Epochen',rL:'Ältere Bücher hatten mehr Zeit, in neue Sprachen zu wandern. Darum jede Epoche für sich, die Top 5.',sg:'Einzelbuch',sr:'Reihe',noS:'keine Reihe',
 eH:'Rangliste der Epoche',top10:'Platz 1–{n}',lead1:'Vorsprung auf Platz 2',lead0:'Vorsprung',ahead:'Vorsprung auf Platz 2',only:'einziges Werk der Epoche in dieser Liste',
 views:['Einzelne Bücher','Ganze Reihen'],vh:['auch einzelne Bände einer Reihe','mit Zahl der Bände'],short:'Nur {n} {w} aus dieser Zeit haben {m} oder mehr Wikimedia-Seiten, darum weniger als {k}.',tie:'Gleich viele Sprachen: Die Reihenfolge entscheiden die Wikipedia-Aufrufe der letzten 12 Monate (Dez. 2025 bis Nov. 2026, alle Sprachen).',wS:['Bücher','Reihen'],wp:'{n} Sprachen',vol:'{n} Bände',volOf:'Band von „{s}“',
 eN:'Wert: Zahl der Wikipedia-Sprachversionen mit einem Artikel über das Werk, Stand {d}. Jahr der Erstveröffentlichung; eine Reihe zählt ab ihrem ersten Band.',
 eSer:'Die Reihe zählt nur ihren eigenen Artikel, nie die Summe ihrer Bände.',
 tH:'Die Top 10 aller Zeiten',tL:'Einzelne Bücher und ganze Reihen getrennt, nie gemischt.',aLead:'Vorsprung von Platz 1 auf Platz 2',
 howH:'So wird gemessen',how:[
 '<b>Wert.</b> Wie viele Wikipedia-Sprachversionen haben einen Artikel über das Buch? Das misst, wie weit ein Buch heute in den Sprachen der Welt bekannt ist, nicht, wie oft es gelesen wurde. Gezählt werden nur Sprachausgaben der Wikipedia, nicht Wikiquote, Wikisource oder Commons.',
 '<b>Rangliste.</b> Oben alle Zeiten zusammen. Ältere Bücher hatten mehr Zeit, in neue Sprachen zu wandern. Darum steht darunter der Vergleich innerhalb jeder Epoche.','<b>Vorsprung.</b> Der Wert von Platz 1 geteilt durch den von Platz 2, in der Gesamtliste und je Epoche.',
 '<b>Einzelbuch oder Reihe.</b> Zwei Listen, nie vermischt. Ein Einzelbuch ist ein Werk in einem Buch; Bibel und Koran gehören dazu, ihre Teile (Bücher der Bibel, Testamente, Suren) zählen nicht einzeln. Eine Reihe ist in mehreren Bänden erschienen; die Zahl der Bände steht dabei, nach dem Wikipedia-Artikel der Reihe.',
 '<b>Welche Werke.</b> Alle Werke in Wikidata, die als Buch, literarisches Werk, Schrift oder Reihe eingetragen sind und mindestens 40 Wikimedia-Seiten haben ({n} Werke, {f} Teile in ihr Gesamtwerk eingegliedert). Keine Bücher und darum draußen: einzelne Gedichte, Märchen und Kurzgeschichten, Gesetze, Verträge und Erklärungen, Lexika, Comics und Manga. Die Liste der ausgeschlossenen Einträge steht mit Grund in den offenen Daten.',
 '<b>Jahre.</b> Erstveröffentlichung laut Wikidata. Wo Wikidata kein Jahr hat oder das Jahr einer späteren Ausgabe angibt, steht ein festes Jahr mit Quelle in einer offenen Tabelle (etwa die Bibel: Kanon im 4. Jahrhundert). {o} Werke ohne Jahr bleiben ungewertet.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES B1.0, 13.12.2026).'],
 limH:'Was das nicht zeigt',lim:['Verkaufszahlen und Leserzahlen als Wertung. Es gibt sie nicht offen; Verlagsangaben stehen nur als Randinfo da, nicht unabhängig geprüft.','Übersetzungen. Es gibt keine vollständige offene Zählung über alle Bücher.','Wikipedia bevorzugt alte, religiöse und westliche Werke und Schullektüre. Neue Bücher hatten weniger Zeit. Der Vergleich innerhalb der Epoche mildert das, hebt es aber nicht auf.','Wikidata hat Lücken und Fehler. Gefundene Fehler bei Jahren sind offen korrigiert, andere können bleiben.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Wikidata (CC0), Wikipedia-Sprachversionen, Abruf 13.12.2026. Jahre und Bandzahlen ergänzt aus der Wikipedia (CC BY-SA). Regel: RULES B1.0.'},
 en:{
 ti:'AllTimePeak.com – Which book stood ahead? Single books and series in seven epochs',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',imp:'Legal notice',dat:'Privacy',
 kick:'BOOKS · SINGLE BOOK AND SERIES · SEVEN EPOCHS',h1:'Which book stood ahead?',
 sub:'Measured by the number of Wikipedia languages with an article on the book. At the top the all-time top 10, below each epoch.',
 gapB:'Sales: side information only',gapP:'How often a book was sold or read is counted openly by nobody. Where a publisher itself gives a worldwide figure, it appears as side information on the book, with publisher and date, and changes no place. Old works such as the Bible, the Quran or Don Quixote have no such figure; many were given away. Figures such as “five billion Bibles” are estimates and do not appear here.',sold:'sold',mio:'m',over:'over',per:'per',asof:'as of',
 rH:'By epoch',rL:'Older books have had more time to travel into new languages. So each epoch on its own, the top 5.',sg:'Single book',sr:'Series',noS:'no series',
 eH:'Ranking of the epoch',top10:'places 1–{n}',lead1:'lead over number 2',lead0:'lead',ahead:'lead over number 2',only:'only work of the epoch in this list',
 views:['Single books','Whole series'],vh:['also single volumes of a series','with number of volumes'],short:'Only {n} {w} from this time have {m} or more Wikimedia pages, so fewer than {k}.',tie:'Same number of languages: the order is decided by Wikipedia page views of the last 12 months (Dec 2025 to Nov 2026, all languages).',wS:['books','series'],wp:'{n} languages',vol:'{n} volumes',volOf:'volume of “{s}”',
 eN:'Value: number of Wikipedia language editions with an article on the work, as of {d}. Year of first publication; a series counts from its first volume.',
 eSer:'A series counts only its own article, never the sum of its volumes.',
 tH:'The all-time top 10',tL:'Single books and whole series apart, never mixed.',aLead:'lead of number 1 over number 2',
 howH:'How it is measured',how:[
 '<b>Value.</b> How many Wikipedia language editions have an article on the book? This measures how widely a book is known in the languages of the world today, not how often it was read. Only Wikipedia language editions count, not Wikiquote, Wikisource or Commons.',
 '<b>Ranking.</b> At the top all times together. Older books have had more time to travel into new languages. That is why the comparison within each epoch stands below.','<b>Lead.</b> The value of number 1 divided by that of number 2, in the all-time list and per epoch.',
 '<b>Single book or series.</b> Two lists, never mixed. A single book is a work in one book; the Bible and the Quran are single books, and their parts (books of the Bible, testaments, surahs) are not counted on their own. A series was published in several volumes; its number of volumes is shown, as given in the series’ Wikipedia article.',
 '<b>Which works.</b> Every work in Wikidata entered as a book, literary work, writing or series with at least 40 Wikimedia pages ({n} works, {f} parts folded into their whole). Not books and therefore left out: single poems, fairy tales and short stories, laws, treaties and declarations, encyclopedias, comics and manga. The list of left-out entries, with reasons, is in the open data.',
 '<b>Years.</b> First publication according to Wikidata. Where Wikidata has no year or gives the year of a later edition, a fixed year with a source stands in an open table (such as the Bible: canon in the 4th century). {o} works without a year stay unranked.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES B1.0, 13 Dec 2026).'],
 limH:'What this does not show',lim:['Sales and readers as a ranking. They do not exist openly; publisher figures appear only as side information, not independently checked.','Translations. There is no complete open count across all books.','Wikipedia favours old, religious and Western works and school reading. New books have had less time. Comparing within an epoch softens this but does not remove it.','Wikidata has gaps and errors. Year errors found are corrected openly; others may remain.','A result is a model, not a proof.'],
 src:'Data: Wikidata (CC0), Wikipedia language editions, retrieved 13 Dec 2026. Years and volume counts added from Wikipedia (CC BY-SA). Rule: RULES B1.0.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s};
const xr=(a,b)=>{const r=b>0?a/b:0;return r<1.005?'=':num(r,r<10?2:0).replace(/[.,]?0+$/,'')+'×'};
const EP=Object.keys(Q.e),L=()=>lang==='de'?0:1;
const tl=w=>w[1+L()],au=w=>w[5+L()];
const yr=(y,c)=>y==null?'':(c?(lang==='de'?'um ':'c. '):'')+(y<0?(lang==='de'?Math.abs(y)+' v. Chr.':Math.abs(y)+' BC'):String(y));
const epn=k=>{const [a,b]=Q.e[k];return a==null?(lang==='de'?'bis 499':'to 499'):b==null?(lang==='de'?'ab '+a:'from '+a):a+'–'+b};
function sale(w){const t=T[lang],x=(Q.sales||{})[w[0]];if(!x)return '';const p=x[2].split('-');
 return `<p class="sa">${x[0]==='>'?t.over+' ':''}${x[1]} ${t.mio} ${t.sold} · ${t.per} <a href="${esc(x[5])}" rel="noopener">${esc(x[3])}</a>, ${t.asof} ${lang==='de'?p[1]+'/'+p[0]:p[0]+'-'+p[1]}</p>`}
const cut=(l,n)=>({l:l.slice(0,n),more:l.length>n?l.slice(n).filter(w=>w[4]===l[n-1][4]):[]});
const tie=c=>c.l.some((w,i)=>i&&w[4]===c.l[i-1][4])||c.more.length?`<p class="short">${T[lang].tie}</p>`:'';
function lst(l,i,n,ld){const t=T[lang],c=cut(l,n);return `<div class="list"><p class="sk">${t.views[i]}</p><p class="vh">${t.vh[i]}</p>${l.length?`<p class="ld">${ld}</p>`+bars(c.l)+tie(c):''}${l.length<n?`<p class="short">${l.length?fill(t.short,{n:l.length,w:t.wS[i],m:40,k:n}):t.noS}</p>`:''}</div>`}
function bars(list){const t=T[lang],mx=list[0][4];return `<ol class="qb rk">${list.map((w,i)=>`<li class="${i?'':'f'}"><span class="r">${i+1}</span><div><div class="t"><span>${esc(tl(w))}${w[7]?`<span class="vb">${fill(t.vol,{n:w[7]})}</span>`:''} <span class="meta">· ${yr(w[3],w[9])}${au(w)?' · '+esc(au(w)):''}${w[8]?' · '+fill(t.volOf,{s:esc(w[8][L()])}):''}</span></span><span>${w[4]}</span></div><div class="st"><i style="width:${Math.max(.5,100*w[4]/mx).toFixed(1)}%"></i></div>${sale(w)}</div></li>`).join('')}</ol>`}
function epoch(){const t=T[lang],E=Q.ep[ec];
 return `<div class="tabs" role="group">${EP.map(k=>`<button data-ec="${k}" aria-pressed="${ec===k}">${epn(k)}</button>`).join('')}</div>
 <div class="two eq">${[['single',0],['series',1]].map(([k,i])=>{const l=E[k];return lst(l,i,5,l[1]?`${t.lead1}: <b>${xr(l[0][4],l[1][4])}</b>`:t.only)}).join('')}</div>`}
const dr=(id,h,x)=>`<details class="dr" id="${id}"${OPEN[id]?' open':''}><summary>${h}</summary><div class="in">${x}</div></details>`,OPEN={};
document.addEventListener('toggle',e=>{const d=e.target;if(d.classList&&d.classList.contains('dr'))OPEN[d.id]=d.open},true);
const ul=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join('')}</ul>`;
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☀':'☾';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('aGm').textContent=lang==='de'?'Videospiele':'Video games';$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div></section>
 <section class="wrap" id="heute"><h2>${t.tH}</h2><p class="lead">${t.tL}</p><div class="two eq">${[['single',0],['series',1]].map(([k,i])=>{const l=Q.top[k];return lst(l,i,10,`${t.aLead}: <b>${xr(l[0][4],l[1][4])}</b>`)}).join('')}</div></section>
 <section class="wrap" id="epoche"><h2>${t.rH}</h2><p class="lead">${t.rL}</p>${epoch()}</section>
 <section class="wrap drs">${dr('d-how',t.howH,ul(t.how.map(x=>fill(x,{n:Q.n,f:Q.fold,o:Q.nod})).concat([fill(t.eN,{d:lang==='de'?'13.12.2026':'13 Dec 2026'})+' '+t.eSer])))}${dr('d-sales',t.gapB,`<p>${t.gapP}</p>`)}${dr('d-lim',t.limH,ul(t.lim))}</section>`}
document.addEventListener('click',e=>{const c=e.target.closest('[data-ec]');if(c){ec=c.dataset.ec;render();return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();
"""


def main():
    D = data()
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    import build_site as bs
    os.makedirs("site/books", exist_ok=True)
    dj = "const Q=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("site/books/b-data.js", "w", encoding="utf-8").write(dj)
    js = "/* global Q -- defined in b-data.js, loaded first */\n" + JS
    open("site/books/b.js", "w", encoding="utf-8").write(js)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS + BAND).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js)))
    open("site/books/index.html", "w", encoding="utf-8").write(page)
    print("books page:", D["n"], "works,", D["fold"], "folded,", D["nod"], "without year")


if __name__ == "__main__":
    main()
