"""AllTimePeak.com /games/ (rule V1.0 draft, RULES.md section Video games): builds site/games/index.html, g-data.js and g.js
from data/raw/games/games_top_<date>.json (Wikidata, retrieved in a browser; the build container cannot reach wikidata.org).
Two lists per epoch, never mixed: single games and series. Sales are a named gap. Same page system as /books/.
Usage: python3 scripts/build_games.py"""
import hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_books as bb

RAW = "data/raw/games/games_top_2026-12-15.json"
EPOCHS = [("1950", None, 1979), ("1980", 1980, 1989), ("1990", 1990, 1999), ("2000", 2000, 2009), ("2010", 2010, 2019), ("2020", 2020, None)]
MIN_FIELD = 5   # V3: a lead is shown only when the epoch's list has at least this many entries


def data():
    d = json.load(open(RAW, encoding="utf-8"))
    # w = [id, title_de, title_en, year, wikipedias, -, -, games_in_series, franchise_flag, 0]
    g = lambda r: [r[0], r[2] or r[1], r[1], r[3], r[4], "", "", 0, 0, 0]
    s = lambda r: [r[0], r[2] or r[1], r[1], r[3], r[4], "", "", r[5], r[6], 0]
    ep = {k: {"single": [g(r) for r in d["g"][k]], "series": [s(r) for r in d["s"][k]]} for k, _, _ in EPOCHS}
    return {"e": {k: [a, b] for k, a, b in EPOCHS}, "ep": ep, "cnt": d["cnt"], "n": d["n"], "min": MIN_FIELD, "date": d["stand"]}


CSS = bb.CSS.replace("repeat(7,minmax(0,1fr))", "repeat(6,minmax(0,1fr))").replace(
    "@media (max-width:1000px){.ridge{grid-template-columns:repeat(4,minmax(0,1fr))}}", "@media (max-width:1000px){.ridge{grid-template-columns:repeat(3,minmax(0,1fr))}}").replace(
    ".ridge .rc:last-child{grid-column:span 2}", "") + ".fr{display:inline-block;font:700 10px/1 var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--mute);border:1px solid var(--line);border-radius:99px;padding:3px 6px;margin-left:6px;vertical-align:1px}\n@media (max-width:640px){nav.area{min-width:0;flex:1 1 auto;overflow-x:auto;scrollbar-width:none;-webkit-mask:linear-gradient(90deg,#000 88%,transparent)}nav.area::-webkit-scrollbar{display:none}nav.area a{flex:none}}\n"
BAND = bb.BAND.replace("/img/books-", "/img/games-")
NAV = ('<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a>'
       '<a href="/history/" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a>'
       '<a href="/games/" aria-current="page" id="aGm">Spiele</a></nav>')
