"""AllTimePeak.com start page (/): the doors to every area (Sport at /sport/, Economy at /economy/). Builds site/index.html and
site/hub.js from the published results; old links of the sport page (/#r=, /#s=, /#a=, /#d=) are sent on to /sport/.
No inline script (lab CSP). Usage: python3 scripts/build_hub.py (after build_site.py and build_economy.py)"""
import csv, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def rd(fn):
    return list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))


def facts():
    import build_site as bs
    shown = bs.display_names()
    top = {}
    for r in rd("field_ranking_v1"):
        if r["rank"] == "1":
            top[r["field"]] = shown.get(r["player"], r["player"])
    names = [top[f] for f in ("Football", "Basketball", "Ice hockey, forwards", "Formula 1", "Swimming, men", "Darts, men", "Tennis, women", "Chess") if f in top]
    d = json.loads(open("site/data.js", encoding="utf-8").read().split("DATA=", 1)[1].split(",COLS_DE=", 1)[0])
    sport = {"n": sum(len(x["fields"]) for x in d), "names": names}   # all fields, gaps included: same count as on /sport/
    eco = {r["iso3"]: r for r in rd("economy_v1") if r["view"] == "ppp"}
    lead = [r for r in rd("economy_leader_v1") if r["view"] == "ppp"]
    chn = next(int(r["year"]) for r in lead if r["first"] == "CHN")
    ser = {}
    for r in rd("economy_series_v1"):
        if r["view"] == "ppp" and r["iso3"] in ("USA", "CHN", "JPN", "DEU", "IND"):
            ser.setdefault(r["iso3"], []).append((int(r["year"]), float(r["weight"])))
    return sport, {"n": len(eco), "chn": chn, "deu": round(float(eco["DEU"]["weight_status"])), "usa": round(float(eco["USA"]["weight_status"])),
                   "jpn": round(float(eco["JPN"]["weight_status"]))}, ser


def ridge(ser, W=520, H=150):
    """Small static mountain range for the economy door: five countries' PPP share, peak dots in gold."""
    y0, y1, mx = 1992, 2025, max(v for s in ser.values() for _, v in s) * 1.1
    X = lambda y: 8 + (W - 16) * (y - y0) / (y1 - y0)
    Y = lambda v: H - 8 - (H - 20) * v / mx
    g = ""
    for c in ("IND", "DEU", "JPN", "CHN", "USA"):
        s = ser[c]
        d = "M%.1f %d" % (X(s[0][0]), H - 8) + "".join("L%.1f %.1f" % (X(y), Y(v)) for y, v in s) + "L%.1f %d Z" % (X(s[-1][0]), H - 8)
        py, pv = max(s, key=lambda t: t[1])
        hi = c in ("USA", "CHN")
        ln = "M" + "L".join("%.1f %.1f" % (X(y), Y(v)) for y, v in s)
        g += f'<path d="{d}" class="r{" h" if hi else ""}"/><path d="{ln}" class="l{" h" if hi else ""}"/>'
        g += f'<circle cx="{X(py):.1f}" cy="{Y(pv):.1f}" r="{4 if hi else 3}" class="p"/>'
    return f'<svg class="art" viewBox="0 0 {W} {H}" aria-hidden="true">{g}</svg>'


def rail(W=520, H=150):
    """Small static photo-finish line for the sport door: a field of dots and the leader clear ahead in gold."""
    xs = [40, 70, 92, 118, 150, 176, 205, 236, 268, 300]
    g = f'<line x1="20" x2="{W-20}" y1="{H/2}" y2="{H/2}" class="t"/>'
    g += "".join(f'<circle cx="{x}" cy="{H/2}" r="6" class="d"/>' for x in xs)
    g += f'<circle cx="{W-70}" cy="{H/2}" r="26" class="gl"/><circle cx="{W-70}" cy="{H/2}" r="14" class="p"/>'
    g += f'<path d="M300 {H/2-34}v8H{W-70}v-8" class="b"/>'
    return f'<svg class="art" viewBox="0 0 {W} {H}" aria-hidden="true">{g}</svg>'


