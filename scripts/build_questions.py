"""AllTimePeak.com /questions/ (rules Q1.0, RULES.md section Questions): builds site/questions/index.html, q-data.js and q.js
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


def data():
    books = {}
    for r in rd("questions_books_q1"):
        if int(r["rank"]) <= TOP_BOOKS:
            books.setdefault(r["lang"], {}).setdefault(r["epoch"], []).append([r["question"], float(r["per_million"])])
    for lang in books:
        assert set(books[lang]) == set(EPOCHS), (lang, books[lang].keys())
    chats = {}
    for r in rd("questions_chats_q1"):
        c = chats.setdefault(r["lang"], {"top": [], "q": int(r["questions_total"]), "u": int(r["users_total"])})
        if int(r["rank"]) <= TOP_CHATS:
            c["top"].append([r["question"], int(r["users"])])
    search = {}
    for r in rd("questions_search_q1"):
        s = search.setdefault(r["lang"], {"terms": [], "from": r["from"], "to": r["to"]})
        s["terms"].append([r["term"], float(r["mean_interest"]), r["origin"]])
    for s in search.values():
        s["terms"].sort(key=lambda t: -t[1])
    return {"b": books, "e": {k: [int(k), v] for k, v in EPOCH_END.items()}, "c": chats, "s": search}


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
header{position:sticky;top:0;z-index:20;background:var(--hdr);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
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
.views button{border:0;background:none;padding:8px 14px;border-radius:999px;font:600 14px/1 var(--sans)}.views button[aria-pressed=true]{background:var(--gold);color:var(--on)}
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
.note{color:var(--mute);font-size:14px;margin:12px auto 0;max-width:760px;text-align:center}
.how{max-width:760px;margin:0 auto}.how li{margin:0 0 10px}
footer{padding:40px 0 60px;color:var(--mute);font-size:14px;text-align:center}footer a{margin:0 8px}footer p{max-width:760px;margin:10px auto}
@media (max-width:900px){.eps{grid-template-columns:repeat(2,minmax(0,1fr))}.eps .ep:last-child{grid-column:span 2}}
@media (max-width:640px){nav.area a{padding:7px 9px;font-size:13px}.brand span{display:none}.wins{gap:8px}.wins a{padding:12px 10px}.wins b{font-size:15px}.wins span{font-size:12px}.lead2{grid-template-columns:1fr}.ep{padding:12px 10px 8px}.ep h3{font-size:19px}ol.qb .t{font-size:13.5px}
 .gap{grid-template-columns:1fr;text-align:center}.gap .q{grid-row:auto}.list{padding:10px 14px}}
@media (max-width:480px){header .wrap{gap:6px;padding:0 10px}nav.area{margin-left:2px;gap:0}nav.area a{padding:7px 6px!important;font-size:12.5px!important}.tb{padding:7px 8px;font-size:12px}.brand svg{width:26px}}
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AllTimePeak.com – Welche Frage stand vorn? Fragen in Büchern, KI-Chats und Suche</title>
<meta name="description" content="Welche Frage hatte in ihrer Zeit den größten Vorsprung vor allen anderen? Drei Fenster aus offenen Daten: Bücher seit 1800, KI-Chats, Websuche. Das Gesprochene bleibt eine offene Lücke.">
__ROBOTS__<meta property="og:title" content="AllTimePeak.com – Welche Frage stand vorn?"><meta property="og:description" content="Die meistgestellten Fragen in Büchern seit 1800, an KI-Chats und in der Websuche, jedes Fenster für sich. Aus offenen Daten."><meta property="og:image" content="https://alltimepeak.com/og.png"><link rel="icon" href="/favicon.ico"><style>__FONTS____CSS__</style></head><body>
<header><div class="wrap"><a class="brand" href="/" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a>
<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a><a href="/history/" id="aHist">Geschichte</a><a href="/questions/" aria-current="page" id="aQ">Fragen</a></nav>
<span class="sp"></span><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="tb" id="th" aria-label="Hell oder dunkel">☾</button></div></header>
<main id="m"></main>
<footer><a href="/impressum.html" id="fImp">Impressum</a><a href="/datenschutz.html" id="fDat">Datenschutz</a><p id="fSrc"></p><p class="dl"><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p></footer>
<script src="/questions/q-data.js?v=__VD__"></script><script src="/questions/q.js?v=__VJ__"></script></body></html>
"""

