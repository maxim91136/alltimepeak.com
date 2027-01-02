"""AllTimePeak.com /economy/ (rules E1.0, RULES.md section Economy): builds site/economy/index.html, eco-data.js and eco.js
from results/economy_series_v1.csv, economy_v1.csv and economy_leader_v1.csv. No inline script (lab CSP).
Usage: python3 scripts/build_economy.py"""
import csv, hashlib, json, os, re

NAMES = {  # iso3: (en, de)
    "ARG": ("Argentina", "Argentinien"), "AUS": ("Australia", "Australien"), "BEL": ("Belgium", "Belgien"), "BRA": ("Brazil", "Brasilien"),
    "CAN": ("Canada", "Kanada"), "CHE": ("Switzerland", "Schweiz"), "CHN": ("China", "China"), "DEU": ("Germany", "Deutschland"),
    "EGY": ("Egypt", "Ägypten"), "ESP": ("Spain", "Spanien"), "FRA": ("France", "Frankreich"), "GBR": ("United Kingdom", "Vereinigtes Königreich"),
    "IDN": ("Indonesia", "Indonesien"), "IND": ("India", "Indien"), "IRN": ("Iran", "Iran"), "ITA": ("Italy", "Italien"), "JPN": ("Japan", "Japan"),
    "KOR": ("South Korea", "Südkorea"), "MEX": ("Mexico", "Mexiko"), "NGA": ("Nigeria", "Nigeria"), "NLD": ("Netherlands", "Niederlande"),
    "RUS": ("Russia", "Russland"), "SAU": ("Saudi Arabia", "Saudi-Arabien"), "SWE": ("Sweden", "Schweden"), "THA": ("Thailand", "Thailand"),
    "TUR": ("Türkiye", "Türkei"), "UKR": ("Ukraine", "Ukraine"), "USA": ("United States", "USA")}


RACE = ["USA", "CHN", "IND", "JPN", "DEU"]   # E1.2 race chart


def rd(fn):
    return list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))


def data():
    ser = {}
    for r in rd("economy_series_v1"):
        ser.setdefault(r["view"], {}).setdefault(r["iso3"], []).append([int(r["year"]), float(r["weight"]), float(r["prosperity"]) if r["prosperity"] else None])
    lead = {}
    for r in rd("economy_leader_v1"):
        lead.setdefault(r["view"], []).append([int(r["year"]), r["first"], float(r["lead"])])
    pub, frm = {}, {}
    for r in rd("economy_v1"):
        frm.setdefault(r["view"], {})[r["iso3"]] = int(r["series_from"])
        pub.setdefault(r["view"], {})[r["iso3"]] = [int(r["weight_peak_year"]), float(r["weight_peak"]), float(r["weight_today"]), float(r["weight_status"])]
    missing = {c for v in ser.values() for c in v} - set(NAMES)
    assert not missing, missing
    yr = {}
    for r in rd("economy_yearly_v1"):
        if r["iso3"] in RACE:
            yr.setdefault(r["view"], {}).setdefault(r["iso3"], []).append([int(r["year"]), float(r["weight"])])
    pop = {}
    for r in json.load(open("data/raw/worldbank/SP.POP.TOTL.json", encoding="utf-8"))[1]:
        if r["date"] == "2025" and r["value"] and r["countryiso3code"] in NAMES:
            pop[r["countryiso3code"]] = round(r["value"] / 1e6, 1)
    return {"s": ser, "l": lead, "p": pub, "n": NAMES, "f": frm, "y": yr, "pop": pop}