HTML = re.sub(r'<nav class="area".*?</nav>', NAV, bb.HTML, flags=re.S).replace("/books/b-data.js", "/games/g-data.js").replace("/books/b.js", "/games/g.js")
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
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',qq:'Fragen',bk:'Bücher',gm:'Spiele',imp:'Impressum',dat:'Datenschutz',
 kick:'VIDEOSPIELE · SPIEL UND REIHE · SECHS EPOCHEN',h1:'Welches Videospiel stand vorn?',
 sub:'Welches Spiel ist am weitesten in die Sprachen der Welt gewandert, verglichen mit den Spielen seiner Zeit? Gemessen an der Zahl der Wikipedia-Sprachversionen, die einen Artikel über das Spiel haben. Einzelne Spiele und ganze Reihen stehen getrennt.',
 gapB:'Die größte Lücke: die Verkaufszahlen',gapP:'Verkäufe melden nur die Hersteller selbst, jeder anders gezählt: ausgelieferte Stück, Downloads, Gratis-Spieler, Bündel. Eine offene, vergleichbare Zählung über alle Spiele gibt es nicht. Darum stehen Verkäufe hier nicht als Ergebnis.',
 rH:'Sieger jeder Epoche',rL:'Je Epoche das stärkste Spiel und die stärkste Reihe. Antippen öffnet darunter die ganze Rangliste dieser Epoche.',sg:'Spiel',sr:'Reihe',noS:'noch keine Reihe',
 eH:'Rangliste der Epoche',top10:'Platz 1–{n}',lead1:'Vorsprung auf Platz 2',lead0:'Vorsprung',few:'zu wenige Reihen für einen Vorsprung',
 views:['Spiele','Reihen'],wp:'{n} Sprachen',vol:'{n} Spiele',fr:'Franchise',
 eN:'Wert: Zahl der Wikipedia-Sprachversionen mit einem Artikel über das Spiel, Stand {d}. Jahr der Erstveröffentlichung; eine Reihe zählt ab ihrem ersten Spiel.',
 eSer:'Reihen: mehrere Spiele unter einem Namen. Die Spiele stehen zusätzlich einzeln in der Spieleliste; die Reihe zählt nur ihren eigenen Artikel, nie die Summe ihrer Spiele. „Franchise“: begann als Spiel und lebt heute auch in Filmen, Serien oder Karten weiter.',
 howH:'So wird gemessen',how:[
 '<b>Wert.</b> Wie viele Wikipedia-Sprachversionen haben einen Artikel über das Spiel? Das misst, wie weit ein Spiel heute in den Sprachen der Welt bekannt ist, nicht, wie oft es gekauft oder gespielt wurde.',
 '<b>Vorsprung.</b> Wie bei Sport, Geschichte und Büchern zählt der Abstand zum Rest der eigenen Zeit: der Wert des ersten Spiels der Epoche geteilt durch den des zweiten. Erst ab {m} Einträgen in einer Liste.',
 '<b>Spiel oder Reihe.</b> Zwei Listen, nie vermischt. Doppeleditionen wie Pokémon Rot und Blau zählen als ein Spiel. Reihen mit eigener Unterreihe (Super Mario, Mario Kart) zählen einmal, unter der ganzen Reihe.',
 '<b>Welche Spiele.</b> Alle Einträge in Wikidata, die als Videospiel eingetragen sind und mindestens 30 Wikimedia-Seiten haben ({g} Spiele, {s} Reihen). Erweiterungen, Neuauflagen, Webseiten und Apps ohne Spiel sind draußen.',
 '<b>Regeln vorher.</b> Alles wurde vor dem Zählen festgelegt (RULES V1.0, Entwurf 15.12.2026).'],
 limH:'Was das nicht zeigt',lim:['Verkäufe und Spielerzahlen. Es gibt sie nicht offen und vergleichbar.','Wikipedia bevorzugt westliche und japanische Spiele und Spiele mit Fangemeinde; Spiele aus China und Korea sind schwächer vertreten. Ganz neue Spiele hatten weniger Zeit.','Wikidata hat Lücken und Fehler. Gefundene Fehler bei Jahren sind offen korrigiert, andere können bleiben.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Wikidata (CC0), Wikipedia-Sprachversionen, Abruf 15.12.2026. Regel: RULES V1.0 (Entwurf).'},
 en:{
 ti:'AllTimePeak.com – Which video game stood ahead? Games and series in six epochs',
 sport:'Sport',eco:'Economy',hist:'History',qq:'Questions',bk:'Books',gm:'Games',imp:'Legal notice',dat:'Privacy',
 kick:'VIDEO GAMES · GAME AND SERIES · SIX EPOCHS',h1:'Which video game stood ahead?',
 sub:'Which game has travelled furthest into the languages of the world, compared with the games of its own time? Measured by the number of Wikipedia language editions with an article on it. Single games and whole series stand apart.',
 gapB:'The biggest gap: sales',gapP:'Sales are reported only by the publishers themselves, each counting differently: units shipped, downloads, free players, bundles. No open, comparable count across all games exists. So sales do not appear here as a result.',
 rH:'The leader of every epoch',rL:'For each epoch the strongest game and the strongest series. Tap to open the full ranking of that epoch below.',sg:'Game',sr:'Series',noS:'no series yet',
 eH:'Ranking of the epoch',top10:'places 1–{n}',lead1:'lead over number 2',lead0:'lead',few:'too few series for a lead',
 views:['Games','Series'],wp:'{n} languages',vol:'{n} games',fr:'Franchise',
 eN:'Value: number of Wikipedia language editions with an article on the game, as of {d}. Year of first release; a series counts from its first game.',
 eSer:'Series: several games under one name. The games also appear one by one in the games list; the series counts only its own article, never the sum of its games. “Franchise”: began as a game and today also lives on in films, shows or cards.',
 howH:'How it is measured',how:[
 '<b>Value.</b> How many Wikipedia language editions have an article on the game? This measures how widely a game is known in the languages of the world today, not how often it was bought or played.',
 '<b>Lead.</b> As in sport, history and books, what counts is the distance to the rest of its own time: the value of the epoch’s first game divided by that of the second. Only from {m} entries in a list.',
 '<b>Game or series.</b> Two lists, never mixed. Paired editions such as Pokémon Red and Blue count as one game. Series with their own sub-series (Super Mario, Mario Kart) count once, under the whole series.',
 '<b>Which games.</b> Every entry in Wikidata entered as a video game with at least 30 Wikimedia pages ({g} games, {s} series). Expansions, re-releases, websites and apps without a game are left out.',
 '<b>Rules first.</b> Everything was fixed before counting (RULES V1.0, draft 15 Dec 2026).'],
 limH:'What this does not show',lim:['Sales and player numbers. They do not exist openly and comparably.','Wikipedia favours Western and Japanese games and games with a fan base; games from China and Korea are less well covered. Brand-new games have had less time.','Wikidata has gaps and errors. Year errors found are corrected openly; others may remain.','A result is a model, not a proof.'],
 src:'Data: Wikidata (CC0), Wikipedia language editions, retrieved 15 Dec 2026. Rule: RULES V1.0 (draft).'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s};
