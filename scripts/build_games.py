"""AllTimePeak.com /video-games/ (rule V1.0 draft, RULES.md section Video games): builds site/video-games/index.html, g-data.js and g.js
from data/raw/games/games_top_<date>.json (Wikidata, retrieved in a browser; the build container cannot reach wikidata.org).
Two lists per epoch, never mixed: single games and series. Sales: publisher figures as side information only (V4). Same page system as /books/.
Usage: python3 scripts/build_games.py (served at /video-games/ since 2026-12-15; /games/ redirects there, site/_redirects)"""
import csv, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_books as bb

RAW = "data/raw/games/games_top_2026-12-15.json"
EPOCHS = [("1950", None, 1979), ("1980", 1980, 1989), ("1990", 1990, 1999), ("2000", 2000, 2009), ("2010", 2010, 2019), ("2020", 2020, None)]
TOP_ALL = 10
SALES = "data/raw/games/sales.csv"  # V4: publisher figures, side info only, never ranked
MIN_FIELD = 5   # V3: a lead is shown only when the epoch's list has at least this many entries


def data():
    d = json.load(open(RAW, encoding="utf-8"))
    # w = [id, title_de, title_en, year, wikipedias, -, -, games_in_series, franchise_flag, 0]
    g = lambda r: [r[0], r[2] or r[1], r[1], r[3], r[4], "", "", 0, 0, 0]
    s = lambda r: [r[0], bb.NAMES.get(r[2], r[2]) or r[1], r[1], r[3], r[4], "", "", r[5], r[6], 0]
    ep = {k: {"single": [g(r) for r in d["g"][k]], "series": [s(r) for r in d["s"][k]]} for k, _, _ in EPOCHS}
    pv = bb.views()
    for k in ep:
        for kind in ep[k]:
            bb.untie(ep[k][kind], pv, 5)
    allg = sorted((w for k in ep for w in ep[k]["single"]), key=lambda w: -w[4])
    alls = sorted((w for k in ep for w in ep[k]["series"]), key=lambda w: -w[4])
    # V3a: the all-time lists are complete only above the lowest per-epoch cut-off of the stored top 10s
    cut = lambda kind: max(d[kind][k][-1][4] for k in d[kind] if len(d[kind][k]) == 10)
    assert allg[TOP_ALL - 1][4] > cut("g") and alls[TOP_ALL - 1][4] > cut("s"), "all-time top list would be incomplete"
    allg, alls = bb.untie(allg, pv, TOP_ALL), bb.untie(alls, pv, TOP_ALL)
    return {"e": {k: [a, b] for k, a, b in EPOCHS}, "ep": ep, "all": {"single": allg[:TOP_ALL + 3], "series": alls[:TOP_ALL + 3]}, "cnt": d["cnt"], "n": d["n"], "min": MIN_FIELD, "date": d["stand"], "sales": sales()}


def sales():
    """V4: {qid: [prefix, million units, as_of, publisher, count, url]}; count 'free' = free to play, no sales."""
    out = {}
    for r in csv.DictReader(open(SALES, encoding="utf-8")):
        assert r["count"] in ("sold", "sold-in", "shipped", "free"), r
        assert r["count"] == "free" or (r["units_m"] and r["as_of"] and r["publisher"] and r["url"].startswith("https://")), r
        out[r["qid"]] = [r["prefix"], float(r["units_m"]) if r["units_m"] else 0, r["as_of"], r["publisher"], r["count"], r["url"]]
    return out


CSS = bb.CSS.replace("repeat(7,minmax(0,1fr))", "repeat(6,minmax(0,1fr))").replace(
    "@media (max-width:1000px){.ridge{grid-template-columns:repeat(4,minmax(0,1fr))}}", "@media (max-width:1000px){.ridge{grid-template-columns:repeat(3,minmax(0,1fr))}}").replace(
    ".ridge .rc:last-child{grid-column:span 2}", "") + "#alle .two.eq{grid-template-columns:1fr 1fr}@media (max-width:640px){#alle .two.eq{grid-template-columns:1fr}}\n.fr{display:inline-block;font:700 10px/1 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--mute);border:1px solid var(--line);border-radius:99px;padding:3px 6px;margin-left:6px;vertical-align:1px}\n@media (max-width:640px){nav.area{min-width:0;flex:1 1 auto;overflow-x:auto;scrollbar-width:none;-webkit-mask:linear-gradient(90deg,#000 88%,transparent)}nav.area::-webkit-scrollbar{display:none}nav.area a{flex:none}}\n"
