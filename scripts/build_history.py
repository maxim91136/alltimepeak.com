"""AllTimePeak.com /history/ (rules H1.0-H1.3, RULES.md section Historical figures): builds site/history/index.html,
hist-data.js and hist.js from results/hist_<field>_v1.csv and the populations in data/raw/hist/. No inline script (lab CSP).
Every number on the page comes from these files; nothing is estimated here.
Usage: python3 scripts/build_history.py (after hist_score.py and hist_breadth.py score)"""
import csv, hashlib, json, os, re, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hist_score import dates_ok

FIELDS = ["physics", "mathematics", "painting", "breadth"]
SHOW = 10   # rows shown per list before "show more" (Steve 12.12.: at least 10, then more, then all)
# continent of citizenship (P27 -> P30). One continent -> that one; several -> "several"; none -> "unknown".
CONT = {"Q46": "eu", "Q48": "as", "Q60140": "as", "Q15": "af", "Q49": "am", "Q18": "am", "Q27611": "am", "Q55643": "oc", "Q538": "oc"}


# H1.10 (Steve 2026-12-15, no shared places): equal rank → the person with more Wikipedia language editions first.
SL_FILE = os.path.join("data", "raw", "hist", "person_wikipedias_2026-12-15.json")
SL = json.load(open(SL_FILE, encoding="utf-8")) if os.path.exists(SL_FILE) else {}

def rd(name):
    return list(csv.DictReader(open(os.path.join("results", name + ".csv"), encoding="utf-8")))


def cont(codes):
    k = {CONT.get(c, "?") for c in codes if c}
    if "?" in k and len(k) > 1:
        k.discard("?")
    if not k:
        return "un"
    if len(k) > 1 or (codes and set(codes) == {"Q5401"}):   # Eurasia alone or several continents
        return "sv"
    k = k.pop()
    return "un" if k == "?" else k