const xr=(a,b)=>{const r=b>0?a/b:0;return r<1.005?'=':num(r,r<10?2:0).replace(/[.,]?0+$/,'')+'×'};
const EP=Object.keys(Q.e),L=()=>lang==='de'?0:1,tl=w=>w[1+L()];
const epn=k=>{const [a,b]=Q.e[k];return a==null?(lang==='de'?'bis 1979':'to 1979'):b==null?(lang==='de'?'ab '+a:'from '+a):(lang==='de'?a+'er':a+'s')};
const lead=(l,k)=>l.length>1&&Q.cnt[l===Q.ep[k].single?'g':'s'][k]>=Q.min;
function card(k){const t=T[lang],E=Q.ep[k],s=E.single,r=E.series;
 return `<button class="rc" data-ec="${k}" aria-pressed="${ec===k}"><p class="ey">${epn(k)}</p><i class="lb">${t.sg}</i><p class="t1">${esc(tl(s[0]))}</p><p class="v">${fill(t.wp,{n:s[0][4]})}${lead(s,k)?' · '+xr(s[0][4],s[1][4])+' '+t.lead0:''}</p>
 <p class="t2${r.length?'':' no'}"><i>${t.sr}</i>${r.length?esc(tl(r[0]))+` <span class="meta">${fill(t.wp,{n:r[0][4]})}</span>`:t.noS}</p></button>`}
function bars(list){const t=T[lang],mx=list[0][4];return `<ol class="qb rk">${list.map((w,i)=>`<li class="${i?'':'f'}"><span class="r">${i+1}</span><div><div class="t"><span>${esc(tl(w))}${w[7]?`<span class="vb">${fill(t.vol,{n:w[7]})}</span>`:''}${w[8]?`<span class="fr">${t.fr}</span>`:''} <span class="meta">· ${w[3]}</span></span><span>${w[4]}</span></div><div class="st"><i style="width:${Math.max(.5,100*w[4]/mx).toFixed(1)}%"></i></div></div></li>`).join('')}</ol>`}
function epoch(){const t=T[lang],E=Q.ep[ec];
 return `<div class="two eq">${[['single',t.views[0]],['series',t.views[1]]].map(([k,h])=>{const l=E[k];
  return `<div class="list"><p class="sk">${h}${l.length>1?` <span class="meta">· ${fill(t.top10,{n:l.length})}</span>`:''}</p>${l.length?`<p class="ld">${lead(l,ec)?`${t.lead1}: <b>${xr(l[0][4],l[1][4])}</b>`:t.few}</p>`+bars(l):`<p class="ld">${t.noS}</p>`}</div>`}).join('')}</div>
 <p class="note">${fill(t.eN,{d:lang==='de'?'15.12.2026':'15 Dec 2026'})} ${t.eSer}</p>`}
function render(){const t=T[lang];document.documentElement.lang=lang;document.documentElement.dataset.theme=theme;document.title=t.ti;
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('th').textContent=theme==='dark'?'☾':'☀';
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=t.qq;$('aBk').textContent=t.bk;$('aGm').textContent=t.gm;$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum.html':'/en/legal.html';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz.html':'/en/privacy.html';$('fSrc').textContent=t.src;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div>
 <div class="gap"><span class="q">?</span><b>${t.gapB}</b><p>${t.gapP}</p></div></section>
 <section id="sieger"><h2>${t.rH}</h2><p class="lead">${t.rL}</p><div class="ridge">${EP.map(card).join('')}</div></section>
 <section class="wrap" id="epoche"><h2>${t.eH}: ${epn(ec)}</h2>${epoch()}</section>
 <section class="wrap how"><h2>${t.howH}</h2><ul>${t.how.map(x=>`<li>${fill(x,{g:Q.n.g,s:Q.n.s,m:Q.min})}</li>`).join('')}</ul><h2 style="margin-top:40px">${t.limH}</h2><ul>${t.lim.map(x=>`<li>${x}</li>`).join('')}</ul></section>`}
document.addEventListener('click',e=>{const c=e.target.closest('[data-ec]');if(c){ec=c.dataset.ec;render();$('epoche').scrollIntoView({behavior:'smooth',block:'start'});return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}const y=scrollY;render();scrollTo(0,y);return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();try{const a=document.querySelector('nav.area [aria-current]');a.parentNode.scrollLeft=a.offsetLeft}catch(e){}
"""


def main():
    D = data()
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    import build_site as bs
    os.makedirs("site/games", exist_ok=True)
    dj = "const Q=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("site/games/g-data.js", "w", encoding="utf-8").write(dj)
    js = "/* global Q -- defined in g-data.js, loaded first */\n" + JS
    open("site/games/g.js", "w", encoding="utf-8").write(js)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS + BAND).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js)))
    open("site/games/index.html", "w", encoding="utf-8").write(page)
    print("games page:", D["n"])


if __name__ == "__main__":
    main()