CSS = r"""
:root{--bg:#141c33;--bg2:#1a2440;--surf:#1f2a48;--surf2:#28365c;--line:#36466f;--ink:#f3f5fa;--mute:#bcc6da;--gold:#f2c46d;--goldf:#f2c46d;--you:#8cc8ff;--youf:#8cc8ff;--on:#141c33;
 --ridge:#2b3b63;--ridge2:#3a4d7c;--hdr:rgba(20,28,51,.9);--cUSA:#338ced;--cJPN:#e76624;--cIND:#00a888;--cCHN:#d28e05;--cDEU:#e24d8b;
 --disp:"Barlow Condensed","Arial Narrow",sans-serif;--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace;color-scheme:dark}
:root[data-theme=light]{--bg:#eef2f8;--bg2:#e4eaf4;--surf:#ffffff;--surf2:#eef2f8;--line:#cdd6e6;--ink:#141c33;--mute:#4a5571;--gold:#8a5a00;--goldf:#e2a73b;--you:#1d5bc2;--youf:#2f6fd8;--on:#ffffff;
 --ridge:#d3dbea;--ridge2:#bfcae0;--hdr:rgba(238,242,248,.92);--cUSA:#257de0;--cJPN:#f47230;--cIND:#00b894;--cCHN:#f2a600;--cDEU:#ee7fac;color-scheme:light}
*,*:before,*:after{box-sizing:border-box}[hidden]{display:none!important}
h1,h2,h3,p.big{text-wrap:balance}p,li{text-wrap:pretty}html{-webkit-text-size-adjust:100%}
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
.hero{text-align:center;padding:54px 0 8px}.hero .racel{margin:6px auto 4px}.book .c{display:inline-flex;align-items:center;gap:10px}.book .ico{width:28px;height:28px;flex:none;filter:drop-shadow(0 1px 3px rgba(0,0,0,.35))}.fico{display:block;width:84px;height:84px;margin:0 auto 14px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.4))}/* one top band for every area (Steve 09.12.: both pages alike, text only on dark sky): the picture is pinned by its own pixels, summit row 440, cut at row 790 of 1260, so the summit always sits just under the text */.pic{position:relative;isolation:isolate;color:#fff;--iw:max(100vw,1300px);text-align:center;padding:clamp(36px,5vh,56px) 0 0}.pic::before{content:"";position:absolute;z-index:-1;top:0;bottom:0;left:calc(50% - 50vw);width:100vw;-webkit-mask-image:linear-gradient(180deg,#000 80%,transparent);mask-image:linear-gradient(180deg,#000 80%,transparent);background:linear-gradient(180deg,rgba(5,9,20,.62) 0,rgba(5,9,20,.32) 55%,rgba(5,9,20,0) 78%),url(/img/economy-1400.webp) left clamp(100vw - var(--iw), 50vw - 0.65 * var(--iw), 0px) bottom calc(-470 * var(--iw) / 2400) / var(--iw) auto no-repeat,linear-gradient(180deg,#060a16,#09111f)}@media (min-width:1500px){.pic::before{background:linear-gradient(180deg,rgba(5,9,20,.62) 0,rgba(5,9,20,.32) 55%,rgba(5,9,20,0) 78%),url(/img/economy-2400.webp) left clamp(100vw - var(--iw), 50vw - 0.65 * var(--iw), 0px) bottom calc(-470 * var(--iw) / 2400) / var(--iw) auto no-repeat,linear-gradient(180deg,#060a16,#09111f)}}.pic .scene{height:calc(350 * var(--iw) / 2400 + 6px)}/* phones (Steve 13.12.): own picture with the area's sign in the visible sky, band 130px taller so it shows above the summit */@media (max-width:700px){.pic::before{background:linear-gradient(180deg,rgba(5,9,20,.62) 0,rgba(5,9,20,.32) 55%,rgba(5,9,20,0) 78%),url(/img/economy-m.webp) left clamp(100vw - var(--iw), 50vw - 0.65 * var(--iw), 0px) bottom calc(-470 * var(--iw) / 2400) / var(--iw) auto no-repeat,linear-gradient(180deg,#060a16,#09111f)}.pic .scene{height:calc(350 * var(--iw) / 2400 + 136px)}}.pic .kick{color:rgba(235,240,250,.8);margin:0 0 12px}.pic h1{color:#fff;font:800 clamp(40px,5.6vw,76px)/.95 var(--disp);margin:0 auto;max-width:min(100%,12.5em)}.pic .pl,.pic .sub{margin:16px auto 0;max-width:60ch}.pic .dare,.pic .sub{color:rgba(235,240,250,.88)}.pic h1,.pic .pl,.pic .sub,.pic .dare,.pic .kick{text-shadow:0 1px 14px rgba(3,6,14,.75)}body{overflow-x:clip}.hero .pic{margin-top:-54px}
.kick{font:600 13px/1.2 var(--sans);letter-spacing:.14em;color:var(--mute);margin:0 0 10px}
h1{font:800 clamp(44px,8vw,88px)/.95 var(--disp);margin:0 0 12px;letter-spacing:-.01em}
.sub{max-width:640px;margin:0 auto 18px;color:var(--mute);font-size:18px}
.views{display:inline-flex;gap:4px;padding:4px;border:1px solid var(--line);border-radius:999px;background:var(--surf);margin:4px 0 8px}
.views button{border:0;background:none;padding:8px 14px;border-radius:999px;font:600 14px/1 var(--sans)}.views button[aria-pressed=true]{background:var(--gold);color:var(--on)}
.range{width:100%;display:block;margin:6px auto 0;overflow:visible}
.range .ax{stroke:var(--line);stroke-width:1}.range .yr{fill:var(--mute);font:600 12px var(--mono)}
.range .rg{fill:var(--ridge);opacity:.45}.range .rl{fill:none;stroke:var(--ridge2);stroke-width:1.2}.range .rg.hi{opacity:1;fill-opacity:.1}.range .rl.hi{stroke-width:2.6}
.range .pk{fill:var(--goldf)}.range .td{fill:var(--youf)}.range .lb{fill:var(--ink);font:700 15px var(--disp);letter-spacing:.02em}
.range .lbs{fill:var(--mute);font:600 12px var(--mono)}.range .now{stroke:var(--youf);stroke-dasharray:3 4;stroke-width:1.5}
.range .nowt{fill:var(--youf);font:600 12px var(--mono)}
.range .gap{fill:var(--mute);opacity:.08}.range .gapt{fill:var(--mute);font:600 12px var(--mono)}
.note{color:var(--mute);font-size:14px;margin:6px auto 0;max-width:680px;text-align:center}
section{padding:72px 0 10px}.hero+section{padding-top:56px}
h2{font:800 clamp(30px,4.6vw,46px)/1 var(--disp);margin:0 0 8px;text-align:center}
.lead{text-align:center;color:var(--mute);max-width:640px;margin:0 auto 20px}
.focus{background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:26px 22px;text-align:center;max-width:760px;margin:0 auto}
.focus select{-webkit-appearance:none;appearance:none;font:700 20px/1.2 var(--disp);letter-spacing:.02em;background:var(--surf2) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3.5 6l4.5 4.5L12.5 6' fill='none' stroke='%23f2c46d' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") no-repeat right 16px center/16px;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:11px 46px 11px 46px;text-align:center;text-align-last:center;min-width:240px;cursor:pointer}
.focus select:hover{border-color:var(--goldf)}
:root[data-theme=light] .focus select{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3.5 6l4.5 4.5L12.5 6' fill='none' stroke='%238a5a00' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")}
.big{font:800 clamp(72px,14vw,140px)/.9 var(--disp);margin:14px 0 0;color:var(--youf)}
.big small{font-size:.32em;color:var(--mute);font-weight:700;display:block;margin-top:6px;letter-spacing:.02em}
.facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:22px 0 6px}
.facts div{background:var(--surf2);border-radius:14px;padding:12px 8px}.facts b{display:block;font:800 28px/1 var(--disp)}.facts span{font-size:13px;color:var(--mute)}
.facts .g b{color:var(--gold)}.facts .t b{color:var(--you)}
.spark{width:100%;height:120px;margin-top:10px}.spark svg{overflow:visible;display:block;width:100%;height:100%}#book{padding-top:clamp(44px,6vw,64px)}
.chart{width:100%;display:block;overflow:visible}.chart .ax{stroke:var(--line)}.chart .yr{fill:var(--mute);font:600 12px var(--mono)}
.chart .ln{fill:none;stroke:var(--mute);stroke-width:1.6;opacity:.55}.chart .ln.c{stroke:var(--goldf);stroke-width:2.8;opacity:1}.chart .ln.u{stroke:var(--youf);stroke-width:2.8;opacity:1}
.chart .nm{font:700 15px var(--disp);fill:var(--mute)}.chart .nm.c{fill:var(--goldf)}.chart .nm.u{fill:var(--youf)}.chart .x{fill:var(--bg);stroke:var(--goldf);stroke-width:2.5}
.chart .chart .ln2{fill:none;stroke-width:1.6;stroke-dasharray:5 5;opacity:.5}.xt{fill:var(--ink);font:600 13px var(--sans);paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}@media (max-width:600px){.chart .nm{font-size:13px}.xt{font-size:12px}}.chart .gr{stroke:var(--line);stroke-dasharray:2 5}.chart .gt{fill:var(--mute);font:600 11px var(--mono)}
.chart .tr{fill:none;stroke:var(--mute);stroke-width:1.3;opacity:.55}.chart .bb{fill:var(--youf);fill-opacity:.55;stroke:var(--youf)}.chart .bp{fill:var(--goldf)}.chart .bl{fill:var(--ink);font:600 12px var(--sans)}
.chart .wl{stroke:var(--mute);stroke-dasharray:4 4;opacity:.6}
.strip{display:flex;height:30px;border-radius:8px;overflow:hidden;max-width:900px;margin:0 auto}
.strip i{flex:1}.legend{display:flex;justify-content:center;gap:16px;flex-wrap:wrap;margin:10px 0 0;color:var(--mute);font-size:14px}.legend b{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.yrs{display:flex;justify-content:space-between;max-width:900px;margin:4px auto 0;font:600 12px var(--mono);color:var(--mute)}
.con{background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:22px;max-width:900px;margin:0 auto}
.ctl{display:grid;gap:8px;margin:0 0 16px}.ctl label{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:12px;align-items:center;font-weight:600}
.ctl input{width:100%;accent-color:var(--you)}.ctl output{font-family:var(--mono);min-width:7.5em;text-align:right}
.ctl p{margin:0;color:var(--mute);font-size:14px}
.ctl output{font-family:var(--sans);font-weight:600;color:var(--ink);text-align:left}.sorts{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;margin:4px 0 14px}.sorts button{border:1px solid var(--line);background:var(--surf2);border-radius:999px;padding:7px 12px;font:600 13px var(--sans)}.sorts button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
ol.book{list-style:none;margin:0;padding:0}
ol.book li{display:grid;grid-template-columns:2em minmax(0,1.3fr) minmax(0,1.6fr) 5.4em 5.4em 5.6em;gap:10px;align-items:center;padding:9px 4px;border-top:1px solid var(--line)}
ol.book li.h{white-space:nowrap;border-top:0;font:600 12px var(--sans);color:var(--mute);letter-spacing:.04em}
ol.book .n{font:700 14px var(--mono);color:var(--mute)}ol.book .c{font-weight:600}ol.book .v{font:600 14px var(--mono);text-align:right}
ol.book .g{color:var(--gold)}ol.book small{font:600 11px var(--sans);color:var(--mute)}ol.book .t{color:var(--you)}ol.book svg{width:100%;height:34px}
.st{height:8px;border-radius:99px;background:var(--surf2);position:relative}.st i{position:absolute;left:0;top:0;bottom:0;border-radius:99px;background:var(--youf)}
ol.book .stw{display:grid;gap:3px;font:600 13px var(--mono);text-align:right}
ol.book li.me{background:color-mix(in srgb,var(--you) 10%,transparent);border-radius:10px}
.how{max-width:760px;margin:0 auto}.how li{margin:0 0 10px}.src{font-size:14px;color:var(--mute)}
footer{padding:40px 0 60px;color:var(--mute);font-size:14px;text-align:center}footer a{margin:0 8px}
@media (max-width:480px){.hero .sub,.note{padding:0 12px}header .wrap{gap:6px;padding:0 10px}nav.area{margin-left:2px;gap:0}nav.area a{padding:7px 6px!important;font-size:12.5px!important}.tb{padding:7px 8px;font-size:12px}.brand svg{width:26px}}
@media (max-width:640px){nav.area a{padding:7px 9px;font-size:13px}.brand span{display:none}.facts{grid-template-columns:1fr}
 .con{padding:18px 12px}ol.book li{grid-template-columns:24px minmax(0,1fr) 64px 66px;gap:8px}ol.book .ico{width:22px;height:22px}ol.book li.h,ol.book li.h .v{letter-spacing:0;font:600 11.5px var(--sans)}ol.book .sk,ol.book .pkv{display:none}ol.book li.h .sk,ol.book li.h .pkv{display:none}}
@media (prefers-reduced-motion:no-preference){.range .rg{transition:opacity .3s}}
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AllTimePeak.com – Wer stand am höchsten? Die Wirtschaft der Länder</title>
<meta name="description" content="Wann hatte jedes große Land seinen wirtschaftlichen Gipfel, und wo steht es heute? Anteil an der Weltwirtschaft, Jahr für Jahr, aus Daten der Weltbank.">
__ROBOTS__<meta property="og:title" content="AllTimePeak.com – Wer stand am höchsten in der Weltwirtschaft?"><meta property="og:description" content="Der Anteil von 28 Ländern an der Weltwirtschaft seit 1960: wann ihr Gipfel war und wie weit sie heute davon entfernt sind. Daten: Weltbank, CC BY 4.0."><meta property="og:image" content="https://alltimepeak.com/og/economy-de.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><link rel="icon" href="/favicon.ico"><style>__FONTS____CSS__</style></head><body>
<header><div class="wrap"><a class="brand" href="/" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a>
<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" aria-current="page" id="aEco">Wirtschaft</a><a href="/history/" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a><a href="/video-games/" id="aGm">Videospiele</a></nav>
<span class="sp"></span><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="tb" id="th" aria-label="Hell oder dunkel">☾</button></div></header>
<main id="m"></main>
<footer><a href="/impressum" id="fImp">Impressum</a><a href="/datenschutz" id="fDat">Datenschutz</a><p id="fSrc"></p><p class="dl"><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p></footer>
<script src="/economy/eco-data.js?v=__VD__"></script><script src="/economy/eco.js?v=__VJ__"></script></body></html>
"""