BAND = bb.BAND.replace("/img/books-", "/img/games-")
NAV = ('<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a>'
       '<a href="/history/" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a>'
       '<a href="/video-games/" aria-current="page" id="aGm">Videospiele</a></nav>')
HTML = re.sub(r'<nav class="area".*?</nav>', NAV, bb.HTML, flags=re.S).replace("/books/b-data.js", "/video-games/g-data.js").replace("/books/b.js", "/video-games/g.js")
HTML = HTML.replace("<title>AllTimePeak.com – Welches Buch stand vorn? Einzelbücher und Reihen in sieben Epochen</title>",
                    "<title>AllTimePeak.com – Welches Videospiel stand vorn? Spiele und Reihen in sechs Epochen</title>")
HTML = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Welches Videospiel hatte in seiner Zeit den größten Vorsprung vor allen anderen? Gemessen an den Wikipedia-Sprachversionen, Spiele und Reihen getrennt, sechs Epochen. Aus offenen Daten.">', HTML)
HTML = re.sub(r'<meta property="og:title" content="[^"]*"><meta property="og:description" content="[^"]*">',
              '<meta property="og:title" content="AllTimePeak.com – Welches Videospiel stand vorn?"><meta property="og:description" content="Die am weitesten verbreiteten Videospiele jeder Epoche, Spiele und Reihen getrennt. Aus offenen Daten.">', HTML)