JS = r"""
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',bc=null,cc=null;
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{
 ti:'AllTimePeak.com – Welche Frage stand vorn? Fragen in Büchern, KI-Chats und Suche',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',imp:'Impressum',dat:'Datenschutz',
 kick:'FRAGEN · DREI FENSTER',h1:'Welche Frage stand vorn?',
 sub:'Welche Frage hatte in ihrer Zeit den größten Vorsprung vor allen anderen? Gemessen wird, was Menschen aufgeschrieben haben, in drei Fenstern. Jedes steht für sich, nichts wird zusammengezählt.',
 gapB:'Die größte Lücke: das Gesprochene',gapP:'Die meisten Fragen fallen am Küchentisch, im Büro, im Bett und werden nirgends gespeichert. Ob „Was gibt’s zu essen?“ dort vorn liegt, kann niemand messen. Darum steht es hier nicht als Ergebnis.',
 w:[['Bücher','1800 bis 2019','#buecher'],['KI-Chats','2023 bis 2024','#chats'],['Websuche','2004 bis heute','#suche']],
 bH:'Bücher',bL:'Ganze Fragesätze aus ein bis drei Wörtern, je Epoche neu gesucht. Bücher sind meist Romane: Das ist Dialog, den Autoren schreiben, nicht Sprache von der Straße.',
 en:'Englische Bücher',de:'Deutsche Bücher',chEn:'Englisch',chDe:'Deutsch',
 lead:'Vorn {a} bis {b}',ahead:'Vorsprung auf Platz 2',streak:'Vorn in {k} von {n} Epochen seit 1800.',before:'Davor vorn: {q} ({a} bis {b}).',bN:'Werte: Vorkommen je Million Wortfolgen gleicher Länge, Schnitt der Jahre. „Is there objection?“ stammt aus gedruckten Parlamentsprotokollen, auch das sind Bücher im Korpus.',
 cH:'KI-Chats',cL:'Die erste Frage, mit der Menschen ein Gespräch mit einem Chatbot beginnen. Gezählt werden verschiedene Nutzer, nicht Nachrichten.',
 cK:'Erste Frage an die Maschine',users:'{n} Nutzer',small:'Auf Deutsch ist die Menge klein: {n} Nutzer mit einer kurzen Frage. Das Ergebnis ist darum wacklig.',
 cTot:'{q} verschiedene Fragen von {u} Nutzern. WildChat, April 2023 bis April 2024.',
 sH:'Websuche',sL:'Google zeigt keine Rangliste aller Suchen, nur das relative Interesse an Begriffen, die man vorgibt. Darum ist die Suche hier eine Gegenprobe: die Spitzenfragen aus Büchern und Chats und die Vermutung „Essen“ im direkten Vergleich.',
 sK:'Gegenprobe in der Suche',sN:'Relatives Interesse, Schnitt der Monate {a} bis {b}, weltweit. Der stärkste Begriff = 100. Google vergleicht höchstens fünf Begriffe auf einmal, darum steht die Vermutung in jeder Abfrage als Anker.',hyp:'Vermutung',fromB:'aus Büchern',fromC:'aus Chats',sNone:'Die Gegenprobe in der Websuche folgt.',
 howH:'So wird gemessen',how:[
 '<b>Vorsprung.</b> Wie bei Sport und Geschichte zählt der Abstand zum Rest der eigenen Zeit: der Wert der ersten Frage geteilt durch den der zweiten. Es gibt keine Liste über alle Zeiten.',
 '<b>Drei Fenster, nie addiert.</b> Bücher, Chats und Suche zählen verschiedene Menschen, Jahre und Arten zu schreiben. Jedes Fenster steht für sich.',
 '<b>Bücher.</b> Google Books Ngram, Korpus 2019. Eine Frage ist ein ganzer Satz aus ein bis drei Wörtern mit Fragezeichen. Längere Sätze wie „Wie spät ist es?“ sind im Korpus nicht als ganzer Satz zählbar (er endet bei fünf Bausteinen). Gesucht wird mit festen Fragewörtern, je Epoche neu. Wert: Anteil an allen Wortfolgen gleicher Länge, Schnitt der Jahre, je Million.',
 '<b>KI-Chats.</b> WildChat-1M (Allen Institute for AI): rund 838.000 echte Gespräche mit einem frei zugänglichen Chatbot. Gezählt wird die erste Nachricht, wenn sie eine Frage aus höchstens 12 Wörtern ist, und jeder Nutzer nur einmal.',
 '<b>Websuche.</b> Google Trends liefert nur relative Werte von 0 bis 100 für vorgegebene Begriffe. Geschlossene Schätzungen von Suchvolumen aus SEO-Werkzeugen werden nicht verwendet.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES Q1.0, 13.12.2026). Auffrischung einmal im Jahr.'],
 limH:'Was das nicht zeigt',lim:['Das Gesprochene. Es ist der größte Teil aller Fragen und wird nirgends gespeichert.','Bücher sind gedruckte Sprache, vor allem Romane, und überwiegend aus Europa und Nordamerika.','Die Chat-Daten stammen von einem einzigen Dienst und vor allem von technisch interessierten Menschen. Sie sind nicht die Welt.','Suchmaschinen zeigen, was Menschen Maschinen fragen, nicht was sie Menschen fragen. Ein Suchbegriff wie „why not“ trifft auch Titel von Liedern oder Filmen.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Google Books Ngram Viewer (frei nutzbar mit Quellenangabe, books.google.com/ngrams), WildChat-1M (Allen Institute for AI, ODC-BY), Data source: Google Trends. Abruf 13.12.2026. Regeln: RULES Q1.0.'},
 en:{
 ti:'AllTimePeak.com – Which question stood ahead? Questions in books, AI chats and search',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',imp:'Legal notice',dat:'Privacy',
 kick:'QUESTIONS · THREE WINDOWS',h1:'Which question stood ahead?',
 sub:'Which question pulled furthest ahead of all others in its time? What is measured is what people wrote down, in three windows. Each stands on its own; nothing is added up.',
 gapB:'The biggest gap: the spoken word',gapP:'Most questions are asked at the table, at work, at home, and are stored nowhere. Whether “What’s for dinner?” leads there, nobody can measure. So it does not appear here as a result.',
 w:[['Books','1800 to 2019','#buecher'],['AI chats','2023 to 2024','#chats'],['Web search','2004 to today','#suche']],
 bH:'Books',bL:'Whole question sentences of one to three words, searched again for every epoch. Books are mostly novels: this is dialogue written by authors, not speech from the street.',
 en:'English books',de:'German books',chEn:'English',chDe:'German',
 lead:'Ahead {a} to {b}',ahead:'lead over number 2',streak:'Ahead in {k} of {n} epochs since 1800.',before:'Ahead before: {q} ({a} to {b}).',bN:'Values: occurrences per million word sequences of the same length, mean of the years. “Is there objection?” comes from printed parliamentary records, which are books in the corpus too.',
 cH:'AI chats',cL:'The first question people open a conversation with a chatbot with. Distinct users are counted, not messages.',
 cK:'First question to the machine',users:'{n} users',small:'In German the sample is small: {n} users with a short question. The result is shaky.',
 cTot:'{q} distinct questions from {u} users. WildChat, April 2023 to April 2024.',
 sH:'Web search',sL:'Google shows no ranking of all searches, only the relative interest in terms one names. So search is a cross-check here: the leading questions from books and chats and the hypothesis “food” side by side.',
 sK:'Cross-check in search',sN:'Relative interest, mean of the months {a} to {b}, worldwide. Strongest term = 100. Google compares at most five terms at once, so the hypothesis is the anchor in every query.',hyp:'hypothesis',fromB:'from books',fromC:'from chats',sNone:'The cross-check in web search follows.',
 howH:'How it is measured',how:[
 '<b>Lead.</b> As in sport and history, what counts is the distance to the rest of its own time: the value of the first question divided by that of the second. There is no all-time list.',
 '<b>Three windows, never added.</b> Books, chats and search count different people, years and kinds of writing. Each window stands on its own.',
 '<b>Books.</b> Google Books Ngram, 2019 corpus. A question is a whole sentence of one to three words ending in a question mark. Longer sentences such as “What time is it?” cannot be counted as whole sentences (the corpus stops at five tokens). The search uses fixed question words, again for every epoch. Value: share of all word sequences of the same length, mean of the years, per million.',
 '<b>AI chats.</b> WildChat-1M (Allen Institute for AI): about 838,000 real conversations with a freely available chatbot. The first message counts if it is a question of at most 12 words, and each user only once.',
 '<b>Web search.</b> Google Trends gives only relative values from 0 to 100 for named terms. Closed estimates of search volume from SEO tools are not used.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES Q1.0, 13 Dec 2026). Refreshed once a year.'],
 limH:'What this does not show',lim:['The spoken word. It is most of all questions and is stored nowhere.','Books are printed language, mostly novels, and mostly from Europe and North America.','The chat data come from a single service and mostly from technically minded people. They are not the world.','Search engines show what people ask machines, not what they ask each other. A term such as “why not” also matches titles of songs or films.','A result is a model, not a proof.'],
 src:'Data: Google Books Ngram Viewer (free to use with credit, books.google.com/ngrams), WildChat-1M (Allen Institute for AI, ODC-BY), Data source: Google Trends. Retrieved 13 Dec 2026. Rules: RULES Q1.0.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s},
 int=n=>n.toLocaleString(lang==='de'?'de-DE':'en-GB'),cap=s=>s.charAt(0).toUpperCase()+s.slice(1);
const qs=s=>esc(s.replace(/ \?$/,'?'));
const ratio=(a,b)=>b>0?a/b:0,xr=(a,b)=>{const r=ratio(a,b);return r<1.01?'=':num(r,r<10?1:0)+'×'};
function bars(list,f,cls){const mx=list[0][1];return `<ol class="qb ${cls||''}">${list.map((r,i)=>`<li class="${i?'':'f'}">${cls==='rk'?`<span class="r">${i+1}</span>`:''}<div><div class="t"><span>${f(r[0])}</span><span>${r.v}</span></div><div class="st"><i style="width:${(100*r[1]/mx).toFixed(1)}%"></i></div></div></li>`).join('')}</ol>`}
function books(){const t=T[lang],B=Q.b[bc],E=Object.keys(Q.e),le=E[E.length-1],top=B[le][0][0],st=E.filter(e=>B[e][0][0]===top),pre=E.filter(e=>B[e][0][0]!==top);
 const L=E.map(e=>{const l=B[e];return `<div class="ep"><h3>${Q.e[e][0]}–${Q.e[e][1]}</h3><p class="lx">${qs(l[0][0])} · ${xr(l[0][1],l[1][1])}</p>${bars(l.map(r=>Object.assign([r[0],r[1]],{v:num(r[1],2)})),qs)}</div>`}).join('');
 const before=pre.length?' '+fill(t.before,{q:[...new Set(pre.map(e=>qs(B[e][0][0])))].join(', '),a:Q.e[pre[0]][0],b:Q.e[pre[pre.length-1]][1]}):'';
 return `<div class="views">${['en','de'].map(k=>`<button data-bc="${k}" aria-pressed="${bc===k}">${t[k]}</button>`).join('')}</div>
 <div class="lead2"><div class="lc"><p class="k">${fill(t.lead,{a:Q.e[le][0],b:Q.e[le][1]}).toUpperCase()}</p><p class="big">${qs(top)}</p><p>${fill(t.streak,{k:st.length,n:E.length})}${before}</p></div>
 <div class="lc"><p class="x">${xr(B[le][0][1],B[le][1][1])}<small>${t.ahead} (${qs(B[le][1][0])})</small></p></div></div>
 <div class="eps">${L}</div><p class="note">${bc==='en'?t.bN:t.bN.split('. ')[0]+'.'}</p>`}
function chats(){const t=T[lang],C=Q.c[cc],l=C.top;
 return `<div class="views"><button data-cc="en" aria-pressed="${cc==='en'}">${t.chEn}</button><button data-cc="de" aria-pressed="${cc==='de'}">${t.chDe}</button></div>
 <div class="lead2"><div class="lc"><p class="k">${t.cK.toUpperCase()}</p><p class="big">„${esc(cap(l[0][0]))}“</p><p>${fill(t.users,{n:int(l[0][1])})}</p></div>
 <div class="lc"><p class="x">${xr(l[0][1],l[1][1])}<small>${t.ahead} („${esc(cap(l[1][0]))}“)</small></p></div></div>
 <div class="list">${bars(l.map(r=>Object.assign([r[0],r[1]],{v:int(r[1])})),s=>esc(cap(s)),'rk')}</div>
 <p class="note">${fill(t.cTot,{q:int(C.q),u:int(C.u)})}${l[0][1]<50?' '+fill(t.small,{n:int(C.u)}):''}</p>`}
function search(){const t=T[lang],S=Q.s[lang]||Q.s.en;if(!S)return `<p class="note">${t.sNone}</p>`;const l=S.terms,mx=l[0][1],o={b:t.fromB,c:t.fromC,h:t.hyp};
 return `<div class="list">${bars(l.map(r=>Object.assign([r[0],100*r[1]/mx],{v:100*r[1]/mx<1?'<1':num(100*r[1]/mx,0)})),s=>{const r=l.find(x=>x[0]===s);return esc(s)+` <small style="color:var(--mute);font-weight:400">· ${o[r[2]]}</small>`},'rk')}</div>
 <p class="note">${fill(t.sN,{a:S.from,b:S.to})}</p>`}
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 if(!bc)bc=lang;if(!cc)cc=Q.c[lang]&&Q.c[lang].top[0][1]>=50?lang:'en';
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☾':'☀';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum.html':'/en/legal.html';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz.html':'/en/privacy.html';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p>
 <div class="gap"><span class="q">?</span><b>${t.gapB}</b><p>${t.gapP}</p></div>
 <div class="wins">${t.w.map((w,i)=>`<a href="${w[2]}"><span class="n">${i+1}</span><b>${w[0]}</b><span>${w[1]}</span></a>`).join('')}</div></section>
 <section class="wrap" id="buecher"><h2>${t.bH}</h2><p class="lead">${t.bL}</p>${books()}</section>
 <section class="wrap" id="chats"><h2>${t.cH}</h2><p class="lead">${t.cL}</p>${chats()}</section>
 <section class="wrap" id="suche"><h2>${t.sH}</h2><p class="lead">${t.sL}</p>${search()}</section>
 <section class="wrap how"><h2>${t.howH}</h2><ul>${t.how.map(x=>`<li>${x}</li>`).join('')}</ul><h2 style="margin-top:40px">${t.limH}</h2><ul>${t.lim.map(x=>`<li>${x}</li>`).join('')}</ul></section>`}
document.addEventListener('click',e=>{const b=e.target.closest('[data-bc]');if(b){bc=b.dataset.bc;const y=scrollY;render();scrollTo(0,y);return}
 const c=e.target.closest('[data-cc]');if(c){cc=c.dataset.cc;const y=scrollY;render();scrollTo(0,y);return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;bc=null;cc=null;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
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
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js)))
    open("site/questions/index.html", "w", encoding="utf-8").write(page)
    print("questions page:", {k: len(v) for k, v in D["b"].items()}, "epochs;", {k: len(v["top"]) for k, v in D["c"].items()}, "chat questions;",
          {k: len(v["terms"]) for k, v in D["s"].items()}, "search terms")


if __name__ == "__main__":
    main()