JS = r"""
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',view='ppp',A=1,sortBy='today',focus=null;
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
const T={de:{ti:'AllTimePeak.com – Wer stand am höchsten? Die Wirtschaft der Länder',ds:'Wann hatte jedes große Land seinen wirtschaftlichen Gipfel, und wo steht es heute? Anteil an der Weltwirtschaft, Jahr für Jahr, aus Daten der Weltbank.',kick:'WIRTSCHAFT · {y} BIS 2025',h1:'Wer stand am höchsten?',sub:'Der Anteil jedes Landes an der Weltwirtschaft, Jahr für Jahr. Wann war sein Gipfel, und wo steht es heute?',
 ppp:'Kaufkraft',usd:'Dollar',pppN:'Kaufkraftbereinigt, ab 1990. Jeder Wert ist der Schnitt aus drei Jahren.',pppR:'Durchgezogen: kaufkraftbereinigt, ab 1990. Gestrichelt zum Vergleich: in US-Dollar zu Marktkursen. Anteil an der Weltwirtschaft in Prozent, Jahreswerte; Gipfel und Stand weiter unten sind Dreijahresschnitte.',usdR:'Durchgezogen: in US-Dollar zu Marktkursen, ab 1960, folgt den Wechselkursen. Gestrichelt zum Vergleich: kaufkraftbereinigt, ab 1990. Anteil an der Weltwirtschaft in Prozent, Jahreswerte; Gipfel und Stand weiter unten sind Dreijahresschnitte.',usdN:'In US-Dollar zu Marktkursen, ab 1960. Folgt den Wechselkursen. Jeder Wert ist der Schnitt aus drei Jahren.',
 today:'heute',peak:'Gipfel',ofWorld:'der Weltwirtschaft',
 fH:'Wo steht dein Land?',fL:'Anteil heute im Vergleich zu seinem eigenen Gipfel.',ofPeak:'seines Gipfels',
 fPeak:'Gipfel {y}',fNow:'Heute',fPc:'Pro Kopf',fPcT:'BIP im Vergleich zum Weltschnitt',share:'{x} % der Welt',
 nH:'Das Rennen um Platz 1',nL:'Die fünf größten Volkswirtschaften, Jahr für Jahr, ohne Glättung.',xOver:'{a} überholt {b}',sH:'Größe gegen pro Kopf',sL:'Rechts steht, wer viel Anteil hat. Oben, wer pro Kopf reich ist. Die Linie zeigt den Weg vom eigenen Gipfel bis heute, die Blase die Bevölkerung.',sX:'Anteil an der Weltwirtschaft',sY:'pro Kopf, Weltschnitt = 1',sW:'Weltschnitt',nPpp:'Nach Kaufkraft liegt China seit {y} vorn, gemessen an den Einzeljahren.',nUsd:'In Dollar liegen die USA durchgehend vorn.',
 bH:'Das Gipfelbuch',bL:'Alle Länder, die je mindestens 1 % der Weltwirtschaft erreicht haben, nach Kaufkraft oder in Dollar. Wer die 1 % nur nach Kaufkraft oder nur in Dollar erreichte, steht in der anderen Rechnung mit kleinerem Gipfel.',
 mix:'Größe',mix2:'Pro Kopf',mixT:'Ganz links zählt nur der Anteil an der Weltwirtschaft. Ganz rechts nur die Wirtschaftsleistung pro Kopf im Vergleich zum Weltschnitt. Dazwischen beides gemischt, als Index: Der höchste Wert eines Jahres ist 100.',
 mixV:{1:'nur Größe',0:'nur pro Kopf'},bLi:'Die 28 großen Volkswirtschaften, gemischt aus Größe und pro Kopf. Kleine reiche Staaten wie Luxemburg, Singapur oder Katar sind nicht dabei.',gapU:'Welt ohne Ostblock',from:'Daten ab {y}',mixM:'{a} % Größe',
 sToday:'Stand heute',sPeak:'Höchster Gipfel',sDrop:'Am tiefsten gefallen',
 cN:'#',cC:'Land',cS:'Verlauf',cP:'Gipfel',cT:'2023–25',cSt:'vom Gipfel',early:'spätestens',
 idx:'Index',
 howH:'So wird gemessen',how:['<b>Anteil:</b> Wirtschaftsleistung des Landes geteilt durch die der ganzen Welt. Hauptmaß kaufkraftbereinigt (ab 1990), zweite Sicht in US-Dollar (ab 1960).','<b>Pro Kopf:</b> Wirtschaftsleistung je Einwohner im Vergleich zum Weltschnitt. Das ist das BIP pro Kopf, nicht der Lebensstandard: Gewinnverschiebungen von Konzernen, Arbeitsstunden, Ungleichheit und Rüstung stecken mit drin. Beides steht nebeneinander und wird nicht mit festen Gewichten verrechnet. Mischen kannst du selbst.','<b>Drei Jahre gemittelt:</b> Jeder Wert ist der Schnitt aus drei Jahren und wird als Zeitraum genannt (Gipfel 1991–93, heute 2023–25). Der Gipfel ist der höchste dieser Werte. Wer die Nummer 1 war, steht dagegen für jedes einzelne Jahr: China überholte die USA nach Kaufkraft 2014.','<b>Prozent vom Gipfel</b> rechnet mit den ungerundeten Werten. Wer mit den gerundeten Zahlen nachrechnet, kann einen Prozentpunkt daneben liegen.','<b>„≤“ (spätestens)</b> heißt: Der Gipfel liegt am Anfang der Reihe und kann früher gewesen sein. <b>„Daten ab“</b> heißt: Die Reihe des Landes beginnt später, ein früherer Gipfel ist nicht beobachtet.','<b>Ein sinkender Anteil ist kein sinkender Wohlstand.</b> Die Welt wächst; wer langsamer wächst als der Rest, verliert Anteil und kann trotzdem reicher werden. In Dollar kann ein Absturz auch nur der Wechselkurs sein: Der Yen stand 1995 bei etwa 94 je Dollar, 2025 bei über 140.','<b>Grenzen der Daten:</b> Deutschland zählt ab 1991; davor rechnet die Weltbank ein Gesamtdeutschland zurück, das es nicht gab. Die Sowjetunion und der Ostblock fehlen vor 1990, darum sind die Dollar-Anteile davor zu hoch (grau hinterlegt). China meint das Festland; Taiwan steckt in der Weltsumme, wird von der Weltbank aber nicht einzeln geführt und fehlt deshalb.','<b>Zeitraum:</b> Kaufkraftwerte werden alle paar Jahre neu vermessen, zuletzt 2024. Der Abstand zum Gipfel deckt in Dollar 1962 bis 2025 ab, in Kaufkraft 1992 bis 2025. Vor 1960 gibt es nur Rekonstruktionen; hier bleibt das eine Lücke.'],
 src:'Daten: Weltbank, World Development Indicators (CC BY 4.0), Stand November 2026. Ein Ergebnis ist ein Modell, kein Beweis.',
 imp:'Impressum',dat:'Datenschutz',sport:'Sport',eco:'Wirtschaft',shV:{ppp:'nach Kaufkraft',usd:'in US-Dollar'},shR:'Anteil an der Weltwirtschaft {v}: Heute liegt {a} vorn mit {x} %. Höchster Gipfel seit {s}: {b} mit {y} % ({w}).',shC:'{n}: heute bei {p} % vom eigenen wirtschaftlichen Gipfel ({w}). Anteil an der Weltwirtschaft {v}: {x} % statt {y} %.',shN:'Das Rennen um Platz 1 in der Weltwirtschaft {v}: {o}.',shN0:'Das Rennen um Platz 1 in der Weltwirtschaft {v}: {a} liegt seit {y} vorn.',rangeA:'Gebirge der Weltwirtschaft: Anteil jedes Landes über die Jahre'},
 en:{ti:'AllTimePeak.com – Who stood highest? The world’s economies',ds:'When did each large economy reach its peak, and where does it stand today? Share of the world economy, year by year, from World Bank data.',kick:'ECONOMY · {y} TO 2025',h1:'Who stood highest?',sub:'Each country’s share of the world economy, year by year. When was its peak, and where does it stand today?',
 ppp:'Purchasing power',usd:'US dollars',pppN:'Adjusted for purchasing power, from 1990. Each value is a three-year average.',pppR:'Solid: adjusted for purchasing power, from 1990. Dashed for comparison: in US dollars at market rates. Share of the world economy in percent, single years; peaks and today further down are three-year averages.',usdR:'Solid: in US dollars at market rates, from 1960, follows exchange rates. Dashed for comparison: adjusted for purchasing power, from 1990. Share of the world economy in percent, single years; peaks and today further down are three-year averages.',usdN:'In US dollars at market rates, from 1960. Follows exchange rates. Each value is a three-year average.',
 today:'today',peak:'peak',ofWorld:'of the world economy',
 fH:'Where does your country stand?',fL:'Today’s share compared with its own peak.',ofPeak:'of its peak',
 fPeak:'Peak {y}',fNow:'Today',fPc:'Per person',fPcT:'GDP compared with the world average',share:'{x}% of the world',
 nH:'The race for number one',nL:'The five largest economies, year by year, unsmoothed.',xOver:'{a} overtakes {b}',sH:'Size against per person',sL:'Right means a large share. Up means rich per person. The line shows the path from its own peak to today, and the bubble size shows the population.',sX:'share of the world economy',sY:'per person, world average = 1',sW:'world average',nPpp:'In purchasing power China has led since {y}, by single years.',nUsd:'In dollars the United States has led throughout.',
 bH:'The peak book',bL:'Every country that ever reached at least 1% of the world economy, in purchasing power or in dollars. Countries that reached 1% in only one of the two views appear in the other with a smaller peak.',
 mix:'Size',mix2:'Per person',mixT:'Far left counts only the share of the world economy. Far right only output per person against the world average. In between a mix of both, as an index: the highest value of a year is 100.',
 mixV:{1:'size only',0:'per person only'},bLi:'The 28 large economies, mixed from size and per person. Small rich states such as Luxembourg, Singapore or Qatar are not included.',gapU:'world without the Eastern bloc',from:'data from {y}',mixM:'{a}% size',
 sToday:'Today',sPeak:'Highest peak',sDrop:'Biggest fall',
 cN:'#',cC:'Country',cS:'Path',cP:'Peak',cT:'2023–25',cSt:'of peak',early:'by',
 idx:'Index',
 howH:'How it is measured',how:['<b>Share:</b> a country’s output divided by the world’s. Main measure in purchasing power (from 1990), second view in US dollars (from 1960).','<b>Per person:</b> output per person against the world average. That is GDP per person, not living standard: profit shifting, hours worked, inequality and arms output are in it. Both stand side by side and are not combined with set weights; you can mix them yourself.','<b>Three-year means:</b> each value is the average of three years and is named as a span (peak 1991–93, today 2023–25). The peak is the highest of these. Who was number one is shown for every single year instead: China passed the United States in purchasing power in 2014.','<b>Percent of peak</b> uses the unrounded values; from the rounded figures shown it can come out a point higher or lower.','<b>“≤” (by)</b> means the peak lies at the start of the series and may have been earlier. <b>“data from”</b> means the country’s series starts later; an earlier peak is not observed.','<b>A falling share is not falling wealth.</b> The world grows; whoever grows more slowly than the rest loses share and can still get richer. In dollars a fall can be just the exchange rate: the yen stood at about 94 per dollar in 1995 and above 140 in 2025.','<b>Limits of the data:</b> Germany counts from 1991; before that the World Bank carries back a unified Germany that did not exist. The Soviet Union and the Eastern bloc are missing before 1990, so dollar shares before then are too high (shaded). China means the mainland; Taiwan is in the world total but not listed separately by the World Bank, so it is missing.','<b>Time span:</b> Purchasing-power levels are re-benchmarked every few years, last in 2024. The distance to the peak spans 1962 to 2025 in dollars and 1992 to 2025 in purchasing power. Before 1960 there are only reconstructions; here that stays a gap.'],
 src:'Data: World Bank, World Development Indicators (CC BY 4.0), as of November 2026. Every result is a model, not a proof.',
 imp:'Legal notice',dat:'Privacy',sport:'Sport',eco:'Economy',shV:{ppp:'by purchasing power',usd:'in US dollars'},shR:'Share of the world economy {v}: today {a} leads with {x}%. Highest peak since {s}: {b} with {y} % ({w}).',shC:'{n}: today at {p}% of its own economic peak ({w}). Share of the world economy {v}: {x}% instead of {y}%.',shN:'The race for first place in the world economy {v}: {o}.',shN0:'The race for first place in the world economy {v}: {a} has led since {y}.',rangeA:'The world economy as a mountain range: each country’s share over the years'}};
const win=y=>`${y-2}–${String(y).slice(2)}`;
const num=(x,d=1)=>{const s=x.toFixed(d);return lang==='de'?s.replace('.',','):s},fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),nm=c=>ECO.n[c][lang==='de'?1:0];
// value under the mix: weight^a * prosperity^(1-a) of the smoothed series (E1.0 point 7); a=1 is the published weight
function series(c){const S=ECO.s[view][c]||[];if(A===1)return S.map(r=>[r[0],r[1]]);return S.filter(r=>r[2]!=null).map(r=>[r[0],Math.pow(r[1],A)*Math.pow(r[2],1-A)])}
function stat(c){const S=series(c);if(!S.length)return null;let pk=S[0];for(const r of S)if(r[1]>pk[1]+1e-12)pk=r;const now=S[S.length-1];
 return {c,S,py:pk[0],pv:pk[1],tv:now[1],ty:now[0],st:100*now[1]/pk[1],early:pk[0]===S[0][0]}}
function all(){return Object.keys(ECO.s[view]).map(stat).filter(Boolean)}
// E1.1 point 5: between size and per head the value is an index, the largest value of each year = 100
let YMAX={};function idx(){YMAX={};if(A===1)return;for(const c of Object.keys(ECO.s[view]))for(const [y,v] of series(c))YMAX[y]=Math.max(YMAX[y]||0,v)}
const ix=(v,y)=>A===1?v:100*v/YMAX[y];
const pkLab=s=>{const t=T[lang],late=ECO.f[view][s.c]>(view==='ppp'?1990:1960);return (s.early&&!late?t.early+' ':'')+win(s.py)+(s.early&&late?' · '+fill(t.from,{y:ECO.f[view][s.c]}):'')};
const pct=()=>lang==='de'?' %':'%';   // German sets a space before the sign, English does not
function fmtV(v,y){return A===1?num(v,1)+pct():num(ix(v,y),0)}
const FOCUS=['USA','CHN','JPN','DEU','IND'],cv=c=>`var(--c${c})`;
function range(){idx();const W=Math.min(1040,innerWidth-24),H=Math.round(Math.max(260,Math.min(420,W*.42))),P=34,B=H-30,list=all();
 const y0=view==='ppp'?1992:1962,y1=2025,mx=Math.max(...list.map(s=>s.pv))*1.12,X=y=>P+(W-2*P)*(y-y0)/(y1-y0),Y=v=>B-(B-30)*v/mx;
 let g='';if(view==='usd')g+=`<rect class="gap" x="${X(y0)}" y="18" width="${X(1990)-X(y0)}" height="${B-18}"/><text class="gapt" x="${(X(y0)+X(1990))/2}" y="${B-10}" text-anchor="middle">${T[lang].gapU}</text>`;
 const order=[...list].sort((a,b)=>FOCUS.includes(a.c)-FOCUS.includes(b.c)||b.pv-a.pv);
 for(const s of order){const hi=FOCUS.includes(s.c),pts=s.S.map(([y,v])=>X(y).toFixed(1)+' '+Y(v).toFixed(1)),st=hi?` style="fill:${cv(s.c)};stroke:${cv(s.c)}"`:'';
  g+=`<path class="rg${hi?' hi':''}"${hi?` style="fill:${cv(s.c)}"`:''} d="M${X(s.S[0][0]).toFixed(1)} ${B}L${pts.join('L')}L${X(s.S[s.S.length-1][0]).toFixed(1)} ${B}Z"><title>${esc(nm(s.c))}</title></path><path class="rl${hi?' hi':''}"${hi?` style="stroke:${cv(s.c)}"`:''} d="M${pts.join('L')}"/>`}
 for(const y of [y0,1980,1990,2000,2010,2020,y1].filter((y,i,a)=>y>=y0&&a.indexOf(y)===i))g+=`<text class="yr" x="${X(y)}" y="${H-8}" text-anchor="middle">${y}</text>`;
 g+=`<line class="ax" x1="${P}" x2="${W-P}" y1="${B}" y2="${B}"/><line class="now" x1="${X(y1)}" x2="${X(y1)}" y1="18" y2="${B}"/><text class="nowt" x="${X(y1)-6}" y="16" text-anchor="end">${T[lang].today}</text>`;
 const lab=FOCUS.filter(c=>list.some(s=>s.c===c)).map(c=>list.find(s=>s.c===c)).sort((a,b)=>b.pv-a.pv).slice(0,W<600?3:5),used=[];
 for(const s of lab){const x=X(s.py),y=Y(s.pv);let ly=y-12;while(used.some(u=>Math.abs(u[0]-x)<130&&Math.abs(u[1]-ly)<30))ly-=30;used.push([x,ly]);
  const anc=x>W*.8?'end':x<W*.2?'start':'middle',lx=anc==='start'?Math.max(x,P+2):x,sw=anc==='end'?lx-8-nm(s.c).length*8.2:anc==='start'?lx:lx-nm(s.c).length*4.1;
  g+=`<circle cx="${x}" cy="${y}" r="5.5" style="fill:${cv(s.c)}"/><circle cx="${X(s.ty)}" cy="${Y(s.tv)}" r="5" style="fill:var(--bg);stroke:${cv(s.c)};stroke-width:2.5"/>`;
  g+=`<rect x="${(anc==='start'?lx:anc==='end'?sw:sw-12).toFixed(1)}" y="${ly-25}" width="8" height="8" rx="2" style="fill:${cv(s.c)}"/><text class="lb" x="${anc==='start'?lx+12:lx}" y="${ly-16}" text-anchor="${anc}">${esc(nm(s.c))}</text><text class="lbs" x="${lx}" y="${ly}" text-anchor="${anc}">${pkLab(s)} · ${fmtV(s.pv,s.py)}</text>`}
 return `<svg class="range" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(T[lang].rangeA)}">${g}</svg>`}
function spark(s,w,h,big){const ys=s.S.map(r=>r[0]),vs=s.S.map(r=>r[1]),y0=view==='ppp'?1992:1962,mx=Math.max(...vs)*1.08,X=y=>3+(w-6)*(y-y0)/(2025-y0),Y=v=>h-3-(h-8)*v/mx;
 let d='';s.S.forEach(([y,v],i)=>{d+=(i?'L':'M')+X(y).toFixed(1)+' '+Y(v).toFixed(1)});
 const dot=(x,y,c)=>`<path d="M${x} ${y}h0" stroke="var(--${c}f)" stroke-width="${big?11:7}" stroke-linecap="round" vector-effect="non-scaling-stroke"/>`;   // stays round when the picture is stretched
 const area=d+`L${X(ys[ys.length-1]).toFixed(1)} ${h}L${X(ys[0]).toFixed(1)} ${h}Z`;
 return `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true"><path d="${area}" fill="var(--ridge)" opacity=".7"/><path d="${d}" fill="none" stroke="var(--mute)" stroke-width="${big?2:1.4}" vector-effect="non-scaling-stroke"/>${dot(X(s.py),Y(s.pv),'gold')}${dot(X(s.ty),Y(s.tv),'you')}</svg>`}
function focusHTML(){idx();const t=T[lang],c=(focus||home()),s=stat(c),P=(ECO.s[view][c]||[]).filter(r=>r[2]!=null),pc=P.length?P[P.length-1][2]:null;
 const opts=Object.keys(ECO.s[view]).sort((a,b)=>nm(a).localeCompare(nm(b),lang)).map(k=>`<option value="${k}"${k===c?' selected':''}>${esc(nm(k))}</option>`).join('');
 return `<div class="focus">${icoL(c,'fico',84)}<select id="fsel" autocomplete="off" aria-label="${esc(t.cC)}">${opts}</select>
 <p class="big">${num(s.st,0)+pct()}<small>${t.ofPeak}</small></p>
 <div class="facts"><div class="g"><b>${win(s.py)}</b><span>${fill(t.fPeak,{y:''}).trim()} · ${A===1?fill(t.share,{x:num(s.pv)}):'Index '+num(ix(s.pv,s.py),0)}${s.early?' · '+pkLab(s).split(' · ').pop().replace(win(s.py),'').trim()||'':''}</span></div>
 <div class="t"><b>${A===1?num(s.tv)+pct():'Index '+num(ix(s.tv,s.ty),0)}</b><span>${t.fNow} · ${win(s.ty)}</span></div>
 <div><b>${pc!=null?num(pc,1)+'×':'–'}</b><span>${t.fPc} · ${t.fPcT}</span></div></div>
 <div class="spark">${spark(s,700,120,true)}</div></div>`}
function stripHTML(){const t=T[lang],L=ECO.l[view],col={USA:'var(--you)',CHN:'var(--gold)',JPN:'var(--mute)'};const seen=[...new Set(L.map(r=>r[1]))];
 const first=L.find(r=>r[1]==='CHN');
 return `<div class="strip" role="img" aria-label="${esc(t.nH)}">${L.map(r=>`<i style="background:${col[r[1]]||'var(--line)'}" title="${r[0]}: ${esc(nm(r[1]))}"></i>`).join('')}</div>
 <div class="yrs"><span>${L[0][0]}</span><span>2025</span></div><div class="legend">${seen.map(c=>`<span><b style="background:${col[c]||'var(--line)'}"></b>${esc(nm(c))}</span>`).join('')}</div>
 <p class="lead" style="margin-top:14px">${view==='ppp'&&first?fill(t.nPpp,{y:first[0]}):t.nUsd}</p>`}
function raceHTML(){const t=T[lang],Y=ECO.y[view],Y2=ECO.y[view==='ppp'?'usd':'ppp'],cs=Object.keys(Y),W=Math.min(1000,innerWidth-24),H=Math.round(Math.max(260,Math.min(400,W*.42))),P=34,R=W<600?92:110,B=H-28;
 const ys=Y.USA.map(r=>r[0]),y0=ys[0],y1=ys[ys.length-1],mx=Math.max(...cs.flatMap(c=>Y[c].map(r=>r[1])),...Object.keys(Y2).flatMap(c=>Y2[c].filter(r=>r[0]>=y0).map(r=>r[1])))*1.08,X=y=>P+(W-P-R)*(y-y0)/(y1-y0),V=v=>B-(B-16)*v/mx;
 let g='';for(const v of [10,20,30,40].filter(v=>v<mx))g+=`<line class="gr" x1="${P}" x2="${W-R}" y1="${V(v)}" y2="${V(v)}"/><text class="gt" x="${P-6}" y="${V(v)+4}" text-anchor="end">${v}</text>`;
 const ends=[];
 for(const c of ['DEU','JPN','IND','USA','CHN'].filter(c=>Y2[c])){const P=Y2[c].filter(r=>r[0]>=y0&&r[0]<=y1);if(P.length<2)continue;g+=`<path class="ln2" style="stroke:${cv(c)};fill:none;stroke-width:1.6;stroke-dasharray:5 5;opacity:.55" d="${P.map((r,i)=>(i?'L':'M')+X(r[0]).toFixed(1)+' '+V(r[1]).toFixed(1)).join('')}"/>`}
 for(const c of ['DEU','JPN','IND','USA','CHN'].filter(c=>Y[c])){const d=Y[c].map((r,i)=>(i?'L':'M')+X(r[0]).toFixed(1)+' '+V(r[1]).toFixed(1)).join('');g+=`<path class="ln" style="stroke:${cv(c)};opacity:1;stroke-width:${c==='CHN'||c==='USA'?2.8:2}" d="${d}"/>`;const l=Y[c][Y[c].length-1];ends.push([c,V(l[1])])}
 ends.sort((a,b)=>a[1]-b[1]);for(let i=1;i<ends.length;i++)if(ends[i][1]-ends[i-1][1]<17)ends[i][1]=ends[i-1][1]+17;
 for(const [c,y] of ends)g+=`<rect x="${X(y1)+8}" y="${y-4}" width="8" height="8" rx="2" style="fill:${cv(c)}"/><text class="nm" style="fill:var(--ink)" x="${X(y1)+20}" y="${y+5}">${esc(nm(c))}</text>`;
 const L=ECO.l[view];for(let i=1;i<L.length;i++)if(L[i][1]!==L[i-1][1]){const a=L[i][1],b=L[i-1][1],yy=L[i][0],va=Y[a]&&Y[a].find(r=>r[0]===yy);if(!va)continue;const x=X(yy),y=V(va[1]);
  const s=`${fill(t.xOver,{a:esc(nm(a)),b:esc(nm(b))})} · ${yy}`;g+=`<circle class="x" style="stroke:var(--ink)" cx="${x}" cy="${y}" r="7"/><text class="xt" x="${Math.min(x,W-R-20-s.length*3.5)}" y="${y-16}" text-anchor="middle">${s}</text>`}
 for(const yy of [y0,1970,1980,1990,2000,2010,2020,y1].filter((v,i,a)=>v>=y0&&(v===y0||v-y0>=6)&&(v===y1||y1-v>=4)&&a.indexOf(v)===i))g+=`<text class="yr" x="${X(yy)}" y="${H-6}" text-anchor="middle">${yy}</text>`;
 return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t.nH)}"><line class="ax" x1="${P}" x2="${W-R}" y1="${B}" y2="${B}"/>${g}</svg>`}
function scatterHTML(){const t=T[lang],L=all().filter(s=>s.c in ECO.pop),W=Math.min(1000,innerWidth-24),H=Math.round(Math.max(320,Math.min(520,W*.55))),P=46,B=H-34;
 const pc={};for(const c of L.map(s=>s.c))pc[c]=(ECO.s[view][c]||[]).filter(r=>r[2]!=null);
 const xs=L.flatMap(s=>pc[s.c].map(r=>r[1])),ps=L.flatMap(s=>pc[s.c].map(r=>r[2]));
 const xl=Math.log(Math.max(.2,Math.min(...xs)*.8)),xh=Math.log(Math.max(...xs)*1.25),X=v=>P+(W-P-20)*(Math.log(v)-xl)/(xh-xl),lo=Math.log(Math.min(...ps)*.8),hi=Math.log(Math.max(...ps)*1.25),Yv=v=>B-(B-14)*(Math.log(v)-lo)/(hi-lo);
 let g=`<line class="ax" x1="${P}" x2="${W-20}" y1="${B}" y2="${B}"/><line class="ax" x1="${P}" x2="${P}" y1="14" y2="${B}"/><line class="wl" x1="${P}" x2="${W-20}" y1="${Yv(1)}" y2="${Yv(1)}"/><text class="gt" x="${P+6}" y="${Yv(1)-6}">${t.sW}</text>`;
 for(const v of [0.25,0.5,1,2,4,8].filter(v=>Math.log(v)>lo&&Math.log(v)<hi))g+=`<text class="gt" x="${P-6}" y="${Yv(v)+4}" text-anchor="end">${num(v,v<1?2:0)}×</text>`;
 for(const v of [0.5,1,2,5,10,20,40].filter(v=>Math.log(v)>xl&&Math.log(v)<xh))g+=`<text class="gt" x="${X(v)}" y="${B+16}" text-anchor="middle">${num(v,v<1?1:0)}${pct()}</text>`;
 const used=[],lab=new Set([...L].sort((a,b)=>b.tv-a.tv).slice(0,W<600?6:12).map(s=>s.c));
 for(const s of [...L].sort((a,b)=>ECO.pop[b.c]-ECO.pop[a.c])){const P2=pc[s.c].filter(r=>r[0]>=s.py);if(!P2.length)continue;const pk=pc[s.c].find(r=>r[0]===s.py)||P2[0],now=P2[P2.length-1];
  if(P2.length>1)g+=`<path class="tr" d="${P2.map((r,i)=>(i?'L':'M')+X(r[1]).toFixed(1)+' '+Yv(r[2]).toFixed(1)).join('')}"/>`;
  const rr=Math.max(4,Math.sqrt(ECO.pop[s.c])*(W<600?.55:.8));g+=`<circle class="bp" cx="${X(pk[1])}" cy="${Yv(pk[2])}" r="3.5"/><circle class="bb" cx="${X(now[1])}" cy="${Yv(now[2])}" r="${rr.toFixed(1)}"><title>${esc(nm(s.c))}</title></circle>`;
  if(lab.has(s.c)){const w=nm(s.c).length*7,right=X(now[1])+rr+4,lx=right+w>W-2?X(now[1])-rr-4-w:right,ly=Yv(now[2])+4;if(!used.some(u=>lx<u[0]+u[2]&&u[0]<lx+w&&Math.abs(u[1]-ly)<14)){used.push([lx,ly,w]);g+=`<text class="bl" x="${lx}" y="${ly}">${esc(nm(s.c))}</text>`}}}
 g+=`<text class="gt" x="${W-20}" y="${H-2}" text-anchor="end">${t.sX} →</text><text class="gt" x="${P+6}" y="22">↑ ${t.sY}</text>`;
 return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t.sH)}">${g}</svg>`}
// gold landscape coin per country (Gemini, 10.12.2026), assets/country-icons -> site/img/land
const icoL=(c,k,w)=>`<img class="${k}" src="/img/land/${c}.webp" alt="" width="${w}" height="${w}" loading="lazy">`;
// first place by single years (not smoothed), the finding of the former race chart
function first1(){const t=T[lang],L=ECO.l[view],c=L.find(r=>r[1]==='CHN');return view==='ppp'&&c?fill(t.nPpp,{y:c[0]}):t.nUsd}
function bookHTML(){idx();const t=T[lang],L=all(),me=(focus||home());
 L.sort(sortBy==='today'?(a,b)=>b.tv-a.tv:sortBy==='peak'?(a,b)=>b.pv-a.pv:(a,b)=>a.st-b.st);
 const sb=(k,l)=>`<button data-sort="${k}" aria-pressed="${sortBy===k}">${l}</button>`;
 return `<div class="con"><div class="ctl"><label><span>${t.mix}</span><input id="mix" type="range" min="0" max="10" step="1" value="${Math.round((1-A)*10)}" aria-label="${t.mix} – ${t.mix2}"><span>${t.mix2}</span></label>
 <p>${t.mixT} <output id="mixo">${A===1?t.mixV[1]:A===0?t.mixV[0]:fill(t.mixM,{a:Math.round(A*100)})}</output></p></div>
 <div class="sorts">${sb('today',t.sToday)}${sb('peak',t.sPeak)}${sb('drop',t.sDrop)}</div>
 <ol class="book"><li class="h"><span>${t.cN}</span><span>${t.cC}</span><span class="sk">${t.cS}</span><span class="v pkv">${t.cP}</span><span class="v">${t.cT}</span><span class="v">${t.cSt}</span></li>
 ${L.map((s,i)=>`<li${s.c===me?' class="me"':''}><span class="n">${i+1}</span><span class="c">${icoL(s.c,'ico',28)}${esc(nm(s.c))}</span><span class="sk">${spark(s,220,34)}</span>
 <span class="v g pkv">${s.early&&ECO.f[view][s.c]<=(view==='ppp'?1990:1960)?'≤':''}${win(s.py)}<br>${fmtV(s.pv,s.py)}${s.early&&ECO.f[view][s.c]>(view==='ppp'?1990:1960)?`<br><small>${fill(T[lang].from,{y:ECO.f[view][s.c]})}</small>`:''}</span><span class="v t">${fmtV(s.tv,s.ty)}</span><span class="stw">${num(s.st,0)+pct()}<span class="st"><i style="width:${Math.min(100,s.st).toFixed(1)}%"></i></span></span></li>`).join('')}</ol></div>`}
const dr=(id,h,x)=>`<details class="dr" id="${id}"${OPEN[id]?' open':''}><summary>${h}</summary><div class="in">${x}</div></details>`,OPEN={};
document.addEventListener('toggle',e=>{const d=e.target;if(d.classList&&d.classList.contains('dr'))OPEN[d.id]=d.open},true);
const ul=a=>`<ul>${a.map(x=>`<li>${x}</li>`).join('')}</ul>`;
function render(){const t=T[lang];document.documentElement.lang=lang;document.title=t.ti;document.querySelector('meta[name=description]').content=t.ds;document.documentElement.dataset.theme=theme;
 $('th').textContent=theme==='dark'?'☀':'☾';document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=lang==='de'?'Geschichte':'History';$('aQ').textContent=lang==='de'?'Fragen':'Questions';$('aBk').textContent=lang==='de'?'Bücher':'Books';$('aGm').textContent=lang==='de'?'Videospiele':'Video games';$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';$('fSrc').textContent=t.src;
 const vb=k=>`<button data-view="${k}" aria-pressed="${view===k}">${t[k]}</button>`;
 $('m').innerHTML=`<section class="hero wrap"><div class="pic"><p class="kick">${fill(t.kick,{y:view==='ppp'?1990:1960})}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div><div class="views">${vb('ppp')}${vb('usd')}</div><p class="lead racel">${t.nL}</p>${raceHTML()}<p class="note">${view==='ppp'?t.pppR:t.usdR}</p>${shareBar('r')}</section>
 <section class="wrap" id="land"><h2>${t.fH}</h2><p class="lead">${t.fL}</p>${focusHTML()}${shareBar('c')}</section>
 <section class="wrap"><h2>${t.sH}</h2><p class="lead">${t.sL}</p>${scatterHTML()}</section>
 <section class="wrap" id="book"><h2>${t.bH}</h2><p class="lead">${A===1?t.bL:t.bLi}</p>${bookHTML()}</section>
 <section class="wrap drs">${dr('d-how',t.howH,ul(t.how))}</section>`}
document.addEventListener('click',e=>{const v=e.target.closest('[data-view]');if(v){view=v.dataset.view;const y=scrollY;render();scrollTo(0,y);hashSet();return}
 const s=e.target.closest('[data-sort]');if(s){sortBy=s.dataset.sort;const y=scrollY;render();scrollTo(0,y);return}
 const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
document.addEventListener('change',e=>{if(e.target.id==='fsel'){focus=e.target.value;const y=scrollY;render();scrollTo(0,y);hashSet()}
 if(e.target.id==='mix'){A=1-(+e.target.value)/10;const y=scrollY;render();scrollTo(0,y);const m=$('mix');if(m)m.focus()}});
document.addEventListener('input',e=>{if(e.target.id==='mix'){const a=1-(+e.target.value)/10,t=T[lang];$('mixo').textContent=a===1?t.mixV[1]:a===0?t.mixV[0]:fill(t.mixM,{a:Math.round(a*100)})}});
function hashSet(){history.replaceState(null,'',location.pathname+location.search+'#v='+view+(focus?'&c='+focus:''))}
const H0=new URLSearchParams(location.hash.slice(1));if(H0.get('v')==='ppp'||H0.get('v')==='usd')view=H0.get('v');if(H0.get('c')&&ECO.s[view][H0.get('c')])focus=H0.get('c');
// providers of the share bar, always in plain shares (not the size/per-head index)
const ISO2={"AW":"ABW","ZH":"AFE","AF":"AFG","A9":"AFR","ZI":"AFW","AO":"AGO","AL":"ALB","AD":"AND","1A":"ARB","AE":"ARE","AR":"ARG","AM":"ARM","AS":"ASM","AG":"ATG","AU":"AUS","AT":"AUT","AZ":"AZE","BI":"BDI","B4":"BEA","B7":"BEC","BE":"BEL","BJ":"BEN","BF":"BFA","BD":"BGD","BG":"BGR","B1":"BHI","BH":"BHR","BS":"BHS","BA":"BIH","B2":"BLA","BY":"BLR","BZ":"BLZ","B3":"BMN","BM":"BMU","BO":"BOL","BR":"BRA","BB":"BRB","BN":"BRN","B6":"BSS","BT":"BTN","BW":"BWA","C9":"CAA","CF":"CAF","CA":"CAN","C4":"CEA","B8":"CEB","C5":"CEU","CH":"CHE","JG":"CHI","CL":"CHL","CN":"CHN","CI":"CIV","C6":"CLA","C7":"CME","CM":"CMR","CD":"COD","CG":"COG","CO":"COL","KM":"COM","CV":"CPV","CR":"CRI","C8":"CSA","S3":"CSS","CU":"CUB","CW":"CUW","KY":"CYM","CY":"CYP","CZ":"CZE","D4":"DEA","D7":"DEC","DE":"DEU","DJ":"DJI","D2":"DLA","DM":"DMA","D3":"DMN","DK":"DNK","N6":"DNS","DO":"DOM","D5":"DSA","F6":"DSF","D6":"DSS","DZ":"DZA","4E":"EAP","V2":"EAR","Z4":"EAS","7E":"ECA","Z7":"ECS","EC":"ECU","EG":"EGY","XC":"EMU","ER":"ERI","ES":"ESP","EE":"EST","ET":"ETH","EU":"EUU","F2":"FCV","FI":"FIN","FJ":"FJI","FR":"FRA","FO":"FRO","FM":"FSM","6F":"FXS","GA":"GAB","GB":"GBR","GE":"GEO","GH":"GHA","GI":"GIB","GN":"GIN","GM":"GMB","GW":"GNB","GQ":"GNQ","GR":"GRC","GD":"GRD","GL":"GRL","GT":"GTM","GU":"GUM","GY":"GUY","XD":"HIC","HK":"HKG","HN":"HND","XE":"HPC","HR":"HRV","HT":"HTI","HU":"HUN","ZB":"IBB","XF":"IBD","ZT":"IBT","XG":"IDA","XH":"IDB","ID":"IDN","XI":"IDX","IM":"IMN","IN":"IND","XY":"INX","IE":"IRL","IR":"IRN","IQ":"IRQ","IS":"ISL","IL":"ISR","IT":"ITA","JM":"JAM","JO":"JOR","JP":"JPN","KZ":"KAZ","KE":"KEN","KG":"KGZ","KH":"KHM","KI":"KIR","KN":"KNA","KR":"KOR","KW":"KWT","XJ":"LAC","LA":"LAO","LB":"LBN","LR":"LBR","LY":"LBY","LC":"LCA","ZJ":"LCN","XL":"LDC","XM":"LIC","LI":"LIE","LK":"LKA","XN":"LMC","XO":"LMY","LS":"LSO","V3":"LTE","LT":"LTU","LU":"LUX","LV":"LVA","MO":"MAC","MF":"MAF","MA":"MAR","MC":"MCO","MD":"MDA","M1":"MDE","MG":"MDG","MV":"MDV","ZQ":"MEA","MX":"MEX","MH":"MHL","XP":"MIC","MK":"MKD","ML":"MLI","MT":"MLT","MM":"MMR","XQ":"MNA","ME":"MNE","MN":"MNG","MP":"MNP","MZ":"MOZ","MR":"MRT","MU":"MUS","MW":"MWI","MY":"MYS","XU":"NAC","M2":"NAF","NA":"NAM","NC":"NCL","NE":"NER","NG":"NGA","NI":"NIC","NL":"NLD","NO":"NOR","NP":"NPL","6X":"NRS","NR":"NRU","6N":"NXS","NZ":"NZL","OE":"OED","OM":"OMN","S4":"OSS","PK":"PAK","PA":"PAN","PE":"PER","PH":"PHL","PW":"PLW","PG":"PNG","PL":"POL","V1":"PRE","PR":"PRI","KP":"PRK","PT":"PRT","PY":"PRY","PS":"PSE","S2":"PSS","V4":"PST","PF":"PYF","QA":"QAT","RO":"ROU","R6":"RRS","RU":"RUS","RW":"RWA","8S":"SAS","SA":"SAU","SD":"SDN","SN":"SEN","SG":"SGP","SB":"SLB","SL":"SLE","SV":"SLV","SM":"SMR","SO":"SOM","RS":"SRB","ZF":"SSA","SS":"SSD","ZG":"SSF","S1":"SST","ST":"STP","SR":"SUR","SK":"SVK","SI":"SVN","SE":"SWE","SZ":"SWZ","SX":"SXM","A4":"SXZ","SC":"SYC","SY":"SYR","TC":"TCA","TD":"TCD","T4":"TEA","T7":"TEC","TG":"TGO","TH":"THA","TJ":"TJK","TM":"TKM","T2":"TLA","TL":"TLS","T3":"TMN","TO":"TON","T5":"TSA","T6":"TSS","TT":"TTO","TN":"TUN","TR":"TUR","TV":"TUV","TZ":"TZA","UG":"UGA","UA":"UKR","XT":"UMC","UY":"URY","US":"USA","UZ":"UZB","VC":"VCT","VE":"VEN","VG":"VGB","VI":"VIR","VN":"VNM","VU":"VUT","1W":"WLD","WS":"WSM","XK":"XKX","A5":"XZN","YE":"YEM","ZA":"ZAF","ZM":"ZMB","ZW":"ZWE"};
// Steve 09.12.: not Germany for everyone. The country of the browser's language setting (de-AT, en-GB …) if it is one of the 28, else today's largest economy.
function home(){for(const l of (navigator.languages||[navigator.language||''])){const r=(l.split('-')[1]||'').toUpperCase(),c=ISO2[r];if(c&&ECO.s[view][c])return c}
 const L=Object.keys(ECO.s[view]).map(c=>{const S=ECO.s[view][c];return [c,S[S.length-1][1]]});return L.reduce((a,b)=>b[1]>a[1]?b:a)[0]}
function plain(f){const a0=A;A=1;try{return f()}finally{A=a0}}
const shURL=to=>shareBase()+'#v='+view+(focus?'&c='+focus:'')+(to?'&to='+to:'');
SHP.r=()=>plain(()=>{const t=T[lang],L=all(),n=L.reduce((a,b)=>b.tv>a.tv?b:a),p=L.reduce((a,b)=>b.pv>a.pv?b:a);
 return {text:fill(t.shR,{v:t.shV[view],a:nm(n.c),x:num(n.tv),s:view==='ppp'?1990:1960,b:nm(p.c),y:num(p.pv),w:pkLab(p)}),url:shURL('')}});
SHP.c=()=>plain(()=>{const t=T[lang],s=stat((focus||home()));
 return {text:fill(t.shC,{n:nm(s.c),p:num(s.st,0),w:pkLab(s),v:t.shV[view],x:num(s.tv),y:num(s.pv)}),url:shURL('land')}});
SHP.n=()=>{const t=T[lang],L=ECO.l[view],o=[];for(let i=1;i<L.length;i++)if(L[i][1]!==L[i-1][1])o.push(fill(t.xOver,{a:nm(L[i][1]),b:nm(L[i-1][1])})+' '+L[i][0]);
 return {text:o.length?fill(t.shN,{v:t.shV[view],o:o.join(', ')}):fill(t.shN0,{v:t.shV[view],a:nm(L[0][1]),y:L[0][0]}),url:shURL('rennen')}};
let RZ=0,LW=innerWidth;addEventListener('resize',()=>{clearTimeout(RZ);RZ=setTimeout(()=>{if(Math.abs(innerWidth-LW)>40){LW=innerWidth;const y=scrollY;render();scrollTo(0,y)}},150)});
render();
if(H0.get('to')){const el=document.getElementById(H0.get('to'));if(el)el.scrollIntoView()}
"""


def main():
    D = data()
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    import build_site as bs
    os.makedirs("site/economy", exist_ok=True)
    dj = "const ECO=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("site/economy/eco-data.js", "w", encoding="utf-8").write(dj)
    from share_js import SHARE_JS, SHARE_CSS
    js = JS.replace("'use strict';", "'use strict';" + SHARE_JS, 1)
    js = "/* global ECO -- defined in eco-data.js, loaded first */\n" + js
    open("site/economy/eco.js", "w", encoding="utf-8").write(js)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js))).replace("</style>", SHARE_CSS + "</style>", 1)
    open("site/economy/index.html", "w", encoding="utf-8").write(page)
    print("economy page:", len(D["s"]["ppp"]), "countries ppp,", len(D["s"]["usd"]), "usd; data", len(dj) // 1024, "KB")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