CSS = r"""
:root{--bg:#141c33;--bg2:#1a2440;--surf:#1f2a48;--surf2:#28365c;--line:#36466f;--ink:#f3f5fa;--mute:#bcc6da;--gold:#f2c46d;--goldf:#f2c46d;--you:#8cc8ff;--youf:#8cc8ff;--on:#141c33;
 --disp:"Barlow Condensed","Arial Narrow",sans-serif;--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace;color-scheme:dark}
:root[data-theme=light]{--bg:#eef2f8;--bg2:#e4eaf4;--surf:#ffffff;--surf2:#eef2f8;--line:#cdd6e6;--ink:#141c33;--mute:#4a5571;--gold:#8a5a00;--goldf:#e2a73b;--you:#1d5bc2;--youf:#2f6fd8;--on:#ffffff;color-scheme:light}
*,*:before,*:after{box-sizing:border-box}h1,h2,p{text-wrap:balance}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--sans)}a{color:inherit}button{font:inherit;color:inherit;cursor:pointer}
:focus-visible{outline:3px solid var(--you);outline-offset:3px;border-radius:6px}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header{position:absolute;top:0;left:0;right:0;z-index:5}header .wrap{display:flex;align-items:center;gap:10px;height:62px}
.brand{display:flex;align-items:center;gap:8px;text-decoration:none;font:800 22px/1 var(--disp);color:#fff;white-space:nowrap}.brand svg{width:32px;height:auto}.brand i{font-style:normal;opacity:.7}
nav.area{display:flex;gap:4px;margin-left:12px}nav.area a{text-decoration:none;font:600 14px/1 var(--sans);padding:8px 12px;border-radius:999px;color:rgba(255,255,255,.85)}nav.area a:hover{background:rgba(255,255,255,.14)}
.sp{flex:1}.tb{font:600 13px/1 var(--sans);border:1px solid rgba(255,255,255,.35);background:rgba(10,15,30,.35);color:#fff;padding:8px 11px;border-radius:999px}.tb[aria-pressed=true]{background:#fff;color:#141c33}
.hero{position:relative;min-height:min(70vh,660px);display:grid;justify-items:center;align-content:start;text-align:center;color:#fff;overflow:hidden;padding:clamp(88px,11vh,120px) 20px 140px}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 78%;z-index:-2}
@media (min-width:761px){.hero img{height:118%;object-position:50% 34%}}@media (min-width:761px) and (max-width:1150px){.hero img{height:112%;object-position:50% 62%}}
.hero:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(10,15,30,.55) 0,rgba(10,15,30,.15) 45%,var(--bg) 100%)}
.kick{font:600 13px/1.2 var(--sans);letter-spacing:.16em;opacity:.85;margin:0 0 12px}
h1{font:800 min(clamp(56px,11vw,132px),max(13vh,56px))/.9 var(--disp);margin:0 0 16px;letter-spacing:-.01em;text-shadow:0 4px 30px rgba(0,0,0,.35)}
.sub{font-size:clamp(17px,2.2vw,21px);max-width:640px;margin:0 auto;opacity:.92}
.doors{display:block;margin-top:-70px;position:relative;z-index:2}/* three groups of two (Steve 15.12., same order as the bar): gold group name between two hairlines, two equal doors */.grp{margin:0 0 34px}.grp>.gl{display:flex;align-items:center;gap:13px;margin:0 0 13px;font:700 12px/1 var(--mono,ui-monospace,monospace);letter-spacing:.34em;text-transform:uppercase;color:var(--gold,#f2c46d);text-shadow:0 1px 8px rgba(3,6,14,.7)}:root[data-theme=light] .grp>.gl{text-shadow:none}.grp>.gl span{margin-right:-.34em}.grp>.gl::before,.grp>.gl::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(242,196,109,.55))}.grp>.gl::after{transform:scaleX(-1)}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:21px}.door .art{max-height:110px}.door h2{white-space:normal!important;text-wrap:balance}.door.wide{grid-column:1/-1}.door{min-width:0}.door.wide h2{white-space:normal!important;text-wrap:balance}/* history door: own coins (scripts/history_coins.py), area coin first */.door .coins{display:flex;align-items:center;gap:12px;margin:4px 0 14px}.door .coins img:first-child{margin-right:6px}@media (max-width:760px){.door .coins{gap:8px}.door .coins img{width:44px;height:44px}.door .coins img:first-child{width:64px;height:64px;margin-right:2px}}@media (prefers-reduced-motion:no-preference){.door .coins img{transition:transform .3s}.door:hover .coins img{transform:translateY(-3px)}}
.door{display:flex;flex-direction:column;text-decoration:none;background:var(--surf);border:1px solid var(--line);border-radius:26px;padding:26px 26px 24px;box-shadow:0 18px 50px rgba(4,8,20,.35);transition:transform .2s,border-color .2s}
.door:hover{transform:translateY(-3px);border-color:var(--goldf)}
.door .k{font:600 12px/1.2 var(--sans);letter-spacing:.14em;color:var(--mute);margin:0}
.door h2{font:800 clamp(24px,2.8vw,38px)/.98 var(--disp);margin:10px 0 10px;white-space:nowrap}
.door p{margin:0;color:var(--mute)}.door .who{color:var(--ink);font-weight:600;margin-top:6px}
.door .go{margin-top:16px;font:700 14px/1 var(--sans);align-self:flex-start;background:var(--gold);color:var(--on);padding:10px 15px;border-radius:999px}
.art{width:100%;height:auto;margin:16px 0 4px}
.art .r{fill:var(--surf2);opacity:.6}.art .r.h{fill:var(--goldf);fill-opacity:.1;opacity:1}.art .l{fill:none;stroke:var(--mute);stroke-width:1.2;opacity:.6}.art .l.h{stroke:var(--goldf);stroke-width:2.2;opacity:1}
.art .p{fill:var(--goldf)}.art .t{stroke:var(--line);stroke-width:2}.art .d{fill:var(--mute);opacity:.6}.art .gl{fill:var(--goldf);opacity:.18}.art .b{fill:none;stroke:var(--goldf);stroke-width:2}/* slow, quiet motion in the door pictures (Steve 09.12.: "nicht schnell, aber sie bewegen sich"); off for reduced motion */@media (prefers-reduced-motion:no-preference){.art .d,.art .gl,.art .p,.art .r,.art .l,.art .b{transform-box:fill-box;transform-origin:center}.art .d{animation:atpDrift 5.5s ease-in-out infinite}.art .d:nth-of-type(2n){animation-duration:6.5s;animation-delay:-1.4s}.art .d:nth-of-type(3n){animation-duration:7.5s;animation-delay:-2.9s}.art .gl{animation:atpGlow 4s ease-in-out infinite}.art .p{animation:atpPulse 4s ease-in-out infinite}.art .b{animation:atpBracket 4s ease-in-out infinite}.art .r,.art .l{animation:atpBob 7s ease-in-out infinite}.art path:nth-of-type(4n+1){animation-delay:-1.8s}.art path:nth-of-type(4n+2){animation-delay:-3.6s}.art path:nth-of-type(4n+3){animation-delay:-5.2s}@keyframes atpDrift{0%,100%{transform:translateX(-4px)}50%{transform:translateX(5px)}}@keyframes atpGlow{0%,100%{transform:scale(.8);opacity:.1}50%{transform:scale(1.3);opacity:.32}}@keyframes atpPulse{0%,100%{transform:scale(1)}50%{transform:scale(1.14)}}@keyframes atpBracket{0%,100%{opacity:.55}50%{opacity:1}}@keyframes atpBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}}
.credo{text-align:center;padding:70px 0 10px}.credo p{font:800 clamp(28px,4vw,44px)/1.05 var(--disp);margin:0 auto;max-width:760px}
.credo small{display:block;color:var(--ink);opacity:.86;font:18px/1.6 var(--sans);margin:16px auto 0;max-width:620px;text-wrap:pretty}
footer{padding:50px 0 60px;color:var(--mute);font-size:14px;text-align:center}footer a{margin:0 8px}
.store-neu{margin-top:26px}.sn-z{margin:0 0 16px;font:15px/1.4 var(--sans);color:#fff;opacity:.92}.sn-neu{display:inline-block;margin-right:10px;padding:3px 10px;border-radius:999px;background:var(--goldf);color:#141c33;font:700 11px/1.3 var(--sans);letter-spacing:.16em;text-transform:uppercase;vertical-align:1px}.sn-b{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}.sn-b a{display:inline-flex;border-radius:8px}.hero .sn-b img{position:static;display:block;inset:auto;z-index:auto;height:44px;width:auto;object-fit:contain}html[lang=de] .store-neu [lang=en],html[lang=en] .store-neu [lang=de]{display:none}.in-app .store-neu{display:none}
@media (max-width:760px){.hero{min-height:min(68vh,540px);padding-top:84px}.hero img{object-position:50% 40%}.hero h1{font-size:44px;margin-bottom:10px}.hero .sub{font-size:15px;max-width:300px}.hero .kick{font-size:11px;margin-bottom:8px}.store-neu{margin-top:16px}.sn-z{font-size:13px;margin-bottom:10px}.hero .sn-b img{height:40px}.doors{margin-top:-60px}.pair{grid-template-columns:1fr;gap:13px}.grp{margin-bottom:21px}.door{padding:21px 21px 18px;border-radius:21px}.door .art{max-height:76px;margin:8px 0 2px}.door p:not(.k){font-size:14px}.door .go{margin-top:13px}.brand span{display:none}nav.area a{padding:7px 9px;font-size:13px}.hero{padding-bottom:120px}}
@media (max-width:480px){header .wrap{gap:6px;padding-left:10px;padding-right:10px}nav.area{margin-left:2px!important;gap:0}nav.area a{padding:7px 6px!important;font-size:12.5px!important}.tb{padding:7px 8px!important;font-size:12px!important}.brand svg{width:26px}}
@media (prefers-reduced-motion:reduce){.door{transition:none}}
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AllTimePeak.com – Wer stand ganz oben?</title><meta name="description" content="Wer sich am weitesten vom Rest abgesetzt hat: im Sport, in der Wirtschaft der Länder und in der Geschichte. Gemessen aus frei zugänglichen Daten.">
__ROBOTS__<meta property="og:title" content="AllTimePeak.com – Ganz oben."><meta property="og:description" content="Wer sich am weitesten vom Rest abgesetzt hat: im Sport, in der Wirtschaft der Länder und in der Geschichte. Gemessen aus frei zugänglichen Daten."><meta property="og:image" content="https://alltimepeak.com/og/start-de.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="apple-itunes-app" content="app-id=6847268745"><link rel="icon" href="/favicon.ico"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="preload" as="image" href="/img/peak-1400.webp"><style>__FONTS____CSS__</style></head><body>
<header><div class="wrap"><a class="brand" href="/" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a>
<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a><a href="/history/" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a><a href="/video-games/" id="aGm">Videospiele</a></nav>
<span class="sp"></span><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="tb" id="th" aria-label="Hell oder dunkel">☾</button></div></header>
<main id="m"><section class="hero"><img src="/img/peak-1400.webp" srcset="/img/peak-m.webp 900w, /img/peak-1400.webp 1400w, /img/peak-2400.webp 2400w" sizes="100vw" alt="">
<div><p class="kick" id="kick"></p><h1 id="h1"></h1><p class="sub" id="sub"></p><div class="store-neu"><p class="sn-z"><span class="sn-neu" lang="de">Neu</span><span class="sn-neu" lang="en">New</span> <span lang="de">Die App für iPhone, iPad und Mac</span><span lang="en">The app for iPhone, iPad and Mac</span></p><div class="sn-b"><a lang="de" href="https://apps.apple.com/de/app/alltimepeak/id6847268745"><img src="/img/store/app-store-de.svg" alt="Laden im App Store" width="120" height="40"></a><a lang="de" href="https://apps.apple.com/de/app/alltimepeak/id6847268745?platform=mac"><img src="/img/store/mac-app-store-de.svg" alt="Laden im Mac App Store" width="156" height="40"></a><a lang="en" href="https://apps.apple.com/app/alltimepeak/id6847268745"><img src="/img/store/app-store-en.svg" alt="Download on the App Store" width="120" height="40"></a><a lang="en" href="https://apps.apple.com/app/alltimepeak/id6847268745?platform=mac"><img src="/img/store/mac-app-store-en.svg" alt="Download on the Mac App Store" width="156" height="40"></a></div></div></div></section>
<div class="wrap"><div class="doors" id="doors"></div><section class="credo"><p id="credo"></p><small id="credoS"></small></section></div></main>
<footer><a href="/impressum" id="fImp">Impressum</a><a href="/datenschutz" id="fDat">Datenschutz</a><p class="dl"><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p></footer>
<script src="/hub.js?v=__VJ__"></script></body></html>
"""