def century(y):
    return (y // 100) * 100


def yr(r):
    """H1.9: year of the main work where Wikidata dates it, else 0 (the prime fallback is not shown as a work date)."""
    return int(r["year"]) if r.get("year_basis", "prime") != "prime" else 0


def field(f):
    raw = json.load(open(os.path.join("data", "raw", "hist", f + "_pop.json"), encoding="utf-8"))
    pop = [p for p in raw if dates_ok(p["by"], p["dy"])]
    rows = rd("hist_" + f + "_v1")
    cent = {r["id"]: int(r["century"]) for r in rows}   # H1.9: century of the main work (scripts/hist_year.py)
    stats = defaultdict(lambda: {"n": 0, "w": 0, "c": Counter()})
    for p in pop:
        s = stats[cent[p["id"]]]
        s["n"] += 1; s["w"] += p["sex"] == "Q6581072"; s["c"][cont(p["cont"])] += 1
    a, b = [k for k in rows[0] if k in ("concepts", "students", "paintings", "museums")]
    top, nr, early, none = defaultdict(list), Counter(), Counter(), Counter()
    for r in rows:
        c = int(r["century"])
        if r["rank_in_century"]:
            nr[c] += 1
            top[c].append([r["name"], r["name_de"], int(r["born"]), int(r["died"]), int(r[a]), int(r[b]),
                           float(r["score"]), int(r["rank_in_century"]), yr(r), r["id"]])
        elif r["note"] == "no counted trace":
            none[c] += 1
        elif int(r[a]) + int(r[b]) + int(r["idea"]) > 0:   # any trace, the peak included (H1.8)
            early[c] += 1
    for L in top.values():
        L.sort(key=lambda p: (p[7], -p[6], -SL.get(p[9], 0)))
        for i, p in enumerate(L):
            p[7] = i + 1   # H1.10: every place once; equal rank → more Wikipedia languages of the person first
    # H1.4: each pillar as its own list (display only, same shares as the field score, no new weight)
    pil = {}
    for k, col in enumerate((a, b)):
        byc = defaultdict(list)
        for r in rows:
            if r["rank_in_century"] and int(r[col]) > 0:
                byc[int(r["century"])].append(r)
        for c, L in byc.items():
            L.sort(key=lambda r: (-float(r["pct_" + col]), -SL.get(r["id"], 0)))
            out = []
            for i, r in enumerate(L):
                rk = i + 1   # H1.10
                out.append([r["name"], r["name_de"], int(r["born"]), int(r["died"]), int(r[a]), int(r[b]),
                            float(r["pct_" + col]), rk, yr(r), r["id"]])
            pil.setdefault(c, [[], []])[k] = out
    # H1.7: the biggest idea as its own list (display only, results/hist_<field>_idea_v1.csv from hist_idea.py)
    ip = os.path.join("results", "hist_" + f + "_idea_v1.csv")
    if os.path.exists(ip):
        byc = defaultdict(list)
        for r in rd("hist_" + f + "_idea_v1"):
            byc[int(r["century"])].append(r)
        for c, L in byc.items():
            out = [[r["name"], r["name_de"], int(r["born"]), int(r["died"]), int(r["sitelinks"]), r["idea_en"], r["idea_de"],
                    float(r["pct_idea"]), int(r["rank_in_century"]), yr(r), r["id"]] for r in L]
            out.sort(key=lambda p: (p[8], -p[7], -SL.get(p[10], 0)))
            for i, p in enumerate(out):
                p[8] = i + 1   # H1.10
            pil.setdefault(c, [[], []])
            pil[c].append(out)
    cs = sorted(stats)
    return {"pil": {str(c): v for c, v in pil.items()}, "left": len(raw) - len(pop), "n": len(pop), "ranked": sum(nr.values()),
            "c": [[c, stats[c]["n"], stats[c]["w"], dict(stats[c]["c"]), nr[c], early[c], top[c]] for c in cs]}


def breadth():
    persons = json.load(open(os.path.join("data", "raw", "hist", "breadth_persons.json"), encoding="utf-8"))
    rows = rd("hist_breadth_v1")
    by_c = defaultdict(list)
    for r in rows:
        by_c[int(r["century"])].append(r)
    out = []
    for c in sorted(by_c):
        L = by_c[c]
        st = Counter(cont(persons[r["id"]]["cont"]) for r in L)
        top = [[r["name"], r["name_de"], int(r["born"]), int(r["died"]), int(r["fields"]), int(r["pillars"]),
                float(r["share_behind"]), r["unranked"] == "yes",
                [[x.split(":")[0], int(x.split(":")[1])] for x in r["field_list"].split()], yr(r), r["id"]] for r in L]
        out.append([c, len(L), sum(r["sex"] == "f" for r in L), dict(st), top])
    return {"n": len(rows), "c": out}


# H1.5: notable works, display only (never read by hist_score.py or hist_breadth.py)
WORKS_MAX = 3
# Not works of the person: reference works about many people and "list of things named after" pages.
WORKS_EXCLUDE = {"Q656742", "Q6643302", "Q15634298"}


def shown_ids(D):
    """Everyone the page can show, on any list and after "show all" (D = full data from data())."""
    ids = set()
    for f in FIELDS[:3]:
        for c in D[f]["c"]:
            ids.update(p[-1] for p in c[6])
        for L in D[f]["pil"].values():
            for side in L:
                ids.update(p[-1] for p in side)
    for c in D["breadth"]["c"]:
        ids.update(p[-1] for p in c[4])
    return ids


def split(D):
    """First SHOW rows of every list go into hist-data.js; the full lists of a field into hist-all-<field>.js, loaded on
    "show more". Compact there: persons once per century, lists as [person index, value, rank]."""
    M, X = json.loads(json.dumps(D)), {}
    for f in FIELDS[:3]:
        M[f]["pn"] = {c: [len(x) for x in L] for c, L in D[f]["pil"].items()}
        X[f] = {}
        for i, row in enumerate(D[f]["c"]):
            c = row[0]
            M[f]["c"][i][6] = row[6][:SHOW]
            pil = D[f]["pil"].get(str(c), [[], []])
            P, ix = [], {}
            def at(p, ix=ix, P=P):
                if p[-1] not in ix:
                    ix[p[-1]] = len(P)
                    P.append([p[0], 0 if p[1] == p[0] else p[1], p[2], p[3], p[4], p[5], p[-2], p[-1]])
                return ix[p[-1]]
            X[f][c] = {"P": P, "L": [[at(p), p[6], p[7]] for p in row[6]],
                       "A": [[at(p), p[6], p[7]] for p in pil[0]], "B": [[at(p), p[6], p[7]] for p in pil[1]],
                       "I": pil[2] if len(pil) > 2 else []}
        for c, L in D[f]["pil"].items():
            M[f]["pil"][c] = [x[:SHOW] for x in L]
    return M, X


def works(ids):
    raw = json.load(open(os.path.join("data", "raw", "hist", "notable_works.json"), encoding="utf-8"))["works"]
    more = os.path.join("data", "raw", "hist", "notable_works_more.json")   # H1.9: persons shown since "show more"
    if os.path.exists(more):
        raw = {**json.load(open(more, encoding="utf-8"))["works"], **raw}
    out = {}
    for pid in sorted(ids):
        L = [w for w in raw.get(pid, []) if w[0] not in WORKS_EXCLUDE and (w[1] or w[2] or w[3])
             and not any(t.lower().startswith(("list of things named after", "liste von dingen")) for t in w[1:4] if t)]
        L.sort(key=lambda w: -w[4])          # most Wikipedia language versions first
        L = L[:WORKS_MAX]
        if L:
            out[pid] = [[w[1] or w[3] or w[2], w[2] or w[3] or w[1]] for w in L]
    return out


def data():
    D = {f: field(f) for f in FIELDS[:3]}
    D["breadth"] = breadth()
    return D


from build_economy import CSS as ECO_CSS   # one look for every area

# same top band as sport and economy (Steve 13.12.: all four areas alike); own picture, summit pinned at the same pixel
# (x 1565, row 442 of 2400 x 1260) as economy-2400.webp, so the economy rules apply unchanged
# taller text block than economy: the picture's top edge shows inside the band, so a fade layer (rows 0-200) hides it
FADE = "linear-gradient(180deg,#070b18,rgba(7,11,24,0)) left 0 bottom calc(590 * var(--iw) / 2400) / 100% calc(200 * var(--iw) / 2400) no-repeat,"
CSS = ECO_CSS.replace(",url(/img/economy-", "," + FADE + "url(/img/history-").replace(".hero .pic{margin-top:-54px}", ".hero .pic{margin-top:-56px}") + r"""
.hero{padding:56px 0 6px}.hero .sub{font-size:18px}.fem{max-width:680px;margin:16px auto 4px;padding:12px 16px;border:1px solid var(--line);border-left:4px solid var(--goldf);border-radius:12px;background:var(--surf);color:var(--ink);font-size:15px;line-height:1.55;text-align:left;text-wrap:pretty}.fem b{color:var(--gold)}
.views{flex-wrap:wrap;justify-content:center}/* own gold coins per field, drawn by scripts/history_coins.py */.views button img{width:26px;height:26px;vertical-align:middle;margin:-6px 7px -6px -6px}.fco{display:block;margin:0 auto 10px}
.fx{max-width:760px;margin:18px auto 0;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fx div{background:var(--surf);border:1px solid var(--line);border-radius:16px;padding:14px 16px;font-size:15px}
.fx h2{font:700 13px/1.2 var(--sans);letter-spacing:.08em;margin:0 0 6px;color:var(--gold)}.fx div+div h2{color:var(--mute)}
.fx p{margin:0}#who{padding-bottom:0}#how{padding-top:0}#who .fold,#how .fold{margin-top:14px}
.cent{max-width:900px;margin:0 auto;display:grid;gap:10px}
/* fold long lists (Steve 11.12.: less scrolling on the phone; 12.12.: every century folded at first, also the biggest idea): a folded century shows only its leader */details.cc>summary{list-style:none;cursor:pointer;position:relative;padding-right:30px}details>summary::-webkit-details-marker{display:none}details.cc>summary h3{margin-bottom:2px}details.cc .top{display:block;font:500 14px/1.35 var(--sans);color:var(--mute);margin:0 0 2px}details.cc .top b{color:var(--gold);font-weight:700}details.cc[open] .top{display:none}details.cc[open]>summary h3{margin-bottom:6px}details.cc>summary::after,details.fold>summary::after{content:'';position:absolute;right:4px;top:9px;width:9px;height:9px;border-right:2px solid var(--mute);border-bottom:2px solid var(--mute);transform:rotate(45deg);transition:transform .2s}details[open]>summary::after{transform:rotate(-135deg);top:13px}details.fold{max-width:900px;margin:0 auto 14px;border:1px solid var(--line);border-radius:18px;background:var(--surf);padding:6px 18px}details.fold>summary{list-style:none;cursor:pointer;position:relative;padding:8px 30px 8px 0;text-align:center}details.fold>summary h2{margin:0;font-size:clamp(22px,3vw,30px)}details.fold>summary::after{top:calc(50% - 8px)}details[open].fold>summary::after{top:calc(50% - 3px)}details.fold[open]{padding-bottom:16px}summary:focus-visible{outline:2px solid var(--gold);outline-offset:3px;border-radius:8px}.cc{background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:14px 18px}
.mr{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 2px;font:500 13px var(--sans);color:var(--mute)}.mr span{margin-right:auto}.mr button{font:600 13px var(--sans);padding:7px 12px;border-radius:99px;border:1px solid var(--line);background:var(--surf2);color:var(--ink);cursor:pointer}.mr button:hover{border-color:var(--gold)}.mr button:disabled{opacity:.5;cursor:wait}
.cc.thin{background:none;padding:8px 18px;color:var(--mute);font-size:14px}
.cc h3{white-space:nowrap;display:flex;justify-content:space-between;gap:10px;align-items:baseline;margin:0 0 6px;font:800 24px/1.1 var(--disp)}
.cc h3 small{font:600 12px var(--mono);color:var(--mute);text-align:right;white-space:normal}
.cc ol{list-style:none;margin:0;padding:0}
.cc li{display:grid;grid-template-columns:1.8em minmax(0,1fr) auto;gap:10px;align-items:baseline;padding:7px 0;border-top:1px solid var(--line)}
.cc li .n{font:700 14px var(--mono);color:var(--mute)}.cc li.f .n{color:var(--gold)}
.cc li .p{font-weight:600}.cc li .p a{text-decoration:none}.cc li .p a:hover{text-decoration:underline}
.cc li .p small{display:block;font:500 13px var(--sans);color:var(--mute)}
.cc li .p small.wk{font-weight:400;margin-top:2px}.cc li .p small.wk i{font-style:italic;color:var(--ink)}
.cc li .v{font:600 14px var(--mono);text-align:right;white-space:nowrap}.cc li.f .v{color:var(--gold)}
.chips{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px}.chips i{font:600 11px/1 var(--sans);font-style:normal;padding:4px 7px;border-radius:99px;background:var(--surf2);color:var(--mute)}
.who{max-width:900px;margin:0 auto;overflow-x:auto}
.who table{width:100%;border-collapse:collapse;font-size:14px}
.who th{font:600 12px var(--sans);color:var(--mute);text-align:left;padding:6px 8px;letter-spacing:.04em}
.who td{padding:6px 8px;border-top:1px solid var(--line);font-family:var(--mono)}.who td.b{width:42%}
.bar{display:flex;height:12px;border-radius:99px;overflow:hidden;background:var(--surf2)}
.bar i{display:block;height:100%}
.k-eu{background:#5b8def}.k-as{background:#e2a73b}.k-af{background:#3fb68b}.k-am{background:#d4608a}.k-oc{background:#9b7fe0}.k-sv{background:#8a96b0}.k-un{background:#4a5571}
.legend b.k-eu,.legend b.k-as,.legend b.k-af,.legend b.k-am,.legend b.k-oc,.legend b.k-sv,.legend b.k-un{border-radius:3px}
.lim{max-width:760px;margin:0 auto}.lim li{margin:0 0 10px}
@media (max-width:480px){header .wrap{gap:6px;padding:0 10px}nav.area{margin-left:2px;gap:0}nav.area a{padding:7px 6px;font-size:12.5px}.tb{padding:7px 8px;font-size:12px}.brand svg{width:26px}}
@media (max-width:640px){.fx{grid-template-columns:1fr}.cc{padding:12px 14px}.cc h3{font-size:21px}.who td.b{width:36%}.who .hm{display:none}}
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AllTimePeak.com – Wer war seinen Zeitgenossen voraus? Historische Figuren</title>
<meta name="description" content="Physik, Mathematik, Malerei vor 1800 und Universalgeister: wer seinen Zeitgenossen am weitesten voraus war, je Jahrhundert, gemessen an den Spuren in offenen Daten und nur gegen die eigenen Zeitgenossen.">
__ROBOTS__<meta property="og:title" content="AllTimePeak.com – Wer war seinen Zeitgenossen voraus?"><meta property="og:description" content="Wer seinen Zeitgenossen am weitesten voraus war: je Jahrhundert in Physik, Mathematik, Malerei vor 1800 und als Universalgeist. Aus offenen Daten (Wikidata, Museen, CC0)."><meta property="og:image" content="https://alltimepeak.com/og.png"><link rel="icon" href="/favicon.ico"><style>__FONTS____CSS__</style></head><body>
<header><div class="wrap"><a class="brand" href="/" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a>
<nav class="area" aria-label="Bereiche"><a href="/sport/" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a><a href="/history/" aria-current="page" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a><a href="/video-games/" id="aGm">Videospiele</a></nav>
<span class="sp"></span><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="tb" id="th" aria-label="Hell oder dunkel">☾</button></div></header>
<main id="m"></main>
<footer><a href="/impressum" id="fImp">Impressum</a><a href="/datenschutz" id="fDat">Datenschutz</a><p id="fSrc"></p><p class="dl"><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p></footer>
<script src="/history/hist-data.js?v=__VD__"></script><script src="/history/hist.js?v=__VJ__"></script></body></html>
"""

JS = r"""
'use strict';
const $=id=>document.getElementById(id),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let lang='de',theme='dark',f='physics',pv=0;
try{const q=new URLSearchParams(location.search).get('lang');if(q==='de'||q==='en')localStorage.setItem('atp-lang',q);lang=localStorage.getItem('atp-lang')||((navigator.language||'de').slice(0,2)==='de'?'de':'en');theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
if(lang!=='de'&&lang!=='en')lang='en';
function fromHash(){const q=new URLSearchParams(location.hash.slice(1)),h=q.get('f');if(h&&HIST[h])f=h;const v=+q.get('p');pv=v>=1&&v<=3&&f!=='breadth'?v:0}
fromHash();
const T={de:{
 ti:'AllTimePeak.com – Wer war seinen Zeitgenossen voraus? Historische Figuren',ds:'Physik, Mathematik, Malerei vor 1800 und Universalgeister: wer seinen Zeitgenossen am weitesten voraus war, je Jahrhundert, gemessen an den Spuren in offenen Daten und nur gegen die eigenen Zeitgenossen.',
 sport:'Sport',eco:'Wirtschaft',hist:'Geschichte',imp:'Impressum',dat:'Datenschutz',
 kick:'GESCHICHTE · VIER LISTEN',h1:'Wer war seinen Zeitgenossen voraus?',
 sub:'Physik, Mathematik, Malerei vor 1800 und Universalgeister. Gezählt werden Spuren, die offene Daten verzeichnen, und verglichen wird nur mit Menschen derselben Zeit: geboren bis 50 Jahre davor oder danach. Eine Liste aller Zeiten gibt es nicht.',
 fem:'<b>Frauen fehlen fast ganz.</b> Von allen erfassten Personen dieser Liste sind {p} % Frauen. Vielen Frauen waren Studium, Lehre, Akademien und Zünfte über Jahrhunderte verwehrt. Gemessen werden Spuren in den Daten, nicht Begabung.',
 fn:{physics:'Physik',mathematics:'Mathematik',painting:'Malerei vor 1800',breadth:'Universalgeister'},
 mH:'Was gezählt wird',nH:'Was nicht gemessen wird',
 m:{physics:'Begriffe der Physik, die nach der Person benannt sind (Gesetze, Konstanten, Effekte, Einheiten, Gleichungen), und Doktorandinnen und Doktoranden, die selbst Physik betrieben. Dazu die Spitze: die bekannteste eigene Idee. Gesamtwert = halb Breite (Begriffe und Doktoranden, ohne die Spitze), halb Spitze; nichts zählt doppelt (RULES H1.8).',
  mathematics:'Begriffe der Mathematik, die nach der Person benannt sind (Sätze, Vermutungen, Konstanten, Strukturen, Algorithmen), und Doktorandinnen und Doktoranden, die selbst Mathematik betrieben. Dazu die Spitze: die bekannteste eigene Idee. Gesamtwert = halb Breite (Begriffe und Doktoranden, ohne die Spitze), halb Spitze; nichts zählt doppelt (RULES H1.8).',
  painting:'Gemälde in fünf offenen Museumssammlungen (Metropolitan Museum, National Gallery of Art, Art Institute of Chicago, Cleveland Museum of Art, Rijksmuseum) und in wie vielen dieser Museen jemand hängt. Nur Gemälde, keine Drucke oder Zeichnungen; nur Werke, die das Museum der Person selbst zuschreibt. Dazu die Spitze: das bekannteste eigene Werk. Gesamtwert = halb Breite (Gemälde und Museen, ohne die Spitze), halb Spitze; nichts zählt doppelt (RULES H1.8).',
  breadth:'In wie vielen von 16 Feldern in vier Säulen (Wissenschaft, Technik und Bauen, Künste, Geist und Gesellschaft) jemand ein Werk, eine Entdeckung oder einen nach ihm benannten Begriff hinterlassen hat. Universalgeist ist, wer Spuren in mindestens 3 Feldern aus mindestens 2 Säulen hat.'},
 n:{physics:'Zitate, Lehrbücher, Bedeutung über die Bekanntheit hinaus. Doktoranden gibt es erst, seit es Promotionen gibt; sie begünstigen Professoren großer Universitäten. Wer nie studieren oder lehren durfte, hinterlässt hier kaum Spuren.',
  mathematics:'Zitate, Lehrbücher, Bedeutung über die Bekanntheit hinaus. Doktoranden gibt es erst, seit es Promotionen gibt; sie begünstigen Professoren großer Universitäten. Wer nie studieren oder lehren durfte, hinterlässt hier kaum Spuren.',
  painting:'Fresken und Werke am Ort (das Abendmahl, die Sixtinische Kapelle), Museen ohne offene Daten (Louvre, Uffizien, Prado), Bedeutung über die Bekanntheit hinaus. Die fünf Museen liegen in den USA und den Niederlanden; was sie sammelten, prägt das Bild. Nach 1800 reichen die offenen Daten nicht, darum endet die Liste mit dem Geburtsjahr 1799; wer dann um 1840 sein Hauptwerk schuf, steht im 19. Jahrhundert.',
  breadth:'Die Tiefe in einem Feld (fünf Felder mit je einer Spur zählen wie fünf Felder mit vielen), Ämter ohne verzeichnetes Werk, Hobbys ohne verzeichnetes Werk. Wikidata verzeichnet Gemälde und Romane dichter als Fachschriften; frühe und außereuropäische Gelehrte sind darum untererfasst. Vor 1800 waren die Felder weniger getrennt.'},
 cH:'Größter Vorsprung je Jahrhundert',
 cL:{physics:'Nach dem Jahrhundert des Hauptwerks (der größten Idee, sonst Geburt + 40). Der Wert sagt, wie viel Prozent der Zeitgenossen jemand hinter sich lässt. Jeder Platz wird nur einmal vergeben; bei Gleichstand steht vorn, wer in mehr Wikipedia-Sprachen einen Artikel hat.',mathematics:'Nach dem Jahrhundert des Hauptwerks (der größten Idee, sonst Geburt + 40). Der Wert sagt, wie viel Prozent der Zeitgenossen jemand hinter sich lässt. Jeder Platz wird nur einmal vergeben; bei Gleichstand steht vorn, wer in mehr Wikipedia-Sprachen einen Artikel hat.',painting:'Nach dem Jahrhundert des Hauptwerks (der größten Idee, sonst Geburt + 40). Der Wert sagt, wie viel Prozent der Zeitgenossen jemand hinter sich lässt. Jeder Platz wird nur einmal vergeben; bei Gleichstand steht vorn, wer in mehr Wikipedia-Sprachen einen Artikel hat.',breadth:'Nach dem Jahrhundert des Hauptwerks (sonst Geburt + 40), geordnet nach Zahl der Felder, dann der Säulen. Daneben: wie viel Prozent der Zeitgenossen mit mindestens einer Spur weniger Felder haben.'},
 a:{physics:[['Begriff','Begriffe'],['Doktorand','Doktoranden']],mathematics:[['Begriff','Begriffe'],['Doktorand','Doktoranden']],painting:[['Gemälde','Gemälde'],['Museum','Museen']]},
 persons:n=>n===1?'1 Person':`${n} Personen`,ranked:'{n} mit Spuren',minds:'{n} Universalgeister',
 big:{physics:'Größte Idee',mathematics:'Größte Idee',painting:'Größtes Werk'},sl:'auf {n} Wikimedia-Seiten',noT:'in Wikidata ohne deutschen oder englischen Titel',noN:'in Wikidata ohne deutschen oder englischen Namen',
 bL:'{w}: die Spitze, sie zählt zur Hälfte im Gesamtwert (RULES H1.8). Gezählt wird nur die bekannteste Idee einer Person, nicht die Menge: eine Entdeckung oder Erfindung, ein eigenes Werk oder ein nach ihr benannter Begriff des Fachs. Maß ist, auf wie vielen Seiten der Wikipedias und ihrer Schwesterprojekte diese Idee selbst steht (nicht die Person). Der Wert sagt, wie viel Prozent der Zeitgenossen eine weniger bekannte größte Idee haben (RULES H1.7).',
 none:'Niemand gewertet.',noneT:'Niemand mit gezählter Spur.',noneP:'Gewertet sind hier nur Personen ohne {p}.',noneI:{physics:'Unter den Gewerteten hat niemand eine gezählte Idee.',mathematics:'Unter den Gewerteten hat niemand eine gezählte Idee.',painting:'Unter den Gewerteten hat niemand ein gezähltes Werk.'},early:'{n} mit Spuren, aber jeweils unter 30 Vergleichspersonen (gleiches Fach, bis 50 Jahre älter oder jünger). So wenige verzeichnet Wikidata für diese Zeit.',emptyC:'Niemand in den Daten.',more:'Dazu {n} weitere Universalgeister dieses Jahrhunderts.',all:'Gesamt (Breite + Spitze)',only:'Nur',pL:'Nur eine Säule: wie viel Prozent der Zeitgenossen weniger {p} haben. Teil der Breite, ohne die Spitze; der Gesamtwert ist halb Breite, halb Spitze.',
 behind:'{v} %',fields:'{f} Felder · {p} Säulen',unr:'zu wenige Zeitgenossen',
 fName:{music:'Musik',theatre_film:'Theater und Film',visual_arts:'Bildende Kunst',literature:'Literatur',mathematics:'Mathematik',physics_astronomy:'Physik und Astronomie',chemistry:'Chemie',biology:'Biologie',medicine:'Medizin',architecture:'Architektur',earth_geography:'Erdkunde und Entdeckung',engineering:'Technik und Erfindung',statecraft_military:'Staat und Militär',history_languages:'Geschichte und Sprachen',law_economy_society:'Recht, Wirtschaft, Gesellschaft',philosophy_theology:'Philosophie und Theologie'},
 wH:'Wer in den Daten steht',wL:'Alle erfassten Personen des Feldes je Jahrhundert, mit Anteil der Frauen und Kontinent der Staatsangehörigkeit (heutige Zuordnung). Was fehlt, wird nicht geschätzt.',
 wC:['Jahrhundert','Personen','Frauen','Kontinente'],
 k:{eu:'Europa',as:'Asien',af:'Afrika',am:'Amerika',oc:'Ozeanien',sv:'mehrere',un:'unbekannt'},
 cen:c=>c<0?`${-c/100+0}. Jh. v. Chr.`.replace(/^(\d+)/,m=>String(+m)):`${c/100+1}. Jh.`,
 hH:'So wird gemessen',
 how:['<b>Gleichstand.</b> Jeder Platz wird einmal vergeben. Bei gleichem Wert steht vorn, wer heute in mehr Wikipedia-Sprachen einen Artikel hat (Stand 15.12.2026).','<b>Dreier-Peak-Index.</b> Das Verfahren dieser Seite ist der Dreier-Peak-Index für historische Figuren: ein offenes Modell von Steve Dreier (Dreier Labs), frei nutzbar unter CC BY 4.0 mit Namensnennung.','<b>Jahrhundert des Hauptwerks.</b> Jede Person steht in dem Jahrhundert, in dem ihr Hauptwerk entstand: ihre größte Idee oder ihr größtes Werk, mit dem frühesten Jahr, das Wikidata dafür verzeichnet (Entdeckung, Veröffentlichung, Entstehung). Wo kein Jahr verzeichnet ist, gilt Geburt + 40, höchstens das Todesjahr. Verglichen wird trotzdem mit den Zeitgenossen nach Geburt (RULES H1.9).','<b>Nur Zeitgenossen.</b> Jede Person wird nur mit Menschen desselben Feldes verglichen, die bis 50 Jahre vor oder nach ihr geboren sind. Unter 30 solchen Zeitgenossen gibt es keinen Vergleich.','<b>Anteil statt Rohzahl.</b> Gezählt wird, wie viel Prozent der Zeitgenossen weniger Spuren haben; gleich viele zählen halb. So wiegt eine Spur im 16. Jahrhundert, als wenig verzeichnet ist, so viel wie viele im 19.','<b>Keine Liste aller Zeiten.</b> Jedes Jahrhundert hat seinen eigenen Vorsprung. Wer im 15. Jahrhundert vorn liegt, ist nicht größer oder kleiner als wer im 19. vorn liegt.','<b>Wer keine Spur hat, wird nicht genannt.</b> Er zählt aber bei den anderen mit.','<b>Grobe Lebensdaten fliegen raus.</b> Wikidata speichert „14. Jahrhundert“ als volles Jahr (geboren 1301, gestorben 1400). Wer laut Daten kürzer als 15 oder länger als 110 Jahre lebte oder vor seiner Geburt starb, wird nicht verglichen ({x} Personen).','<b>Keine Gewichtung auf ein Ergebnis.</b> Die Regeln standen fest, bevor gezählt wurde (RULES H1.0 bis H1.10). Erwartungen wurden vorher notiert, zum Beispiel, dass Leonardo da Vinci unter den Universalgeistern vorn liegt. Ergebnis: Unter den Universalgeistern seines Jahrhunderts liegt er allein vorn, mit Spuren in 5 Feldern über 3 Säulen. Über Jahrhunderte hinweg wird auch hier nicht verglichen.','<b>„Bekannt für“ ist nur ein Hinweis.</b> Unter jedem Namen stehen bis zu drei Einträge, die Wikidata als „bedeutendes Werk“ (P800) führt, die mit den meisten Wikipedia-Sprachversionen zuerst. Nur Titel, keine Auszüge. Wo Wikidata nichts führt, bleibt die Stelle leer. Manchmal steht dort ein Begriff statt eines Werks, etwa die Quantenmechanik bei Einstein: So ist es in Wikidata verzeichnet. Die Werke fließen nicht in die Wertung ein (RULES H1.5).','<b>Wer zur Physik zählt.</b> Wikidata führt Isaac Newton nicht als Physiker, nur als Mathematiker und Philosoph. Darum zählt in der Physik auch, wer ohne diesen Beruf ein nach ihm benanntes physikalisches Gesetz oder eine Konstante hat: 25 Personen, darunter Newton, Landau und Hubble (RULES H1.6). Für Mathematik und Malerei ist diese Prüfung noch offen.','<b>Breite und Spitze.</b> Sie zählt eine Idee, nicht viele: die eigene Entdeckung, Erfindung, das eigene Werk oder einen nach der Person benannten Begriff, gemessen an den Seiten in Wikipedia und Schwesterprojekten über diese Idee. Nach jemandem benannte Einheiten (Tesla, Newton) und Elemente (Einsteinium) sind Ehrungen durch andere und zählen nicht; ein Eintrag nur als „bedeutendes Werk“ auch nicht. Die Spitze zählt halb, die Breite (alle übrigen Spuren, ohne die Spitze) halb; so zählt nichts doppelt. Jede Disziplin wird nur mit sich selbst verglichen, nie gegen eine andere. Wo Wikidata jemandem eine fremde Idee zuschreibt (Hooke mit Newtons Gravitationsgesetz), ist das korrigiert und mit Quelle offen gelistet (RULES H1.7, H1.8).','<b>Nur Verstorbene,</b> gestorben bis 2000. Personen der Sage oder Legende und Religionsstifter sind ausgenommen.'],
 lH:'Grenzen der Daten',
 lim:['Wikidata ist für Europa und Nordamerika und für die letzten zwei Jahrhunderte dichter. Das Bild ist schief; das wird benannt, nicht geschätzt.','Frauen sind vor 1800 in allen Feldern selten erfasst. Viele durften nicht studieren, lehren oder in Zünfte eintreten. Die Tabelle oben zeigt den Anteil je Jahrhundert.','Für Met und National Gallery of Art zählen deren eigene offene Daten. Art Institute of Chicago und Cleveland Museum of Art veröffentlichen ohne Verknüpfung der Künstler mit Wikidata, die offenen Daten des Rijksmuseums waren beim Abruf nicht erreichbar: Für diese drei gilt der Eintrag in Wikidata.','Komposition ist geplant, aber noch nicht gerechnet: Aufnahmen (MusicBrainz) und erhaltene Quellen (RISM) brauchen eine Abfrage je Person.','Größte Idee: Eine geteilte Entdeckung zählt für jede eingetragene Person voll. Ein breites Thema mit nur einem eingetragenen Entdecker (Gravitation bei Newton) misst die Reichweite des Themas, nicht den eigenen Anteil. Was Wikidata nicht verzeichnet, zählt nicht.','Ein Ergebnis ist ein Modell, kein Beweis.'],
 src:'Daten: Wikidata (CC0); Metropolitan Museum of Art und National Gallery of Art, Open Access (CC0); bekannte Werke: Wikidata P800 (CC0); Stand 10. bis 12. Dezember 2026. Ein Ergebnis ist ein Modell, kein Beweis.',
 wd:'Eintrag in Wikidata',wk:'Bekannt für',
 bY:'Hauptwerk {y}',wY:'Hauptwerk {y}',unc:'Ab Platz 11 ungeprüft: so berechnet, nicht von Hand auf Fehlzuordnungen geprüft. Wo „Bekannt für“ fehlt, verzeichnet Wikidata nichts.',mS:'Mehr zeigen (bis {n})',aS:'Alle {n} zeigen',lS:'Weniger zeigen',ofS:'{k} von {n}'},
en:{
 ti:'AllTimePeak.com – Who was ahead of their contemporaries? Historical figures',ds:'Physics, mathematics, painting before 1800 and universal minds: who was furthest ahead of their contemporaries, century by century, measured by the traces in open data and only against their own contemporaries.',
 sport:'Sport',eco:'Economy',hist:'History',imp:'Legal notice',dat:'Privacy',
 kick:'HISTORY · FOUR LISTS',h1:'Who was ahead of their contemporaries?',
 sub:'Physics, mathematics, painting before 1800 and universal minds. We count traces recorded in open data and compare only with people of the same time: born up to 50 years before or after. There is no all-time list.',
 fem:'<b>Women are almost absent.</b> Of all persons recorded for this list, {p}% are women. For centuries many women were barred from study, teaching, academies and guilds. What is measured is traces in the data, not talent.',
 fn:{physics:'Physics',mathematics:'Mathematics',painting:'Painting before 1800',breadth:'Universal minds'},
 mH:'What is counted',nH:'What is not measured',
 m:{physics:'Concepts of physics named after the person (laws, constants, effects, units, equations), and doctoral students who worked in physics themselves. Plus the peak: the best-known own idea. Combined value = half breadth (concepts and doctoral students, without the peak), half peak; nothing counts twice (RULES H1.8).',
  mathematics:'Concepts of mathematics named after the person (theorems, conjectures, constants, structures, algorithms), and doctoral students who worked in mathematics themselves. Plus the peak: the best-known own idea. Combined value = half breadth (concepts and doctoral students, without the peak), half peak; nothing counts twice (RULES H1.8).',
  painting:'Paintings in five open museum collections (Metropolitan Museum, National Gallery of Art, Art Institute of Chicago, Cleveland Museum of Art, Rijksmuseum), and in how many of these museums someone hangs. Paintings only, no prints or drawings; only works the museum gives to the person. Plus the peak: the best-known own work. Combined value = half breadth (paintings and museums, without the peak), half peak; nothing counts twice (RULES H1.8).',
  breadth:'In how many of 16 fields in four pillars (science, technology and building, arts, mind and society) someone left a work, a discovery or a concept named after them. A universal mind has traces in at least 3 fields from at least 2 pillars.'},
 n:{physics:'Citations, textbooks, importance beyond how widely known. Doctoral students exist only since there are doctorates; they favour professors at large universities. Whoever was never allowed to study or teach leaves few traces here.',
  mathematics:'Citations, textbooks, importance beyond how widely known. Doctoral students exist only since there are doctorates; they favour professors at large universities. Whoever was never allowed to study or teach leaves few traces here.',
  painting:'Frescoes and works in place (The Last Supper, the Sistine Chapel), museums without open data (Louvre, Uffizi, Prado), importance beyond how widely known. The five museums are in the US and the Netherlands; what they collected shapes the picture. After 1800 the open data do not reach far enough, so the list ends with those born by 1799; whoever made their main work around 1840 stands in the 19th century.',
  breadth:'Depth in a field (five fields with one trace each count like five fields with many), offices without a recorded work, hobbies without a recorded work. Wikidata records paintings and novels more densely than scholarly writing, so early and non-European scholars are undercounted. Before 1800 the fields were less separate.'},
 cH:'Biggest lead in each century',
 cL:{physics:'By the century of the main work (the biggest idea, else birth + 40). The value is the share of contemporaries someone leaves behind. Every place is given only once; on a tie, the person with articles in more Wikipedia languages comes first.',mathematics:'By the century of the main work (the biggest idea, else birth + 40). The value is the share of contemporaries someone leaves behind. Every place is given only once; on a tie, the person with articles in more Wikipedia languages comes first.',painting:'By the century of the main work (the biggest idea, else birth + 40). The value is the share of contemporaries someone leaves behind. Every place is given only once; on a tie, the person with articles in more Wikipedia languages comes first.',breadth:'By the century of the main work (else birth + 40), ordered by number of fields, then pillars. Beside it: the share of contemporaries with at least one trace who have fewer fields.'},
 a:{physics:[['concept','concepts'],['doctoral student','doctoral students']],mathematics:[['concept','concepts'],['doctoral student','doctoral students']],painting:[['painting','paintings'],['museum','museums']]},
 persons:n=>n===1?'1 person':`${n} persons`,ranked:'{n} with traces',minds:'{n} universal minds',
 big:{physics:'Biggest idea',mathematics:'Biggest idea',painting:'Biggest work'},sl:'on {n} Wikimedia sites',noT:'no English or German title in Wikidata',noN:'no English or German name in Wikidata',
 bL:'{w}: the peak, half of the combined value (RULES H1.8). Only a person’s best-known idea counts, not the amount: a discovery or invention, an own work, or a concept of the field named after them. The measure is on how many sites of the Wikipedias and their sister projects the idea itself has a page (not the person). The value is the share of contemporaries whose biggest idea is less known (RULES H1.7).',
 none:'Nobody ranked.',noneT:'Nobody with a counted trace.',noneP:'Those ranked here have no {p}.',noneI:{physics:'Nobody ranked here has a counted idea.',mathematics:'Nobody ranked here has a counted idea.',painting:'Nobody ranked here has a counted work.'},early:'{n} with traces, but each with fewer than 30 people to compare with (same field, born up to 50 years apart). Wikidata records that few for this time.',emptyC:'Nobody in the data.',more:'Plus {n} more universal minds of this century.',all:'Combined (breadth + peak)',only:'Only',pL:'One pillar only: the share of contemporaries with fewer {p}. Part of breadth, without the peak; the combined value is half breadth, half peak.',
 behind:'{v}%',fields:'{f} fields · {p} pillars',unr:'too few contemporaries',
 fName:{music:'Music',theatre_film:'Theatre and film',visual_arts:'Visual arts',literature:'Literature',mathematics:'Mathematics',physics_astronomy:'Physics and astronomy',chemistry:'Chemistry',biology:'Biology',medicine:'Medicine',architecture:'Architecture',earth_geography:'Earth sciences and exploration',engineering:'Engineering and invention',statecraft_military:'Statecraft and military',history_languages:'History and languages',law_economy_society:'Law, economy, society',philosophy_theology:'Philosophy and theology'},
 wH:'Who the data contain',wL:'Every recorded person of the field per century, with the share of women and the continent of citizenship (as assigned today). What is missing is not estimated.',
 wC:['Century','Persons','Women','Continents'],
 k:{eu:'Europe',as:'Asia',af:'Africa',am:'Americas',oc:'Oceania',sv:'several',un:'unknown'},
 cen:c=>{const n=c<0?-c/100:c/100+1,s=(n%100>10&&n%100<14)?'th':({1:'st',2:'nd',3:'rd'}[n%10]||'th');return c<0?`${n}${s} c. BC`:`${n}${s} century`},
 hH:'How it is measured',
 how:['<b>Ties.</b> Every place is given once. With equal values, the person with an article in more Wikipedia languages today comes first (as of 15 Dec 2026).','<b>Dreier Peak Index.</b> The method of this page is the Dreier Peak Index for historical figures: an open model by Steve Dreier (Dreier Labs), free to use under CC BY 4.0 with credit.','<b>Century of the main work.</b> Each person stands in the century of their main work: their biggest idea or work, with the earliest year Wikidata records for it (discovery, publication, inception). Where no year is recorded, birth + 40 counts, at most the year of death. The comparison is still with contemporaries by birth (RULES H1.9).','<b>Contemporaries only.</b> Each person is compared only with people of the same field born up to 50 years before or after them. With fewer than 30 such contemporaries there is no comparison.','<b>Shares, not raw counts.</b> What counts is the share of contemporaries with fewer traces; equal counts count half. So one trace in the 16th century, when little was recorded, weighs as much as many in the 19th.','<b>No all-time list.</b> Every century has its own lead. Whoever leads the 15th century is not greater or smaller than whoever leads the 19th.','<b>No trace, no mention.</b> People without a counted trace are not named, but they count in everyone else’s comparison.','<b>Coarse dates are left out.</b> Wikidata stores “14th century” as a full year (born 1301, died 1400). Anyone recorded as living under 15 or over 110 years, or dying before birth, is not compared ({x} persons).','<b>No weighting towards a result.</b> The rules were fixed before counting (RULES H1.0 to H1.10). Expectations were written down beforehand, for example that Leonardo da Vinci leads the universal minds. Result: among the universal minds of his century he leads alone, with traces in 5 fields over 3 pillars. Across centuries there is no comparison here either.','<b>“Known for” is a pointer only.</b> Under each name are up to three entries that Wikidata records as “notable work” (P800), those with the most Wikipedia language versions first. Titles only, no excerpts. Where Wikidata records nothing, the space stays empty. Sometimes a concept stands there instead of a work, for example quantum mechanics for Einstein: that is how Wikidata records it. The works do not enter the score (RULES H1.5).','<b>Who counts in physics.</b> Wikidata does not list Isaac Newton as a physicist, only as mathematician and philosopher. So physics also takes anyone without that occupation who has a physical law or constant named after them: 25 persons, among them Newton, Landau and Hubble (RULES H1.6). For mathematics and painting this check is still open.','<b>Breadth and peak.</b> It counts one idea, not many: the person’s own discovery, invention or work, or a concept named after them, measured by the pages in Wikipedia and its sister projects about that idea. Units (tesla, newton) and elements (einsteinium) named after someone are honours given by others and do not count; nor does an entry recorded only as “notable work”. The peak counts half, breadth (all other traces, without the peak) half, so nothing counts twice. Each field is compared only with itself, never with another. Where Wikidata credits someone with another person’s idea (Hooke with Newton’s law of gravitation), it is corrected and listed openly with a source (RULES H1.7, H1.8).','<b>Only the dead,</b> died by 2000. Persons of myth or legend and founders of religions are left out.'],
 lH:'Limits of the data',
 lim:['Wikidata is denser for Europe and North America and for the last two centuries. The picture is skewed; that is named, not estimated.','Women are rarely recorded before 1800 in every field. Many were not allowed to study, teach or join guilds. The table above shows the share per century.','For the Met and the National Gallery of Art their own open data count. The Art Institute of Chicago and the Cleveland Museum of Art publish without linking artists to Wikidata, and the Rijksmuseum’s open data could not be reached at retrieval: for these three, Wikidata’s record counts.','Composition is planned but not computed yet: recordings (MusicBrainz) and surviving sources (RISM) need one request per person.','Biggest idea: a shared discovery counts in full for each recorded person. A broad subject with one recorded discoverer (gravity: Newton) measures the subject’s reach, not the person’s share. What Wikidata does not record cannot count.','A result is a model, not a proof.'],
 src:'Data: Wikidata (CC0); Metropolitan Museum of Art and National Gallery of Art, Open Access (CC0); notable works: Wikidata P800 (CC0); as of 10 to 12 December 2026. A result is a model, not a proof.',
 wd:'Wikidata entry',wk:'Known for',
 bY:'main work {y}',wY:'main work {y}',unc:'From rank 11 unchecked: as computed, not checked by hand for wrong attributions. Where “Known for” is missing, Wikidata records nothing.',mS:'Show more (up to {n})',aS:'Show all {n}',lS:'Show fewer',ofS:'{k} of {n}'}};
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]),num=(x,d=1)=>{const s=(+x).toFixed(d);return lang==='de'?s.replace('.',','):s},
 int=x=>(+x).toLocaleString(lang==='de'?'de-DE':'en-GB'),yrs=(b,d)=>(b<0?(lang==='de'?`${-b} v. Chr.`:`${-b} BC`):b)+'–'+(d<0?(lang==='de'?`${-d} v. Chr.`:`${-d} BC`):d),
 nm=p=>lang==='de'?p[1]:p[0],KS=['eu','as','af','am','oc','sv','un'];
const icoH=(k,c,w)=>`<img${c?` class="${c}"`:''} src="/img/hist/${k}.webp" alt="" width="${w}" height="${w}">`;
function views(){const t=T[lang];return `<div class="views" role="group">${Object.keys(t.fn).map(k=>`<button data-f="${k}" aria-pressed="${k===f}">${icoH(k,'',26)}${t.fn[k]}</button>`).join('')}</div>`}
function bar(c,n){return `<div class="bar">${KS.filter(k=>c[k]).map(k=>`<i class="k-${k}" style="width:${(100*c[k]/n).toFixed(2)}%" title="${T[lang].k[k]} ${c[k]}"></i>`).join('')}</div>`}
function wk(p){const W=WORKS[p[p.length-1]];return W?`<small class="wk">${T[lang].wk}: ${W.map(w=>`<i>${esc(lang==='de'?w[1]:w[0])}</i>`).join(' · ')}</small>`:''}
function person(p){return `<a href="https://www.wikidata.org/wiki/${esc(p[p.length-1])}" rel="noopener" title="${T[lang].wd}">${/^Q\d+$/.test(nm(p))?`<i>${T[lang].noN}</i>`:esc(nm(p))}</a>`}
const SHOW=10,STEP=[10,25,50,100],SH={},HX=window.HX=window.HX||{},LOAD={};
const crow=c=>(f==='breadth'?HIST.breadth:HIST[f]).c.find(r=>r[0]===c);
// one list = the current view (combined, pillar 1, pillar 2, biggest idea) of one century; full lists come from hist-all-<field>.js on demand
function full(c){if(f==='breadth')return crow(c)[4];const X=HX[f]&&HX[f][c];if(X)return [X.L,X.A,X.B,X.I][pv]||[];
 return pv?(((HIST[f].pil[c]||[])[pv-1])||[]):crow(c)[6]}
function total(c){if(f==='breadth')return crow(c)[1];return pv?((HIST[f].pn[c]||[])[pv-1]||0):crow(c)[4]}
const key=c=>f+'|'+pv+'|'+c;
function rowsHTML(c,LL){const t=T[lang],A=t.a[f];
 if(f==='breadth'){const L0=LL[0];return LL.map((p,i)=>`<li${i===0||p[4]===L0[4]&&p[5]===L0[5]?' class="f"':''}><span class="n">${p[4]}</span><span class="p">${person(p)}<small>${yrs(p[2],p[3])}${wy(p)} · ${fill(t.fields,{f:p[4],p:p[5]})}${p[7]?' · '+t.unr:''}</small>${wk(p)}<span class="chips">${p[8].map(x=>`<i>${t.fName[x[0]]} ${x[1]}</i>`).join('')}</span></span><span class="v">${fill(t.behind,{v:num(p[6])})}</span></li>`)}
 const all=full(c);
 if(pv===3){const top=all[0][8],tie=k=>all.filter(x=>x[8]===k).length>1;
  return LL.map(p=>`<li${p[8]===top?' class="f"':''}><span class="n">${tie(p[8])?'='+p[8]:p[8]}</span><span class="p">${person(p)}<small>${yrs(p[2],p[3])}${wy(p)}</small><small class="wk"><i>${esc((lang==='de'?p[6]:p[5])||t.noT)}</i> · ${fill(t.sl,{n:int(p[4])})}</small></span><span class="v">${fill(t.behind,{v:num(p[7])})}</span></li>`)}
 const top=all[0][7],tie=k=>all.filter(x=>x[7]===k).length>1;
 return LL.map(p=>`<li${p[7]===top?' class="f"':''}><span class="n">${tie(p[7])?'='+p[7]:p[7]}</span><span class="p">${person(p)}<small>${yrs(p[2],p[3])}${wy(p)} · ${int(p[4])} ${A[0][+(p[4]!==1)]} · ${int(p[5])} ${A[1][+(p[5]!==1)]}</small>${wk(p)}</span><span class="v">${fill(t.behind,{v:num(p[6])})}</span></li>`)}
function listHTML(c){const t=T[lang],N=total(c),k=Math.min(SH[key(c)]||SHOW,N),LL=full(c).slice(0,k);
 let b='';if(N>SHOW){const nx=STEP.find(x=>x>k);
  if(k<N&&nx&&nx<N)b+=`<button data-m="${c}" data-k="${nx}">${fill(t.mS,{n:nx})}</button>`;
  if(k<N)b+=`<button data-m="${c}" data-k="${N}">${fill(t.aS,{n:int(N)})}</button>`;
  if(k>SHOW)b+=`<button data-m="${c}" data-k="${SHOW}">${t.lS}</button>`;
  b=`${k>SHOW?`<p class="note">${t.unc}</p>`:''}<p class="mr"><span>${fill(t.ofS,{k:int(k),n:int(N)})}</span>${b}</p>`}
 return `<ol>${rowsHTML(c,LL).join('')}</ol>${b}`}
function load(g){if(g==='breadth'||HX[g])return Promise.resolve();if(LOAD[g])return LOAD[g];
 return LOAD[g]=new Promise((ok,no)=>{const s=document.createElement('script');s.src=`/history/hist-all-${g}.js?v=${HIST.v[g]}`;
  s.onload=()=>{const R=HX[g],E={};for(const c in R){const X=R[c],P=X.P.map(p=>[p[0],p[1]||p[0],p[2],p[3],p[4],p[5],p[6],p[7]]),
   ex=L=>(L||[]).map(([i,v,r])=>{const p=P[i];return [p[0],p[1],p[2],p[3],p[4],p[5],v,r,p[6],p[7]]});
   E[c]={L:ex(X.L),A:ex(X.A),B:ex(X.B),I:X.I||[]}}HX[g]=E;ok()};
  s.onerror=()=>{LOAD[g]=null;no()};document.head.appendChild(s)})}
const wy=p=>{const y=p[p.length-2];return y?' · '+fill(T[lang].wY,{y:y<0?(lang==='de'?`${-y} v. Chr.`:`${-y} BC`):y}):''};
const born=c=>{const t=T[lang],a=c,b=c+99;return fill(t.bY,{y:b<0?(lang==='de'?`${-a}–${-b} v. Chr.`:`${-a}–${-b} BC`):`${a}–${b}`})};
function cents(){const t=T[lang],D=HIST[f];
 if(f==='breadth')return D.c.slice().reverse().map(([c,n,w,ct,L])=>`<details class="cc"><summary><h3>${t.cen(c)}<small>${born(c)} · ${fill(t.minds,{n:int(n)})}</small></h3>${L.length?`<span class="top"><b>${esc(nm(L[0]))}</b> · ${fill(t.fields,{f:L[0][4],p:L[0][5]})}</span>`:''}</summary><div class="lw" id="lw${c}">${listHTML(c)}</div></details>`).join('');
 const out=[];let run=[];const PL=HIST[f].pil;
 const flush=()=>{if(!run.length)return;const n=run.reduce((a,r)=>a+r[1],0),e=run.reduce((a,r)=>a+r[5],0),c0=run[0][0],c1=run[run.length-1][0];
  out.push(`<div class="cc thin"><b>${c0===c1?t.cen(c0):t.cen(c1)+' – '+t.cen(c0)}</b> · ${t.persons(int(n))} · ${run[0][4]?(pv===3?t.noneI[f]:fill(t.noneP,{p:t.a[f][pv-1][1]})):e?t.none+' '+fill(t.early,{n:int(e)}):t.noneT}</div>`);run=[]};
 for(const r of D.c.slice().reverse()){const [c,n,w,ct,nr,early,L]=r;
  const LL=pv?(((PL[c]||[])[pv-1])||[]):L;if(!LL.length){if(run.length&&!run[0][4]!==!nr)flush();run.push(r);continue}flush();
  if(pv===3){const lead=LL.filter(x=>x[8]===LL[0][8]);
   out.push(`<details class="cc"><summary><h3>${t.cen(c)}<small>${born(c)} · ${t.persons(int(n))}</small></h3><span class="top"><b>${lead.map(x=>esc(nm(x))).join(', ')}</b>${lead.length>1?'':' · '+esc((lang==='de'?lead[0][6]:lead[0][5])||t.noT)} · ${fill(t.behind,{v:num(lead[0][7])})}</span></summary><div class="lw" id="lw${c}">${listHTML(c)}</div></details>`);continue}
  const top=LL[0][7],lead=LL.filter(x=>x[7]===top);
  out.push(`<details class="cc"><summary><h3>${t.cen(c)}<small>${born(c)} · ${t.persons(int(n))} · ${fill(t.ranked,{n:int(nr)})}</small></h3><span class="top"><b>${lead.map(x=>esc(nm(x))).join(', ')}</b> · ${fill(t.behind,{v:num(lead[0][6])})}</span></summary><div class="lw" id="lw${c}">${listHTML(c)}</div>${early?`<p class="note">${fill(t.early,{n:int(early)})}</p>`:''}</details>`)}
 flush();return out.join('')}
function who(){const t=T[lang],D=HIST[f],rows=f==='breadth'?D.c.map(([c,n,w,ct])=>[c,n,w,ct]):D.c.map(([c,n,w,ct])=>[c,n,w,ct]);
 return `<div class="who"><table><thead><tr>${t.wC.map((h,i)=>`<th${i===2?' class="hm"':''}>${h}</th>`).join('')}</tr></thead><tbody>${rows.slice().reverse().map(([c,n,w,ct])=>`<tr><td>${t.cen(c)}</td><td>${int(n)}</td><td class="hm">${num(100*w/n,0)}${lang==='de'?' %':'%'}</td><td class="b">${bar(ct,n)}</td></tr>`).join('')}</tbody></table></div>
 <p class="legend">${KS.map(k=>`<span><b class="k-${k}"></b>${t.k[k]}</span>`).join('')}</p>`}
function render(){const t=T[lang];document.documentElement.lang=lang;document.title=t.ti;document.querySelector('meta[name=description]').content=t.ds;document.documentElement.dataset.theme=theme;
 $('th').textContent=theme==='dark'?'☀':'☾';document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));
 $('aSport').textContent=t.sport;$('aEco').textContent=t.eco;$('aHist').textContent=t.hist;$('aQ').textContent=lang==='de'?'Fragen':'Questions';$('aBk').textContent=lang==='de'?'Bücher':'Books';$('aGm').textContent=lang==='de'?'Videospiele':'Video games';$('fImp').textContent=t.imp;$('fImp').href=lang==='de'?'/impressum':'/en/legal';$('fDat').textContent=t.dat;$('fDat').href=lang==='de'?'/datenschutz':'/en/privacy';$('fSrc').textContent=t.src;
 const left=['physics','mathematics','painting'].reduce((a,k)=>a+HIST[k].left,0);
 $('m').innerHTML=`<section class="hero"><div class="wrap" style="text-align:center"><div class="pic"><p class="kick">${t.kick}</p><h1>${t.h1}</h1><p class="sub">${t.sub}</p><div class="scene"></div></div><p class="fem">${fill(t.fem,{p:num(100*HIST[f].c.reduce((a,r)=>a+r[2],0)/HIST[f].c.reduce((a,r)=>a+r[1],0))})}</p>${views()}
 <div class="fx"><div><h2>${t.mH}</h2><p>${t.m[f]}</p></div><div><h2>${t.nH}</h2><p>${t.n[f]}</p></div></div></div></section>
 <section id="cent"><div class="wrap">${icoH(f,'fco',72)}<h2>${t.cH}: ${t.fn[f]}</h2><p class="lead">${pv===3?fill(t.bL,{w:t.big[f]}):pv?fill(t.pL,{p:t.a[f][pv-1][1]}):t.cL[f]}</p>${f==='breadth'?'':`<div style="text-align:center"><div class="views" role="group">${[t.all,t.a[f][0][1],t.a[f][1][1],t.big[f]].map((x,i)=>`<button data-p="${i}" aria-pressed="${i===pv}">${i&&i<3?t.only+' '+x:x}</button>`).join('')}</div></div>`}<div class="cent">${cents()}</div></div></section>
 <section id="who"><div class="wrap"><details class="fold"><summary><h2>${t.wH}</h2></summary><p class="lead">${t.wL}</p>${who()}</details></div></section>
 <section id="how"><div class="wrap"><details class="fold"><summary><h2>${t.hH}</h2></summary><ul class="how">${t.how.map(x=>`<li>${fill(x,{x:int(left)})}</li>`).join('')}</ul></details><details class="fold"><summary><h2>${t.lH}</h2></summary><ul class="lim">${t.lim.map(x=>`<li>${x}</li>`).join('')}</ul></details></div></section>`}
document.addEventListener('click',e=>{const l=e.target.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();return}
 const b=e.target.closest('[data-f]');if(b){f=b.dataset.f;pv=0;history.replaceState(null,'','#f='+f);render();return}
 const q=e.target.closest('[data-p]');if(q){pv=+q.dataset.p;history.replaceState(null,'','#f='+f+(pv?'&p='+pv:''));render();document.getElementById('cent').scrollIntoView();return}
 const m=e.target.closest('[data-m]');if(m){const c=+m.dataset.m,k=+m.dataset.k,g=f,v=pv,box=$('lw'+c);m.disabled=true;
  load(f).then(()=>{if(g!==f||v!==pv)return;SH[key(c)]=k;box.innerHTML=listHTML(c);if(k===SHOW)box.closest('.cc').scrollIntoView({block:'nearest'})},()=>{m.disabled=false});return}
 if(e.target.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render()}});
// name search (search_index.py): #f=<field>&c=<century>&q=<Wikidata id> unfolds the century, shows enough rows and marks the person
function seek(){const q=new URLSearchParams(location.hash.slice(1)),id=q.get('q'),c=+q.get('c');if(!id||!q.has('c'))return;
 const box=$('lw'+c);if(!box)return;const d=box.closest('details');if(d)d.open=true;const g=f,v=pv;
 const go=()=>{if(g!==f||v!==pv)return;const i=full(c).findIndex(p=>p[p.length-1]===id);
  if((i<0||i>=SHOW)&&f!=='breadth'&&!HX[f])return load(f).then(go,()=>{});
  const k=SH[key(c)]||SHOW;if(i>=k){SH[key(c)]=STEP.find(x=>x>i)||total(c);box.innerHTML=listHTML(c)}
  const a=box.querySelector(`a[href$="/${id}"]`),li=a&&a.closest('li');if(li){li.classList.add('hit');requestAnimationFrame(()=>li.scrollIntoView({block:'center'}))}else (d||box).scrollIntoView()};
 go()}
addEventListener('hashchange',()=>{fromHash();render();seek()});
render();seek();
"""


def main():
    D = data()
    fonts = "".join(dict.fromkeys(re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site.py", encoding="utf-8").read())))
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    import build_site as bs
    os.makedirs("site/history", exist_ok=True)
    M, X = split(D)
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()[:10]
    xs = {f: "/* global WORKS */\n(window.HX=window.HX||{})." + f + "=" + json.dumps(X[f], ensure_ascii=False, separators=(",", ":")) + ";\n" for f in X}
    W = works(shown_ids(D))
    main_ids = shown_ids(M)
    for f in X:
        ids = {p[-1] for c in X[f].values() for p in c["P"]} | {p[-1] for c in X[f].values() for p in c["I"]}
        xs[f] += "Object.assign(WORKS," + json.dumps({k: W[k] for k in sorted(ids - main_ids) if k in W}, ensure_ascii=False, separators=(",", ":")) + ");\n"
    for f, x in xs.items():
        open(f"site/history/hist-all-{f}.js", "w", encoding="utf-8").write(x)
    M["v"] = {f: h(x) for f, x in xs.items()}
    dj = ("const HIST=" + json.dumps(M, ensure_ascii=False, separators=(",", ":")) + ";\n"
          + "const WORKS=" + json.dumps({k: W[k] for k in sorted(main_ids) if k in W}, ensure_ascii=False, separators=(",", ":")) + ";\n")
    open("site/history/hist-data.js", "w", encoding="utf-8").write(dj)
    js = "/* global HIST, WORKS -- defined in hist-data.js, loaded first */\n" + JS
    open("site/history/hist.js", "w", encoding="utf-8").write(js)
    robots = "" if getattr(bs, "LAUNCH", False) else '<meta name="robots" content="noindex, nofollow">\n'
    page = (HTML.replace("__FONTS__", fonts).replace("__CSS__", CSS).replace("__LOGO__", logo).replace("__ROBOTS__", robots)
            .replace("__VD__", h(dj)).replace("__VJ__", h(js)))
    open("site/history/index.html", "w", encoding="utf-8").write(page)
    print("history page:", {k: D[k].get("ranked", D[k]["n"]) for k in D}, "data", len(dj) // 1024, "KB")


if __name__ == "__main__":
    main()