JS = r"""
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',ec='2000';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{
 ti:'AllTimePeak.com – Welches Videospiel stand vorn? Spiele und Reihen in sechs Epochen',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',bk:'Bücher',gm:'Videospiele',imp:'Impressum',dat:'Datenschutz',
 kick:'VIDEOSPIELE · TOP 10 · SPIEL UND REIHE',h1:'Welches Videospiel stand vorn?',
 sub:'Gemessen an der Zahl der Wikipedia-Sprachen mit einem Artikel über das Spiel. Oben die Top 10 aller Zeiten, darunter jede Epoche.',
 gapB:'Verkäufe: nur als Randinfo',gapP:'Verkaufszahlen melden nur die Hersteller selbst, jeder anders gezählt: ausgelieferte Stück, verkaufte Stück, mit oder ohne Downloads und Bündel. Darum stehen sie nur als Randinfo am Spiel, mit Hersteller und Stand, und ändern keinen Platz. Kostenlose Spiele haben keine Verkäufe. Fehlt eine Zahl, gibt es keine aktuelle Herstellerangabe.',
 sold:'verkauft',shipped:'ausgeliefert',soldin:'an den Handel verkauft',free:'kostenlos, keine Verkäufe',mio:'Mio.',over:'über',approx:'fast',per:'laut',asof:'Stand',
 srcH:'Quellen der Verkaufszahlen',
 aH:'Die Top 10 aller Zeiten',aL:'Einzelne Spiele und ganze Reihen getrennt, nie gemischt. Verkäufe nur, wo der Hersteller sie selbst nennt.',aLead:'Vorsprung von Platz 1 auf Platz 2',rH:'Nach Epochen',rL:'Ältere Spiele hatten mehr Zeit, in neue Sprachen zu wandern. Darum jede Epoche für sich, die Top 5.',sg:'Spiel',sr:'Reihe',noS:'noch keine Reihe',
 eH:'Rangliste der Epoche',top10:'Platz 1–{n}',lead1:'Vorsprung auf Platz 2',lead0:'Vorsprung',few:'zu wenige Reihen für einen Vorsprung',
 views:['Einzelne Spiele','Ganze Reihen'],vh:['auch einzelne Teile einer Reihe','mit Zahl der Spiele'],short:'Nur {n} {w} aus dieser Zeit haben {m} oder mehr Wikimedia-Seiten, darum weniger als {k}.',tie:'Gleich viele Sprachen: Die Reihenfolge entscheiden die Wikipedia-Aufrufe der letzten 12 Monate (Dez. 2025 bis Nov. 2026, alle Sprachen).',wS:['Spiele','Reihen'],wp:'{n} Sprachen',vol:'{n} Spiele',fr:'Franchise',
 eN:'Wert: Zahl der Wikipedia-Sprachversionen mit einem Artikel über das Spiel, Stand {d}. Jahr der Erstveröffentlichung; eine Reihe zählt ab ihrem ersten Spiel.',
 eSer:'Die Reihe zählt nur ihren eigenen Artikel, nie die Summe ihrer Spiele. „Franchise“: begann als Spiel und lebt heute auch in Filmen, Serien oder Karten weiter.',
 howH:'So wird gemessen',how:[
 '<b>Wert.</b> Wie viele Wikipedia-Sprachversionen haben einen Artikel über das Spiel? Das misst, wie weit ein Spiel heute in den Sprachen der Welt bekannt ist, nicht, wie oft es gekauft oder gespielt wurde.',
 '<b>Rangliste.</b> Oben alle Zeiten zusammen. Ältere Spiele hatten mehr Zeit, in neue Sprachen zu wandern, ganz neue weniger. Darum steht darunter zusätzlich der Vergleich innerhalb jeder Epoche.','<b>Vorsprung.</b> Der Wert von Platz 1 geteilt durch den von Platz 2, in der Gesamtliste und je Epoche. Je Epoche erst ab {m} Einträgen in einer Liste.',
 '<b>Spiel oder Reihe.</b> Zwei Listen, nie vermischt. Doppeleditionen wie Pokémon Rot und Blau zählen als ein Spiel. Reihen mit eigener Unterreihe (Super Mario, Mario Kart) zählen einmal, unter der ganzen Reihe.',
 '<b>Welche Spiele.</b> Alle Einträge in Wikidata, die als Videospiel eingetragen sind und mindestens 30 Wikimedia-Seiten haben ({g} Spiele, {s} Reihen). Erweiterungen, Neuauflagen, Webseiten und Apps ohne Spiel sind draußen.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES V1.0, 15.12.2026).'],
 limH:'Was das nicht zeigt',lim:['Verkäufe und Spielerzahlen als Wertung. Es gibt sie nicht offen und vergleichbar; Herstellerangaben stehen nur als Randinfo da, nicht unabhängig geprüft.','Wikipedia bevorzugt westliche und japanische Spiele und Spiele mit Fangemeinde; Spiele aus China und Korea sind schwächer vertreten. Ganz neue Spiele hatten weniger Zeit.','Wikidata hat Lücken und Fehler. Gefundene Fehler bei Jahren sind offen korrigiert, andere können bleiben.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Wikidata (CC0), Wikipedia-Sprachversionen, Abruf 15.12.2026. Regel: RULES V1.0. Verkäufe: Herstellerangaben, siehe Quellen.'},
 en:{
 ti:'AllTimePeak.com – Which video game stood ahead? Games and series in six epochs',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',gm:'Video games',imp:'Legal notice',dat:'Privacy',
 kick:'VIDEO GAMES · TOP 10 · GAME AND SERIES',h1:'Which video game stood ahead?',
 sub:'Measured by the number of Wikipedia languages with an article on the game. At the top the all-time top 10, below each epoch.',
 gapB:'Sales: side information only',gapP:'Sales are reported only by the publishers themselves, each counting differently: units shipped, units sold, with or without downloads and bundles. So they appear only as side information on the game, with publisher and date, and change no place. Free games have no sales. Where a figure is missing, there is no current publisher statement.',
 sold:'sold',shipped:'shipped',soldin:'sold in',free:'free to play, no sales',mio:'m',over:'over',approx:'almost',per:'per',asof:'as of',
 srcH:'Sources of the sales figures',
 aH:'The all-time top 10',aL:'Single games and whole series apart, never mixed. Sales only where the publisher itself states them.',aLead:'lead of number 1 over number 2',rH:'By epoch',rL:'Older games have had more time to travel into new languages. So each epoch on its own, the top 5.',sg:'Game',sr:'Series',noS:'no series yet',
 eH:'Ranking of the epoch',top10:'places 1–{n}',lead1:'lead over number 2',lead0:'lead',few:'too few series for a lead',
 views:['Single games','Whole series'],vh:['also single parts of a series','with number of games'],short:'Only {n} {w} from this time have {m} or more Wikimedia pages, so fewer than {k}.',tie:'Same number of languages: the order is decided by Wikipedia page views of the last 12 months (Dec 2025 to Nov 2026, all languages).',wS:['games','series'],wp:'{n} languages',vol:'{n} games',fr:'Franchise',
 eN:'Value: number of Wikipedia language editions with an article on the game, as of {d}. Year of first release; a series counts from its first game.',
 eSer:'A series counts only its own article, never the sum of its games. “Franchise”: began as a game and today also lives on in films, shows or cards.',
 howH:'How it is measured',how:[
 '<b>Value.</b> How many Wikipedia language editions have an article on the game? This measures how widely a game is known in the languages of the world today, not how often it was bought or played.',
 '<b>Ranking.</b> At the top all times together. Older games have had more time to travel into new languages, brand-new ones less. That is why the comparison within each epoch stands below as well.','<b>Lead.</b> The value of number 1 divided by that of number 2, in the all-time list and per epoch. Per epoch only from {m} entries in a list.',
 '<b>Game or series.</b> Two lists, never mixed. Paired editions such as Pokémon Red and Blue count as one game. Series with their own sub-series (Super Mario, Mario Kart) count once, under the whole series.',
 '<b>Which games.</b> Every entry in Wikidata entered as a video game with at least 30 Wikimedia pages ({g} games, {s} series). Expansions, re-releases, websites and apps without a game are left out.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES V1.0, 15 Dec 2026).'],
 limH:'What this does not show',lim:['Sales and player numbers as a ranking. They do not exist openly and comparably; publisher figures appear only as side information, not independently checked.','Wikipedia favours Western and Japanese games and games with a fan base; games from China and Korea are less well covered. Brand-new games have had less time.','Wikidata has gaps and errors. Year errors found are corrected openly; others may remain.','A result is a model, not a proof.'],
 src:'Data: Wikidata (CC0), Wikipedia language editions, retrieved 15 Dec 2026. Rule: RULES V1.0. Sales: publisher figures, see sources.'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s};
const xr=(a,b)=>{const r=b>0?a/b:0;return r<1.005?'=':num(r,r<10?2:0).replace(/[.,]?0+$/,'')+'×'};
const EP=Object.keys(Q.e),L=()=>lang==='de'?0:1,tl=w=>w[1+L()];
const epn=k=>{const [a,b]=Q.e[k];return a==null?(lang==='de'?'bis 1979':'to 1979'):b==null?(lang==='de'?'ab '+a:'from '+a):(lang==='de'?a+'er':a+'s')};
const lead=(l,k)=>l.length>1&&Q.cnt[l===Q.ep[k].single?'g':'s'][k]>=Q.min;
const ym=d=>{const p=d.split('-');return p.length>2?(lang==='de'?p[2]+'.'+p[1]+'.'+p[0]:p[0]+'-'+p[1]+'-'+p[2]):(lang==='de'?p[1]+'/'+p[0]:p[0]+'-'+p[1])};
const units=x=>(x[0]==='>'?T[lang].over+' ':x[0]==='≈'?T[lang].approx+' ':'')+num(x[1],x[1]%1?1:0)+' '+T[lang].mio;
function sale(w){const t=T[lang],x=Q.sales[w[0]];if(!x)return '';if(x[4]==='free')return `<p class="sa">${t.free}</p>`;
 return `<p class="sa">${units(x)} ${x[4]==='shipped'?t.shipped:x[4]==='sold-in'?t.soldin:t.sold} · ${t.per} ${esc(x[3])}, ${t.asof} ${ym(x[2])}</p>`}
function srcs(){const t=T[lang],seen={};return `<p><b>${t.srcH}</b></p><ul>${Object.keys(Q.sales).filter(q=>Q.sales[q][5]&&!seen[Q.sales[q][5]+q]&&(seen[Q.sales[q][5]+q]=1)).map(q=>{const x=Q.sales[q],w=Q.all.single.concat(Q.all.series).find(v=>v[0]===q);return `<li>${esc(w?tl(w):q)}: ${units(x)} · ${esc(x[3])}, ${ym(x[2])} · <a href="${esc(x[5])}" rel="noopener">${esc(x[5].split('/')[2])}</a></li>`}).join('')}</ul>`}
function bars(list,sx){const t=T[lang],mx=list[0][4];return `<ol class="qb rk">${list.map((w,i)=>`<li class="${i?'':'f'}"><span class="r">${i+1}</span><div><div class="t"><span>${esc(tl(w))}${w[7]?`<span class="vb">${fill(t.vol,{n:w[7]})}</span>`:''}${w[8]?`<span class="fr">${t.fr}</span>`:''} <span class="meta">· ${w[3]}</span></span><span>${w[4]}</span></div><div class="st"><i style="width:${Math.max(.5,100*w[4]/mx).toFixed(1)}%"></i></div>${sx?sale(w):''}</div></li>`).join('')}</ol>`}
const cut=(l,n)=>({l:l.slice(0,n),more:l.length>n?l.slice(n).filter(w=>w[4]===l[n-1][4]):[]});
const tie=c=>c.l.some((w,i)=>i&&w[4]===c.l[i-1][4])||c.more.length?`<p class="short">${T[lang].tie}</p>`:'';
function lst(l,i,n,ld){const t=T[lang],c=cut(l,n);return `<div class="list"><p class="sk">${t.views[i]}</p><p class="vh">${t.vh[i]}</p>${l.length?`<p class="ld">${ld}</p>`+bars(c.l,1)+tie(c):''}${l.length<n?`<p class="short">${l.length?fill(t.short,{n:l.length,w:t.wS[i],m:i?20:30,k:n}):t.noS}</p>`:''}</div>`}
function epoch(){const t=T[lang],E=Q.ep[ec];
 return `<div class="tabs" role="group">${EP.map(k=>`<button data-ec="${k}" aria-pressed="${ec===k}">${epn(k)}</button>`).join('')}</div>
 <div class="two eq">${[['single',0],['series',1]].map(([k,i])=>{const l=E[k];return lst(l,i,5,lead(l,ec)?`${t.lead1}: <b>${xr(l[0][4],l[1][4])}</b>`:l.length>1?t.few:'')}).join('')}</div>`}
const dr=(id,h,x)=>`<details class="dr" id="${id}"${OPEN[id]?' open':''}><summary>${h}</summary><div class="in">${x}</div></details>`,OPEN={};
document.addEventListener('toggle',e=>{const d=e.target;if(d.classList&&d.classList.contains('dr'))OPEN[d.id]=d.open},true);
const ul=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join('')}</ul>`;
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☀':'☾';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('aGm').textContent=t.gm;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div></section>
 <section class="wrap" id="alle"><h2>${t.aH}</h2><p class="lead">${t.aL}</p><div class="two eq">${[['single',0],['series',1]].map(([k,i])=>{const l=Q.all[k];return lst(l,i,10,`${t.aLead}: <b>${xr(l[0][4],l[1][4])}</b>`)}).join('')}</div></section>
 <section class="wrap" id="epoche"><h2>${t.rH}</h2><p class="lead">${t.rL}</p>${epoch()}</section>
 <section class="wrap drs">${dr('d-how',t.howH,ul(t.how.map(x=>fill(x,{g:Q.n.g,s:Q.n.s,m:Q.min})).concat([fill(t.eN,{d:lang==='de'?'15.12.2026':'15 Dec 2026'})+' '+t.eSer])))}${dr('d-sales',t.gapB,`<p>${t.gapP}</p>`+srcs())}${dr('d-lim',t.limH,ul(t.lim))}</section>`}
document.addEventListener('click',e=>{const c=e.target.closest('[data-ec]');if(c){ec=c.dataset.ec;render();return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();try{const a=document.querySelector('nav.area [aria-current]');a.parentNode.scrollLeft=a.offsetLeft}catch(e){}
"""


def main():
    D = data()
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    import build_site as bs
    os.makedirs("site/video-games", exist_ok=True)
    dj = "const Q=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("site/video-games/g-data.js", "w", encoding="utf-8").write(dj)
    js = "/* global Q -- defined in g-data.js, loaded first */\n" + JS
    open("site/video-games/g.js", "w", encoding="utf-8").write(js)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS + BAND).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js)))
    open("site/video-games/index.html", "w", encoding="utf-8").write(page)
    print("games page:", D["n"])


if __name__ == "__main__":
    main()