JS = r"""
'use strict';
// old links of the sport page lived on /: send them on (/#r=, /#s=, /#a=, /#d=)
if(/^#(r|s|a|d)=/.test(location.hash))location.replace('/sport/'+location.search+location.hash);
const $=id=>document.getElementById(id),H=__HUB__;
let lang='de',theme='dark';
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{kick:'ALLTIMEPEAK.COM',h1:'Ganz oben.',sub:'Wer sich am weitesten vom Rest abgesetzt hat. Gemessen aus frei zugänglichen Daten, nicht geraten.',
 sK:'SPORT · {n} FELDER',sH:'Wer lag am weitesten vorn?',sP:'In jeder Sportart gemessen, wie weit jemand vor der Konkurrenz seiner Zeit lag. Dreh selbst an der Formel.',sGo:'Zum Sport',
 eK:'WIRTSCHAFT · {n} LÄNDER',eH:'Wer stand am höchsten?',eP:'Der Anteil jedes Landes an der Weltwirtschaft, Jahr für Jahr. Wann war sein Gipfel, und wie weit ist es heute davon entfernt?',eGo:'Zur Wirtschaft',
 ti:'AllTimePeak.com – Wer stand ganz oben?',gM:'Menschen',gC:'Kultur',gW:'Welt',de_:'Wer sich am weitesten vom Rest abgesetzt hat: im Sport, in der Wirtschaft der Länder und in der Geschichte. Gemessen aus frei zugänglichen Daten.',credo:'So arbeiten wir.',credoS:'Wir messen, was passiert ist und in offenen Daten steht. Wir sehen nicht alles, so wenig wie jemand das ganze Universum sieht. Was wir sehen, werten wir aus, nach Regeln, die vorher feststehen. Wo die Daten aufhören oder schief sind, sagen wir es. Ein Ergebnis ist eine Annäherung, kein Urteil.',imp:'Impressum',dat:'Datenschutz',eco:'Wirtschaft',hist:'Geschichte',hK:'GESCHICHTE · VIER LISTEN',hH:'Wer war seinen Zeitgenossen voraus?',hP:'Physik, Mathematik, Malerei vor 1800 und Universalgeister: die Stärksten jedes Jahrhunderts, gemessen an Spuren in offenen Daten.',hGo:'Zur Geschichte',qK:'FRAGEN · DREI FENSTER',qH:'Welche Frage stand vorn?',qP:'Die meistgestellten Fragen in Büchern seit 1800, an KI-Chats und in der Websuche, jedes Fenster für sich. Das Gesprochene bleibt eine offene Lücke.',qGo:'Zu den Fragen',bK:'BÜCHER · SIEBEN EPOCHEN',bH:'Welches Buch stand vorn?',bP:'Das bekannteste Buch jeder Epoche, gemessen an den Wikipedia-Sprachen, Einzelbücher und Reihen getrennt. Verkaufszahlen stehen nur am Rand.',bGo:'Zu den Büchern',gK:'VIDEOSPIELE · SECHS EPOCHEN',gH:'Welches Videospiel stand vorn?',gP:'Das bekannteste Spiel jeder Epoche, gemessen an den Wikipedia-Sprachen, Spiele und Reihen getrennt. Verkäufe stehen nur am Rand.',gGo:'Videospiele ansehen',gP_:'Spielen',dK:'DUELL DES TAGES',dH:'Wer lag weiter vorn?',dP:'Zwei Sportgrößen aus verschiedenen Sportarten: Wer hat sich weiter vom Rest seiner Disziplin abgesetzt? Jeden Tag zehn neue Duelle, für alle dieselben.',dGo:'Duell spielen',tK:'ZEITREISE · 1800 BIS 2026',tH:'Wer stand im Jahr X ganz oben?',tP:'Ein Jahr wählen: die Größten im Sport, die damals aktiv waren, und wer in Wirtschaft, Geschichte, Büchern, Videospielen und Fragen vorn lag.',tGo:'Zur Zeitreise'},
 en:{kick:'ALLTIMEPEAK.COM',h1:'Right at the top.',sub:'Who pulled furthest away from the rest. Measured from open data, not guessed.',
 sK:'SPORT · {n} FIELDS',sH:'Who was furthest ahead?',sP:'In every sport: how far ahead of their rivals someone stood in their time. Tweak the formula yourself.',sGo:'Explore sport',
 eK:'ECONOMY · {n} COUNTRIES',eH:'Who stood highest?',eP:'Each country’s share of the world economy, year by year. When was its peak, and how far is it from there today?',eGo:'Explore the economy',
 ti:'AllTimePeak.com – Who stood at the very top?',gM:'People',gC:'Culture',gW:'World',de_:'Who pulled furthest away from the rest: in sport, in the world economy and in history. Measured from open data.',credo:'How we work.',credoS:'We measure what happened and what open data record. We do not see everything, no more than anyone sees the whole universe. What we see, we evaluate, by rules fixed beforehand. Where the data end or are skewed, we say so. A result is an approximation, not a verdict.',imp:'Legal notice',dat:'Privacy',eco:'Economy',hist:'History',hK:'HISTORY · FOUR LISTS',hH:'Who was ahead of their contemporaries?',hP:'Physics, mathematics, painting before 1800 and universal minds: the strongest of every century, measured by traces in open data.',hGo:'Explore history',qK:'QUESTIONS · THREE WINDOWS',qH:'Which question stood ahead?',qP:'The most asked questions in books since 1800, in AI chats and in web search, each window on its own. The spoken word stays an open gap.',qGo:'Explore questions',bK:'BOOKS · SEVEN EPOCHS',bH:'Which book stood ahead?',bP:'The most widely known book of every epoch, measured by Wikipedia languages, single books and series apart. Sales only as a side note.',bGo:'Explore books',gK:'VIDEO GAMES · SIX EPOCHS',gH:'Which video game stood ahead?',gP:'The most widely known game of every epoch, measured by Wikipedia languages, games and series apart. Sales only as a side note.',gGo:'Explore video games',gP_:'Play',dK:'DUEL OF THE DAY',dH:'Who was further ahead?',dP:'Two greats from different sports: who pulled further away from the rest of their discipline? Ten new duels every day, the same for everyone.',dGo:'Play the duel',tK:'TIME TRAVEL · 1800 TO 2026',tH:'Who was on top in year X?',tP:'Pick a year: the greatest athletes active at the time, and who led in economy, history, books, video games and questions.',tGo:'Start time travel'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const BART='<svg class="art" viewBox="0 0 324 120" aria-hidden="true"><rect class="r" x="8" y="60" width="36" height="60" rx="5"/><line x1="12" x2="40" y1="74" y2="74" stroke="var(--line)" stroke-width="2"/><rect class="r" x="53" y="44" width="36" height="76" rx="5"/><line x1="57" x2="85" y1="58" y2="58" stroke="var(--line)" stroke-width="2"/><rect class="r" x="98" y="52" width="36" height="68" rx="5"/><line x1="102" x2="130" y1="66" y2="66" stroke="var(--line)" stroke-width="2"/><rect class="r h" x="143" y="16" width="36" height="104" rx="5"/><line x1="147" x2="175" y1="30" y2="30" stroke="var(--line)" stroke-width="2"/><rect class="r" x="188" y="40" width="36" height="80" rx="5"/><line x1="192" x2="220" y1="54" y2="54" stroke="var(--line)" stroke-width="2"/><rect class="r" x="233" y="30" width="36" height="90" rx="5"/><line x1="237" x2="265" y1="44" y2="44" stroke="var(--line)" stroke-width="2"/><rect class="r" x="278" y="48" width="36" height="72" rx="5"/><line x1="282" x2="310" y1="62" y2="62" stroke="var(--line)" stroke-width="2"/><circle class="p" cx="161" cy="6" r="5"/></svg>';
const GART='<svg class="art" viewBox="0 0 324 120" aria-hidden="true"><rect class="r" x="14" y="66" width="36" height="54" rx="5"/><rect class="r" x="66" y="46" width="36" height="74" rx="5"/><rect class="r" x="118" y="54" width="36" height="66" rx="5"/><rect class="r h" x="170" y="14" width="36" height="106" rx="5"/><rect class="r" x="222" y="40" width="36" height="80" rx="5"/><rect class="r" x="274" y="52" width="36" height="68" rx="5"/><circle class="p" cx="188" cy="6" r="5"/></svg>';
const QART='<svg class="art" viewBox="0 0 324 120" aria-hidden="true"><rect x="6" y="20" width="62" height="100" rx="10" fill="none" stroke="var(--mute)" stroke-width="2" stroke-dasharray="5 5" opacity=".6"/><text x="37" y="84" text-anchor="middle" font-size="44" font-weight="800" fill="var(--mute)" opacity=".7">?</text><rect class="r" x="90" y="58" width="62" height="62" rx="10"/><rect class="r h" x="174" y="20" width="62" height="100" rx="10"/><rect class="r" x="258" y="44" width="62" height="76" rx="10"/><rect class="b" x="174" y="20" width="62" height="100" rx="10"/><circle class="p" cx="205" cy="52" r="7"/></svg>';
function render(){const t=T[lang];document.documentElement.lang=lang;document.title=t.ti;document.querySelector('meta[name=description]').content=t.de_;document.documentElement.dataset.theme=theme;$('th').textContent=theme==='dark'?'☀':'☾';
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));
 $('kick').textContent=t.kick;$('h1').textContent=t.h1;$('sub').textContent=t.sub;$('credo').textContent=t.credo;$('credoS').textContent=t.credoS;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=lang==='de'?'Fragen':'Questions';$('aBk').textContent=lang==='de'?'Bücher':'Books';$('aGm').textContent=lang==='de'?'Videospiele':'Video games';
 $('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';
 $('doors').innerHTML=`<section class="grp"><h2 class="gl"><span>${t.gM}</span></h2><div class="pair"><a class="door" href="/sport/"><p class="k">${fill(t.sK,{n:H.sport.n})}</p><h2>${t.sH}</h2>${H.rail}<p>${t.sP}</p><span class="go">${t.sGo}</span></a><a class="door" href="/history/"><p class="k">${t.hK}</p><h2>${t.hH}</h2><div class="coins">${['history','physics','mathematics','painting','breadth'].map((k,i)=>`<img src="/img/hist/${k}.webp" alt="" width="${i?56:84}" height="${i?56:84}" loading="lazy">`).join('')}</div><p>${t.hP}</p><span class="go">${t.hGo}</span></a></div></section>
 <section class="grp"><h2 class="gl"><span>${t.gC}</span></h2><div class="pair"><a class="door" href="/books/"><p class="k">${t.bK}</p><h2>${t.bH}</h2>${BART}<p>${t.bP}</p><span class="go">${t.bGo}</span></a><a class="door" href="/video-games/"><p class="k">${t.gK}</p><h2>${t.gH}</h2>${GART}<p>${t.gP}</p><span class="go">${t.gGo}</span></a></div></section>
 <section class="grp"><h2 class="gl"><span>${t.gW}</span></h2><div class="pair"><a class="door" href="/economy/"><p class="k">${fill(t.eK,{n:H.eco.n})}</p><h2>${t.eH}</h2>${H.ridge}<p>${fill(t.eP,{y:H.eco.chn,d:H.eco.deu,j:H.eco.jpn})}</p><span class="go">${t.eGo}</span></a><a class="door" href="/questions/"><p class="k">${t.qK}</p><h2>${t.qH}</h2>${QART}<p>${t.qP}</p><span class="go">${t.qGo}</span></a></div></section>
 <section class="grp"><h2 class="gl"><span>${t.gP_}</span></h2><div class="pair"><a class="door" href="/duel/"><p class="k">${t.dK}</p><h2>${t.dH}</h2><p>${t.dP}</p><span class="go">${t.dGo}</span></a><a class="door" href="/time-travel/"><p class="k">${t.tK}</p><h2>${t.tH}</h2><p>${t.tP}</p><span class="go">${t.tGo}</span></a></div></section>`}
document.addEventListener('click',e=>{const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();gold();return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
render();
// First screen (height V): the doors begin at 0.6 V (was 0.764 V; Steve 11.12.: the picture took a little
//   too much room, more should show at once). Summit under the ibex's hooves at 0.47 V, title centred on 0.19 V.
const G=.47,GT=.19,GD=.6;
function gold(){const hero=document.querySelector('.hero'),img=hero&&hero.querySelector('img'),box=hero&&hero.querySelector(':scope>div'),doors=$('doors');
 if(!img||!img.naturalWidth)return;const V=document.documentElement.clientHeight,W=hero.clientWidth;
 if(V<560||W/V>2.4){hero.style.minHeight='';hero.style.paddingTop='';img.removeAttribute('style');return}
 const top=hero.getBoundingClientRect().top+scrollY,over=-parseFloat(getComputedStyle(doors).marginTop)||0,
  iw=img.naturalWidth,ih=img.naturalHeight,port=ih>iw,fx=port?.493:.5,fy=port?.627:.635,fh=port?.439:.438;
 // text first: title centred on GT, never under the header
 const hb=box.getBoundingClientRect().height,head=document.querySelector('header').getBoundingClientRect().height,
  pt=Math.max(head+12,GT*V-top-hb/2),tb=pt+hb;
 hero.style.paddingTop=pt+'px';
 // the text never covers the ibex (Steve 11.12.): its horns (fh in the picture) stay at least 18 px below the text
 const fit=ty=>Math.max(W/iw,ty/(fy*ih),(GD-G)*V/((1-fy)*ih));
 let ty=G*V-top,sc=fit(ty);
 for(let k=0;k<3;k++){const need=tb+18+(fy-fh)*ih*sc;if(ty>=need)break;ty=need;sc=fit(ty)}
 const hH=Math.round(Math.max(GD*V-top+over,ty+(GD-G)*V+over)),w=iw*sc,h=ih*sc;
 hero.style.minHeight=hH+'px';
 img.style.cssText=`inset:auto;width:${w}px;height:${h}px;max-width:none;left:${W/2-fx*w}px;top:${ty-fy*h}px;object-fit:fill`}
let gT;const img0=document.querySelector('.hero img');
if(img0){img0.complete?gold():img0.addEventListener('load',gold);img0.addEventListener('load',gold)}
addEventListener('resize',()=>{clearTimeout(gT);gT=setTimeout(gold,80)});
document.fonts&&document.fonts.ready.then(gold);
"""


def main():
    import build_site as bs
    sport, eco, ser = facts()
    hub = {"sport": {"n": sport["n"]}, "eco": {"n": eco["n"]}, "ridge": ridge(ser), "rail": rail()}   # no names or results on the doors (Steve): whoever wants them clicks
    js = JS.replace("__HUB__", json.dumps(hub, ensure_ascii=False))
    js = bs.show_names(js) if hasattr(bs, "show_names") else js
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    open("site/hub.js", "w", encoding="utf-8").write(js)
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VJ__", hashlib.sha256(js.encode()).hexdigest()[:10]))
    open("site/index.html", "w", encoding="utf-8").write(page)
    print("hub:", sport["n"], "sport fields,", eco["n"], "economies")


if __name__ == "__main__":
    main()
