"""AllTimePeak.com, model 1.4 "kleiner und härter" (Steve, 2026-12-08/09): the GOAT of each sport, measured only against
the contemporaries in his own sport. No GOAT across sports, no individual/team GOAT, no size weight on the page.
One field = one sport, gender or role (a role is never sold as the GOAT of the whole sport). A field without a fair measure
stays an open gap with its reason. Lists, notes and column names come from scripts/build_site_v13.py (the 1.3 page).
Writes site/index.html (self-contained, noindex, no external requests). Usage: python3 scripts/build_site.py"""
import csv, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site_v13 as old
import cross_sport_run as cs
import roles

ROLE_FIRST = {"Ice hockey, forwards": 0, "Ice hockey, defencemen": 1, "Ice hockey, goalkeepers": 2,   # Steve 09.12.: the big names first
              "Baseball, batters": 0, "Baseball, pitchers": 1}
LAUNCH = True   # set True only on Steve's go for the public start: removes noindex and opens robots.txt
HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: geolocation=(), camera=(), microphone=()
  Strict-Transport-Security: max-age=31536000
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'; object-src 'none'

/.well-known/apple-app-site-association
  Content-Type: application/json
  Cache-Control: public, max-age=3600

/.well-known/security.txt
  Content-Type: text/plain; charset=utf-8

/llms.txt
  Content-Type: text/plain; charset=utf-8

/robots.txt
  Content-Type: text/plain; charset=utf-8

/feed.xml
  Content-Type: application/atom+xml; charset=utf-8

/sitemap.xml
  Content-Type: application/xml; charset=utf-8
"""
AASA = json.dumps({"applinks": {"details": [{"appIDs": ["7B2XW298Y6.com.dreierlabs.alltimepeak"], "components": [
    {"/": "/", "comment": "Home (older shared links: /?lang=..#r=..)"},
    {"/": "/sport/", "comment": "Shared ranking, sport, card: /sport/?lang=..#r=.., #s=.., #a=.."},
    {"/": "/economy/", "comment": "Shared economy view: /economy/?lang=..#v=.."}]}]}}, indent=2) + "\n"
MODEL = ("Model 1.6a, as of 11 Dec 2026.", "Modell 1.6a, Stand 11.12.2026.")
TIE = 0.10            # RULES v1.79: a lead under 0.10 is level, not an order
TOPN = 30             # names in each field ranking (10 shown, the rest for cards and duels)
SPORT_GROUP = {"Biathlon": "Nordic skiing", "Cross-country skiing": "Nordic skiing", "Road cycling": "Cycling", "Rugby union": "Rugby"}
NOT_SPORT = {"Dominance", "Archive: joint lists", "GOAT", "Legacy", "King of Kings"}
# open gaps decided by Steve (2026-12-08/09): admitted by K1-K7, but no measure fair across eras yet
GAPS = {"Boxing": ("No measure fair across eras yet. Three were tested: Elo among world champions stays flat in the early decades "
                   "(Sugar Ray Robinson 104th); title bouts per three years count how often, not how well (Mayweather 116th); "
                   "the title-bout record favours the four-belt era. And a lead over a weak era looks as big as one over a strong era. So no list here.",
                   "Noch kein Maß, das über die Epochen fair ist. Drei geprüft: Elo unter Weltmeistern bleibt in frühen Jahrzehnten "
                   "flach (Sugar Ray Robinson Platz 104); Titelkämpfe je drei Jahre zählen, wie oft, nicht wie gut (Mayweather Platz 116); "
                   "die Titelkampf-Bilanz bevorzugt die Vier-Verbände-Ära. Und ein Vorsprung in einer schwachen Ära sieht so groß aus wie in einer starken. Darum hier keine Liste.")}


# what open data do not reach, per sport (roles.REACH for team sports; individual sports named here, RULES v1.81)
LABEL = {"Chess": ("open", "Offene Klasse"), "Formula 1": ("drivers", "Fahrer"), "Sumo": ("men", "Männer"),
         "Boxing": ("men", "Männer"), "Handball": ("men", "Männer"), "Rugby union, men": ("Rugby union, men", "Rugby Union, Männer")}
TITLES_ONLY = [["Only titles: no match statistics", "Nur Titel: keine Spielstatistiken"]]
BOUTS_ONLY = [["Only titles: no bout statistics", "Nur Titel: keine Kampfstatistiken"]]
MISS_I = {"Darts": TITLES_ONLY + [["Men before 1978, women before 2001; players outside the world championships; nationality not recorded (breadth has gaps)", "Männer vor 1978, Frauen vor 2001; Spieler außerhalb der Weltmeisterschaften; Nationalität nicht erfasst (Breite hat Lücken)"]],
          "Squash": TITLES_ONLY + [["Before 1976", "Vor 1976"]],
          "Tennis": [["Before 1968 (before the open era)", "Vor 1968 (vor der offenen Ära)"], ["Doubles", "Doppel"]],
          "Table tennis": [["Only singles golds: no doubles, no team events, no match statistics", "Nur Einzel-Gold: kein Doppel, keine Mannschaft, keine Spielstatistiken"], ["Before 1957", "Vor 1957"]],
          "Golf": [["Only majors: no round statistics", "Nur Majors: keine Rundenstatistiken"], ["Men before 1934, women before 1950", "Männer vor 1934, Frauen vor 1950"]],
          "Judo": BOUTS_ONLY, "Karate": BOUTS_ONLY + [["Before 1980", "Vor 1980"]], "Wrestling": BOUTS_ONLY, "Sumo": BOUTS_ONLY + [["Before 1958; nationality not recorded (breadth is a gap)", "Vor 1958; Nationalität nicht erfasst (Breite ist eine Lücke)"]],
          "MMA": BOUTS_ONLY + [["Before 2001; no open ranking across all promotions", "Vor 2001; keine offene Rangliste über alle Veranstalter"]],
          "Alpine skiing": [["Before 1967 (before the World Cup)", "Vor 1967 (vor dem Weltcup)"]],
          "Weightlifting": [["Only titles: no lifts or totals", "Nur Titel: keine Versuche oder Zweikampfleistungen"]],
          "Cycling": [["Stage wins, one-week races", "Etappensiege, Rundfahrten unter drei Wochen"], ["Share of the team helpers", "Anteil der Helfer im Team"]],
          "Cricket": [["Bowlers, short formats", "Bowler, Kurzformate"]], "Baseball": [["Negro Leagues", "Negro Leagues"], ["From 2022", "Ab 2022"]],
          "Chess": [["Before 2001: no openly available source with a clear licence", "Vor 2001: keine frei zugängliche Quelle mit klarer Lizenz"]],
          "Swimming": [["World titles before 1973", "WM-Titel vor 1973"]], "Athletics": [["World titles before 1983", "WM-Titel vor 1983"]]}


def esc(s):
    return html.escape(str(s), quote=True)


def blocks_of(fn, col, flt):
    """Model 1.6: the four blocks of every athlete of a list built from them, and a_k = w_k / SD_k recovered from the published
    score by least squares (score = sum a_k * block_k + const). The fit must reproduce every score to 0.01, else no sliders."""
    import numpy as np
    rows = [r for r in csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")) if not flt or r.get("gender") == flt]
    if col != "score" or not rows or not all(k in rows[0] for k in "DPLT") or "E" in rows[0]:
        return None
    if fn == "football_full_v1":   # the competition block S (within-era Elo of the rivals, model 1.3a) sits in run 6; it keeps its weight
        sv = {r["player"]: r["S"] for r in csv.DictReader(open("results/football_v6.csv", encoding="utf-8"))}
        for r in rows:
            r["S"] = sv.get(r["player"], "")
    ex = ["S"] if "S" in rows[0] else []
    rows = [r for r in rows if all(r[k] not in ("", None) for k in list("DPLT") + ex) and r["score"] not in ("", None)]
    nc = next(c for c in cs.NAME_COLS if c in rows[0])
    X = np.array([[float(r[k]) for k in list("DPLT") + ex] + [1.0] for r in rows]); y = np.array([float(r["score"]) for r in rows])
    a, *_ = np.linalg.lstsq(X, y, rcond=None)
    if np.max(np.abs(X @ a - y)) > 0.01 or min(a[:4]) <= 0:
        return None
    out = {"a": [round(float(v), 8) for v in a[:4]], "b": [[r[nc]] + [float(r[k]) for k in "DPLT"] + ([round(float(a[4]) * float(r["S"]), 6)] if ex else []) for r in rows]}
    return out


def field_rows():
    """Model 1.4b: the field ranking from scripts/field_ranking.py – the plain mean over every list x top 10/20 x centre
    from place 2/3/4, each list counting the same; the console in app.js runs the same rule."""
    adm = {r["field"]: r for r in csv.DictReader(open("results/index_admission_v1.csv", encoding="utf-8"))}
    by = {}
    for r in csv.DictReader(open("results/field_ranking_v1.csv", encoding="utf-8")):
        by.setdefault(r["field"], []).append((r["player"], float(r["X_mean"])))
    return adm, {f: sorted(v, key=lambda t: -t[1]) for f, v in by.items()}


def build():
    adm, rank = field_rows()
    de_of = {f: d for f, d, _ in cs.FIELDS}
    sports = {}
    for f, a in adm.items():
        sp = f.split(",")[0]; grp = SPORT_GROUP.get(sp, sp)
        part = f.split(", ", 1)[1] if ", " in f else ""
        dd = de_of.get(f, f); part_de = dd.split(", ", 1)[1] if ", " in dd else ""
        if grp != sp:   # a group of several sports (Nordic skiing, cycling): the sport stays in the label
            part, part_de = f, dd
        rl = roles.role(f) if f in roles.ROLES else None
        if rl and f in ("Football", "Basketball"):   # the role of a one-field team sport shows in the label
            part, part_de = roles.role(f).split(" (")[0], roles.role(f, True).split(" (")[0]
        if f in LABEL:   # Copy edit 09.12.: the label names only what the sport does not already say
            part, part_de = LABEL[f]
        e = {"f": f, "p": part, "pd": part_de, "rl": [roles.role(f), roles.role(f, True)] if rl else None,
             "gp": [roles.gaps(f), roles.gaps(f, True)] if rl else None}
        if a["admitted"] != "yes":
            k = "K1m" if f in __import__("index_admission").MARKED else ("K1" if a["K1_results_not_votes"] == "no" else a["fails"].split(";")[0][:2])
            e["st"] = "out"; e["why"] = {"K1m": ["Marked, not measured: the result is a jury mark.", "Benotet, nicht gemessen: Das Ergebnis ist eine Jury-Note."],
                                        "K1": ["Only jury awards, no open result data.", "Nur Jury-Preise, keine frei zugänglichen Ergebnisdaten."],
                                        "K2": ["Too few athletes with data.", "Zu wenige Athleten mit Daten."],
                                        "K3": ["Country of the best not known.", "Land der Besten nicht bekannt."],
                                        "K5": ["No free licence.", "Keine freie Lizenz."]}.get(k, ["Not admitted.", "Nicht aufgenommen."])
        elif sp in GAPS:
            e["st"] = "gap"; e["why"] = list(GAPS[sp])
        else:
            top = rank.get(f, [])[:TOPN]
            e["st"] = "ok"; e["top"] = [[p, round(x, 2)] for p, x in top]
            e["tie"] = len(top) > 1 and top[0][1] - top[1][1] < TIE
            e["tn"] = sum(1 for _, x in top[1:] if top[0][1] - x < TIE)   # internal review: a tie can hold three
        sports.setdefault(grp, {"g": grp, "gd": old.GROUP_DE.get(grp, grp), "fields": [], "lists": []})["fields"].append(e)
    for group, title, fn, note in old.LISTS:
        if group in NOT_SPORT or group not in sports or not os.path.exists(f"results/{fn}"):
            continue
        rows = list(csv.reader(open(f"results/{fn}", encoding="utf-8")))
        tde, nde = old.LIST_DE.get(fn, (title, note))
        sports[group]["lists"].append({"t": [title, tde], "n": [note, nde], "c": rows[0], "r": rows[1:old.TOP + 1], "k": len(rows) - 1})
    # builder (model 1.4, Steve 2026-12-09: "Der Baukasten muss für jede Sportart da sein"): the values of every list of a
    # field, so that the page can recompute X for the chosen lists, rivals and centre – the same formula as cross_sport_run.field_x
    title_of = {fn: (t, old.LIST_DE.get(fn, (t, ""))[0]) for _, t, fn, _ in old.LISTS}
    for s_ in sports.values():
        for e in s_["fields"]:
            if e["st"] != "ok":
                continue
            vs = next(v for f, _, v in cs.FIELDS if f == e["f"])
            e["v"] = []
            for fn, col, flt in vs:
                vals = sorted(cs.read(fn, col, flt), key=lambda t: -t[1])[:80]
                t = title_of.get(fn + ".csv", (fn, fn))
                e["v"].append({"t": [t[0], t[1]], "d": [[p, x] for p, x in vals]})
                bl = blocks_of(fn, col, flt)
                if bl:
                    e["v"][-1].update(bl)
            e["w"] = all("b" in V for V in e["v"])
    reach = {r[0]: (r[2], r[3]) for r in roles.REACH}
    for g_, s_ in sports.items():
        s_["has"] = reach.get(g_, ([], []))[0]
        s_["miss"] = reach.get(g_, ([], []))[1] + MISS_I.get(g_, [])
    for s_ in sports.values():
        s_["fields"].sort(key=lambda e: ({"ok": 0, "gap": 1, "out": 2}[e["st"]], "women" in e["f"], ROLE_FIRST.get(e["f"], 5), e["f"]))
    return sorted(sports.values(), key=lambda s: (all(x["st"] != "ok" for x in s["fields"]), s["g"]))


def cards(data):
    """Athlete cards: numbers already published – field rank and lead, years and facts from the main list, the places in
    every list of his sport, the record and what is not measured (dominance cards). Nothing across sports."""
    A13 = old.athletes()
    C = {}
    for s_ in data:
        for e in s_["fields"]:
            if e["st"] != "ok":
                continue
            for i, (p, x) in enumerate(e["top"], 1):
                a = A13.get(p, {})
                c = C.setdefault(p, {"s": s_["g"], "f": e["f"], "fl": [e["p"], e["pd"]], "rk": i, "x": x,
                                     "yr": a.get("yr", ""), "fa": a.get("fa", []), "r": [a.get("r", ""), a.get("rd", "")],
                                     "m": [a.get("m", ""), a.get("md", "")], "wa": a.get("wa", ""), "ls": []})
            names = {p for p, _ in e["top"]}
            for li in s_["lists"]:
                ci = next((i for i, c in enumerate(li["c"]) if c in cs.NAME_COLS), None)
                if ci is None:
                    continue
                ri = li["c"].index("rank") if "rank" in li["c"] else None
                for k, row in enumerate(li["r"]):
                    if row[ci] in names and row[ci] in C and C[row[ci]]["s"] == s_["g"] and not any(x[0] == li["t"] for x in C[row[ci]]["ls"]):
                        C[row[ci]]["ls"].append([li["t"], row[ri] if ri is not None else str(k + 1)])
    for c in C.values():   # Copy edit 09.12.: rule versions out of the sentence, as a small source line on the card
        rv = set()
        for k in ("r", "m"):
            c[k] = [rules_out(t, rv) for t in c[k]]
        c["rv"] = sorted(rv, key=lambda v: [int(x) if x.isdigit() else x for x in re.findall(r"\d+|[a-z]", v)])
    return C


def rules_out(t, rv):
    for m in re.finditer(r"(?:RULES|METRICS) (v\d+\.\d+[a-z]?)", t or ""):
        rv.add(m.group(1))
    t = re.sub(r"\((?:RULES|METRICS) v[\d.]+[a-z]?: ", "(", t or "")
    t = re.sub(r"\s*\((?:RULES|METRICS) v[\d.]+[a-z]?\)", "", t)
    t = re.sub(r",? (?:RULES|METRICS) v[\d.]+[a-z]?(?=[);])", "", t)
    return t


def display_names():
    """Copy edit 09.12.: names shown as in the English Wikipedia title (accents, Jr.); the data keep their spelling."""
    out = {}
    for l in open("data/checks/display_names.tsv", encoding="utf-8"):
        if l.startswith("#") or l.startswith("source\t") or not l.strip():
            continue
        k, v = l.rstrip("\n").split("\t")
        out[k] = v
    return out


def show_names(js):
    for k, v in display_names().items():
        js = re.sub(r"(?<![\w.])" + re.escape(k) + (r"(?![\w.])" if k.endswith("Jr") else r"(?!\w)"), v.replace("\\", r"\\"), js)
    return js


SPORT_SHARE = r"""
// providers of the share bar: the field as the reader sees it (main ranking or own rules), and the page
SHP.f=f=>{const t=T[lang],e=fieldOf(f),x=sportOf(e),S=bst(e),own=!isDef(e),r=own?calc(e,S):e.top,a=r[0],b=r[1];
 const url=shareBase()+'#r='+encodeURIComponent(f)+'~'+S.v.map(v=>+v).join('')+'~'+(S.w||[]).join('.');
 const text=own?fill(t.shareT,{f:flab(x,e),a:a[0],d:num((a[1]-(b?b[1]:0)).toFixed(2)),b:b?b[0]:''})
  :e.tie?fill(t.shMT,{f:flab(x,e),a:e.top.slice(0,1+(e.tn||1)).map(q=>q[0]).join(lang==='de'?' und ':' and ')})
  :fill(t.shM,{f:flab(x,e),a:a[0],d:num((a[1]-b[1]).toFixed(2)),b:b[0]});return {text,url}};
SHP.p=()=>({text:T[lang].shP,url:shareBase()});
"""


def main():
    data = build()
    logo = open("assets/badges/logo.svg", encoding="utf-8").read().strip()
    fonts = re.findall(r"@font-face\{[^}]*\}", open("scripts/build_site_v13.py", encoding="utf-8").read())
    n_ok = sum(1 for s in data for e in s["fields"] if e["st"] == "ok")
    n_sp = sum(1 for s in data if any(e["st"] == "ok" for e in s["fields"]))
    C = cards(data)
    page = (TEMPLATE.replace("__FONTS__", "".join(fonts)).replace("__CARDS__", show_names(json.dumps(C, ensure_ascii=False)).replace("</", "<\\/")).replace("__LOGO__", logo)
            .replace("__DATA__", show_names(json.dumps(data, ensure_ascii=False)).replace("</", "<\\/"))
            .replace("__COLS_DE__", json.dumps(old.COLS_DE, ensure_ascii=False))
            .replace("__MODEL__", json.dumps(MODEL, ensure_ascii=False)).replace("__NOK__", str(n_ok)).replace("__NSP__", str(n_sp)))
    os.makedirs("site", exist_ok=True)
    # CSP script-src 'self' (lab rule): no inline script; data and code as own files, versioned by content
    import hashlib
    head, rest = page.split("<script>\n", 1)
    code = rest.rsplit("</script>", 1)[0]
    from share_js import SHARE_JS, SHARE_CSS
    code = code.replace("'use strict';", "'use strict';" + SHARE_JS, 1) if "'use strict';" in code else SHARE_JS + code
    code += SPORT_SHARE
    head = head.replace("</style>", SHARE_CSS + "</style>", 1)
    data_js = (f"const CARDS={show_names(json.dumps(C, ensure_ascii=False))},DATA={show_names(json.dumps(data, ensure_ascii=False))},"
               f"COLS_DE={json.dumps(old.COLS_DE, ensure_ascii=False)},MODEL={json.dumps(MODEL, ensure_ascii=False)},NOK={n_ok},NSP={n_sp};\n")
    open("site/data.js", "w", encoding="utf-8").write(data_js)
    code = "/* global CARDS, DATA, COLS_DE, MODEL -- defined in data.js, loaded first */\n" + code
    open("site/app.js", "w", encoding="utf-8").write(code)
    v = lambda t: hashlib.sha256(t.encode()).hexdigest()[:10]
    page = head.replace("__SCRIPTS__", f'<script src="/data.js?v={v(data_js)}"></script><script src="/app.js?v={v(code)}"></script>') + "</body></html>\n"
    if LAUNCH:
        page = page.replace('<meta name="robots" content="noindex, nofollow">', "")
    os.makedirs("site/sport", exist_ok=True)
    open("site/sport/index.html", "w", encoding="utf-8").write(page)   # the hub at / is built by build_hub.py
    old_robots = open("site/robots.txt", encoding="utf-8").read() if os.path.exists("site/robots.txt") else ""
    robots = old_robots if LAUNCH and "GPTBot" in old_robots else "User-agent: *\n" + ("Allow: /\n\nSitemap: https://alltimepeak.com/sitemap.xml\n" if LAUNCH else "Disallow: /\n")  # keep the hand-kept AI crawler block once launched
    open("site/robots.txt", "w", encoding="utf-8").write(robots)
    os.makedirs("site/.well-known", exist_ok=True)
    open("site/.well-known/security.txt", "w", encoding="utf-8").write(
        "Contact: mailto:kontakt@dreierlabs.com\nContact: https://dreierlabs.com/impressum.html\nExpires: 2027-12-01T00:00:00.000Z\n"
        "Preferred-Languages: de, en\nCanonical: https://alltimepeak.com/.well-known/security.txt\n")
    # Universal Links: shared links (/sport/?lang=..#r=.., /economy/..) open the iOS/Mac app when installed. Only these paths, not the whole site.
    open("site/.well-known/apple-app-site-association", "w", encoding="utf-8").write(AASA)
    open("site/_headers", "w", encoding="utf-8").write(HEADERS)
    print("sports", len(data), "fields with a GOAT", n_ok, "bytes", len(page.encode()))


TEMPLATE = r"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>AllTimePeak.com</title>
<meta name="description" content="Who pulled furthest away from the competition of their time? Measured within each sport, from open data.">
<meta property="og:title" content="AllTimePeak.com – who pulled furthest away from the competition?"><meta property="og:description" content="Who pulled furthest away from the competition? Measured within each sport, as far as open data go."><meta property="og:image" content="https://alltimepeak.com/og.png">
<style>
@font-face{font-family:"Barlow Condensed";src:url(/fonts/barlow-condensed-latin-700-normal.woff2) format("woff2");font-weight:700;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Barlow Condensed";src:url(/fonts/barlow-condensed-latin-ext-700-normal.woff2) format("woff2");font-weight:700;font-display:swap;unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Barlow Condensed";src:url(/fonts/barlow-condensed-latin-800-normal.woff2) format("woff2");font-weight:800;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Barlow Condensed";src:url(/fonts/barlow-condensed-latin-ext-800-normal.woff2) format("woff2");font-weight:800;font-display:swap;unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"IBM Plex Mono";src:url(/fonts/ibm-plex-mono-latin-400-normal.woff2) format("woff2");font-weight:400;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"IBM Plex Mono";src:url(/fonts/ibm-plex-mono-latin-ext-400-normal.woff2) format("woff2");font-weight:400;font-display:swap;unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"IBM Plex Mono";src:url(/fonts/ibm-plex-mono-latin-600-normal.woff2) format("woff2");font-weight:600;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"IBM Plex Mono";src:url(/fonts/ibm-plex-mono-latin-ext-600-normal.woff2) format("woff2");font-weight:600;font-display:swap;unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"IBM Plex Sans";src:url(/fonts/ibm-plex-sans-latin-400-normal.woff2) format("woff2");font-weight:400;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"IBM Plex Sans";src:url(/fonts/ibm-plex-sans-latin-ext-400-normal.woff2) format("woff2");font-weight:400;font-display:swap;unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"IBM Plex Sans";src:url(/fonts/ibm-plex-sans-latin-600-normal.woff2) format("woff2");font-weight:600;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"IBM Plex Sans";src:url(/fonts/ibm-plex-sans-latin-ext-600-normal.woff2) format("woff2");font-weight:600;font-display:swap;unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
:root{--bg:#141c33;--bg2:#1a2440;--surf:#1f2a48;--surf2:#28365c;--line:#36466f;--ink:#f3f5fa;--mute:#bcc6da;--gold:#f2c46d;--goldf:#f2c46d;--you:#8cc8ff;--youf:#8cc8ff;--on:#141c33;
 --hdr:rgba(20,28,51,.9);--fade:#141c33;--shadow:0 18px 50px rgba(4,8,20,.45);
 --disp:"Barlow Condensed","Arial Narrow",sans-serif;--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace;color-scheme:dark}
:root[data-theme=light]{--bg:#eef2f8;--bg2:#e4eaf4;--surf:#ffffff;--surf2:#eef2f8;--line:#cdd6e6;--ink:#141c33;--mute:#4a5571;--gold:#8a5a00;--goldf:#e2a73b;--you:#1d5bc2;--youf:#2f6fd8;--on:#ffffff;
 --hdr:rgba(238,242,248,.92);--fade:#eef2f8;--shadow:0 14px 40px rgba(20,28,51,.12);color-scheme:light}
*,*:before,*:after{box-sizing:border-box}[hidden]{display:none!important}
h1,h2,h3,.pl,.dare,.verdict p,.sec-h p,.kick{text-wrap:balance}p,li,dd,.role{text-wrap:pretty}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:linear-gradient(180deg,var(--bg) 0,var(--bg2) 100%) fixed;color:var(--ink);font:16px/1.6 var(--sans)}
a{color:inherit}button,select,input{font:inherit;color:inherit}button{cursor:pointer}
:focus-visible{outline:3px solid var(--you);outline-offset:2px;border-radius:6px}
.wrap{max-width:1100px;margin:0 auto;padding:0 18px}
/* header */
header{position:fixed;top:0;left:0;right:0;z-index:20;background:linear-gradient(rgba(10,15,30,.75),rgba(10,15,30,0));transition:background .2s}
header.solid{background:var(--hdr);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header .wrap{display:flex;align-items:center;gap:8px;height:56px}
.brand{display:flex;align-items:center;gap:8px;text-decoration:none;font:800 21px/1 var(--disp);white-space:nowrap;color:#fff}
nav.area{display:flex;gap:4px;margin-left:12px;margin-right:auto}nav.area a{text-decoration:none;font:600 14px/1 var(--sans);padding:8px 12px;border-radius:999px;color:rgba(255,255,255,.8)}nav.area a[aria-current]{background:rgba(255,255,255,.16);color:#fff}header.solid nav.area a{color:var(--mute)}header.solid nav.area a[aria-current]{background:var(--surf2);color:var(--ink)}
@media (max-width:600px){nav.area{margin-left:6px}nav.area a{padding:7px 8px;font-size:12px}.brand span{display:none}}
@media (max-width:480px){header .wrap{gap:6px;padding-left:10px;padding-right:10px}nav.area{margin-left:2px!important;gap:0}nav.area a{padding:7px 6px!important;font-size:12.5px!important}.tb{padding:7px 8px!important;font-size:12px!important}.brand svg{width:26px}.allf{display:none!important}}
header.solid .brand{color:var(--ink)}.brand svg{width:30px;height:auto}.brand i{font-style:normal;opacity:.7;font-weight:700}
.tools{margin-left:auto;display:flex;gap:6px;align-items:center}
.tb,.allf,.thm{white-space:nowrap;font:600 13px/1 var(--sans);border:1px solid rgba(255,255,255,.35);background:rgba(10,15,30,.35);color:#fff;padding:8px 11px;border-radius:999px}
header.solid .tb,header.solid .allf,header.solid .thm{border-color:var(--line);background:var(--surf);color:var(--ink)}
.tb[aria-pressed=true]{background:#fff;color:#141c33;border-color:#fff}header.solid .tb[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.thm{padding:7px 10px;font-size:15px}
/* intro (no photo: the ibex lives on the start page) */
.intro{text-align:center;display:flex;flex-direction:column;align-items:center}/* one top band for every area (Steve 09.12.: both pages alike, text only on dark sky): the picture is pinned by its own pixels, summit row 555, cut at row 960 of 1260, so the summit always sits just under the text */.pic{position:relative;isolation:isolate;color:#fff;--iw:max(100vw,1300px);text-align:center;padding:clamp(36px,5vh,56px) 0 0}.pic::before{content:"";position:absolute;z-index:-1;top:0;bottom:0;left:calc(50% - 50vw);width:100vw;-webkit-mask-image:linear-gradient(180deg,#000 80%,transparent);mask-image:linear-gradient(180deg,#000 80%,transparent);background:linear-gradient(180deg,rgba(5,9,20,.62) 0,rgba(5,9,20,.32) 55%,rgba(5,9,20,0) 78%),url(/img/sport-1400.webp) left clamp(100vw - var(--iw), 50vw - 0.66 * var(--iw), 0px) bottom calc(-300 * var(--iw) / 2400) / var(--iw) auto no-repeat,linear-gradient(180deg,#060a16,#09111f)}@media (min-width:1500px){.pic::before{background:linear-gradient(180deg,rgba(5,9,20,.62) 0,rgba(5,9,20,.32) 55%,rgba(5,9,20,0) 78%),url(/img/sport-2400.webp) left clamp(100vw - var(--iw), 50vw - 0.66 * var(--iw), 0px) bottom calc(-300 * var(--iw) / 2400) / var(--iw) auto no-repeat,linear-gradient(180deg,#060a16,#09111f)}}.pic .scene{height:calc(405 * var(--iw) / 2400 + 6px)}/* phones (Steve 13.12.): own picture with the area's sign in the visible sky, band 130px taller so it shows above the summit */@media (max-width:700px){.pic::before{background:linear-gradient(180deg,rgba(5,9,20,.62) 0,rgba(5,9,20,.32) 55%,rgba(5,9,20,0) 78%),url(/img/sport-m.webp) left clamp(100vw - var(--iw), 50vw - 0.66 * var(--iw), 0px) bottom calc(-300 * var(--iw) / 2400) / var(--iw) auto no-repeat,linear-gradient(180deg,#060a16,#09111f)}.pic .scene{height:calc(405 * var(--iw) / 2400 + 136px)}}#alle{margin-top:26px}.intro.pic{padding-top:calc(57px + clamp(36px,5vh,56px))}.pic .kick{color:rgba(235,240,250,.8);margin:0 0 12px}.pic h1{color:#fff;font:800 clamp(40px,5.6vw,76px)/.95 var(--disp);margin:0 auto;max-width:min(100%,12.5em)}.pic .pl,.pic .sub{margin:16px auto 0;max-width:60ch}.pic .dare,.pic .sub{color:rgba(235,240,250,.88)}.pic h1,.pic .pl,.pic .sub,.pic .dare,.pic .kick{text-shadow:0 1px 14px rgba(3,6,14,.75)}body{overflow-x:clip}
.kick{font:600 13px/1 var(--sans);text-transform:uppercase;letter-spacing:.3em;color:var(--gold);margin:0 0 16px;padding-left:.3em}

.intro .pl{margin:16px auto 0;font:600 clamp(18px,2vw,22px)/1.35 var(--sans);color:var(--gold);max-width:60ch}
.intro .dare{margin:8px auto 0;font-size:16.5px;color:var(--mute);max-width:60ch}
.finish{width:min(900px,100%);height:auto;margin:26px auto 0;display:block}.finish .t{stroke:var(--line);stroke-width:2}.finish .d{fill:var(--mute);opacity:.55}.finish .b{fill:none;stroke:var(--goldf);stroke-width:2}.finish .gl{fill:var(--goldf);opacity:.16}.finish .p{fill:var(--goldf)}
.cta{display:flex;flex-wrap:wrap;justify-content:center;gap:12px;padding-top:22px}
.btn{font:700 15px/1 var(--sans);text-decoration:none;padding:15px 24px;border-radius:999px;border:1px solid var(--goldf);color:#1a1406;background:var(--goldf)}
.btn.o{background:transparent;color:var(--ink)}
.intro .note{font:400 12.5px/1.4 var(--sans);color:var(--mute);margin:14px 0 0}
/* section heads */
.sec-h{text-align:center;margin:60px 0 18px}.sec-h h2{font:800 clamp(36px,5vw,60px)/.98 var(--disp);margin:0}.sec-h p{margin:10px auto 0;color:var(--mute);max-width:52ch}
/* quick picks */
.quick{display:flex;gap:8px;overflow-x:auto;padding:4px 2px 16px;scrollbar-width:thin;justify-content:safe center}
.qp{flex:0 0 auto;display:flex;flex-direction:column;gap:2px;text-align:center;border:1px solid var(--line);background:var(--surf);padding:10px 16px;border-radius:14px;min-width:8em}
.qp b{font:700 19px/1.05 var(--disp)}.qp span{font-size:12.5px;color:var(--mute)}
.qp[aria-pressed=true]{border-color:var(--goldf);box-shadow:0 0 0 2px var(--goldf) inset}.qp[aria-pressed=true] b{color:var(--gold)}
/* console */
.con{background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:22px 18px 16px;margin:0 0 18px;box-shadow:var(--shadow)}
.con-h{text-align:center}
.con-h .fl{font:600 12.5px/1.3 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--mute);margin:0}
.con-h h2{font:800 clamp(40px,7vw,72px)/.95 var(--disp);margin:6px 0 4px;color:var(--gold)}
.con-h .lead{margin:0;font-size:16.5px}.con-h h2 .eq{color:var(--mute)}.con-h h2 button.an{text-decoration:none}.con .role{font-size:13px;color:var(--mute);text-align:center;max-width:64ch;margin:14px auto 0}.con-h .lead b{font-weight:600}
.con-h .role{display:block;font-size:13px;color:var(--mute);margin:6px auto 0;max-width:62ch}
.throne{display:inline-block;font-size:13px;color:var(--ink);background:var(--surf2);border-radius:999px;padding:6px 12px;margin:10px 0 0}.throne b{color:var(--gold)}
.stamp{font:600 10.5px/1.3 var(--sans);letter-spacing:.12em;color:var(--mute);margin:8px 0 0;text-align:center}
.verdict{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 10px;align-items:baseline;margin:14px 0 2px;text-align:center}
.vs{font:700 11.5px/1 var(--sans);letter-spacing:.08em;padding:6px 10px;border-radius:999px;background:var(--surf2);color:var(--mute)}
.vs.ver,.vs.och{background:var(--goldf);color:#1a1406}.vs.cy{background:var(--youf);color:var(--on)}
.verdict p{margin:0;font-size:15.5px}.verdict p.c{color:var(--you);font-weight:600}
.rail{display:block;width:100%;height:auto;margin:4px 0 0}
.rail .trk{stroke:var(--line);stroke-width:6;stroke-linecap:round}.rail .trk.y{stroke:var(--surf2);stroke-width:4}
.rail .pk{fill:var(--mute);opacity:.75}.rail .p2{fill:var(--ink)}.rail .p1{fill:var(--goldf)}.rail .glow{fill:var(--goldf);opacity:.22}
.rail .py{fill:none;stroke:var(--you);stroke-width:2.5}
.rail .br{stroke:var(--gold);stroke-width:2;fill:none}.rail .br.c{stroke:var(--you)}
.rail text{font-family:var(--sans);font-size:12px;fill:var(--mute)}
.rail .n1{fill:var(--gold);font-family:var(--disp);font-weight:800;font-size:20px}.rail .n2{fill:var(--ink);font-family:var(--disp);font-weight:700;font-size:16px}
.rail .gtx{fill:var(--gold);font-weight:600;font-size:13px}.rail .gtx.c{fill:var(--you)}
.sw{display:grid;gap:12px;margin:16px 0 0;justify-items:center;text-align:center}.bld{margin:22px auto 0;max-width:640px;border:1.5px solid color-mix(in srgb,var(--gold) 55%,transparent);border-radius:18px;padding:18px 16px 16px;background:color-mix(in srgb,var(--gold) 7%,transparent)}.bld h3{font:800 clamp(24px,3vw,32px)/1 var(--disp);color:var(--gold);margin:0;text-align:center}.bld .bldT{margin:8px auto 0;max-width:46ch;text-align:center;color:var(--ink);font-size:15.5px}.bld .sw{margin-top:8px}
.swr{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center}
.swr>span{flex:0 0 100%;font-size:13px;color:var(--mute)}
.k{font:600 14px/1 var(--sans);background:var(--surf2);color:var(--ink);border:1px solid var(--line);padding:9px 14px;border-radius:999px}
.k[aria-pressed=true]{background:var(--youf);color:var(--on);border-color:var(--youf)}
.swr label{display:flex;gap:7px;align-items:center;font-size:14px;background:var(--surf2);border:1px solid var(--line);padding:8px 12px;border-radius:999px;cursor:pointer}
.swr input{accent-color:var(--youf);width:16px;height:16px}
.acts{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:center;margin:6px 0 0}
.hard{font:700 15px/1 var(--sans);background:transparent;color:var(--gold);border:2px solid var(--goldf);padding:12px 18px;border-radius:999px}
.wq{display:grid;gap:10px;margin-top:14px}.wq>span{font-weight:600}.wr{text-align:left;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;align-items:center}.wr b{font-weight:600}.wr em{grid-column:1;font-style:normal;opacity:.7;font-size:.9em}.wr input{grid-column:1/3;width:100%;accent-color:var(--you)}.wr output{grid-row:1;grid-column:2;font-family:var(--mono)}.nw{margin-top:12px;opacity:.8}
.share{font:700 15px/1 var(--sans);background:var(--youf);color:var(--on);border:0;padding:13px 18px;border-radius:999px}
.reset{font-size:14px;background:none;border:0;color:var(--mute);text-decoration:underline;padding:8px 4px}
.cp{font-size:13px;color:var(--you);word-break:break-all}
details.tt{margin:16px 0 0;border-top:1px solid var(--line)}
details.tt>summary{list-style:none;cursor:pointer;font-weight:600;padding:12px 0 6px;text-align:center;color:var(--mute)}
details.tt>summary::-webkit-details-marker{display:none}details.tt>summary:after{content:" ▾"}details.tt[open]>summary:after{content:" ▴"}
.tl{list-style:none;margin:0 auto;padding:0;max-width:560px;font-size:15px}
.tl li{display:grid;grid-template-columns:2em minmax(0,1fr) 4em 2.6em;gap:8px;align-items:center;padding:7px 4px;border-bottom:1px solid var(--line)}
.tl .n,.tl .x,.tl .ur{text-align:right;font-variant-numeric:tabular-nums;color:var(--mute);font-size:14px}.tl .x{color:var(--ink)}.tl .ur{color:var(--you);font-weight:600}
.tl li:first-child .nm button{color:var(--gold);font-weight:700}
button.an{all:unset;cursor:pointer;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}button.an:hover{text-decoration-color:currentColor}
.go{display:block;margin:12px auto 0;text-align:center;font-weight:600;color:var(--ink)}
/* board */
.board{margin:0 auto 18px;max-width:900px;background:var(--surf);border:1px solid var(--line);border-radius:22px;padding:6px 18px;box-shadow:var(--shadow)}
.board h2{display:none}
.brow{display:grid;grid-template-columns:minmax(7.5em,11em) minmax(0,1fr) auto;gap:2px 14px;align-items:center;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--line);padding:11px 4px}
.brow:last-child{border-bottom:0}.brow:hover b{color:var(--gold)}
.brow b{font:700 20px/1.1 var(--disp);display:inline-flex;align-items:center;gap:10px}.brow .ico{width:30px;height:30px;flex:none;filter:drop-shadow(0 1px 3px rgba(0,0,0,.35))}.sico{display:block;width:80px;height:80px;margin:34px auto -2px;filter:drop-shadow(0 3px 10px rgba(0,0,0,.4))}.brow span{font-size:14.5px}.brow em{font-size:12.5px;color:var(--mute);font-style:normal;white-space:nowrap}
.brow.off b,.brow.off span{color:var(--mute)}
.seal{display:inline-block;font:700 11px/1 var(--sans);letter-spacing:.08em;color:var(--mute);border:1px dashed var(--mute);padding:4px 8px;border-radius:999px}
.cnt{font-size:13px;color:var(--mute);margin:18px auto 24px;text-align:center;max-width:900px}
/* drawers */
details.dr{max-width:900px;margin:0 auto 10px;background:var(--surf);border:1px solid var(--line);border-radius:18px;padding:0 20px}
details.dr>summary{list-style:none;cursor:pointer;font:800 24px/1 var(--disp);padding:18px 0;text-align:center}
details.dr>summary::-webkit-details-marker{display:none}details.dr>summary:after{content:"  +";color:var(--gold)}details.dr[open]>summary:after{content:"  −"}
details.dr .in{padding:0 0 18px;max-width:72ch;margin:0 auto}details.dr p,details.dr li{color:var(--mute);font-size:15.5px}details.dr li{margin:0 0 8px}details.dr b{color:var(--ink)}
.crit{font:800 26px/1.1 var(--disp);color:var(--gold)!important;margin:10px 0 6px}
.src{padding-left:18px}.src span{font-size:14px}.hdb{font-size:12px;word-break:break-word}
/* sport page */
.back{margin:88px 0 0;text-align:center;font-size:14px}
.sh{font:800 clamp(56px,10vw,120px)/.9 var(--disp);margin:10px 0 16px;text-align:center}
.nc{font-size:14.5px;background:var(--surf);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin:0 auto 14px;max-width:72ch;text-align:center}
.reach{font-size:14px;color:var(--mute);margin:0 auto 18px;max-width:72ch;text-align:center}.reach b{color:var(--ink);font-weight:600}
.roles{display:flex;gap:8px;overflow-x:auto;margin:0 0 14px;padding:2px;justify-content:safe center}
.rt{flex:0 0 auto;display:flex;flex-direction:column;gap:2px;text-align:center;border:1px solid var(--line);background:var(--surf);padding:10px 16px;border-radius:14px}
.rt b{font:700 19px/1 var(--disp)}.rt span{font-size:12.5px;color:var(--mute)}
.rt[aria-pressed=true]{box-shadow:0 0 0 2px var(--goldf) inset;border-color:var(--goldf)}.rt[aria-pressed=true] b{color:var(--gold)}
.rt.gapt{border-style:dashed}
.gapfile{border:1px dashed var(--mute);background:var(--surf);border-radius:22px;padding:24px;margin:0 0 18px;text-align:center}
.gapfile h2{font:800 34px/1 var(--disp);margin:10px 0 8px}.gapfile p{margin:6px auto 0;color:var(--mute);max-width:62ch}
details.ls{border-top:1px solid var(--line);padding:10px 0}
details.ls summary{cursor:pointer;font:700 18px/1.3 var(--disp)}
details.ls p{color:var(--mute);font-size:14px;max-width:75ch;margin:6px 0}
.lsec{max-width:900px;margin:0 auto}.lsec h2{font:800 32px/1 var(--disp);margin:34px 0 8px;text-align:center}
.tw{overflow:auto;max-height:520px;border:1px solid var(--line);border-radius:12px;background:var(--surf)}
table{border-collapse:collapse;font-size:13.5px;width:100%}
th,td{padding:6px 9px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
th{position:sticky;top:0;background:var(--surf2);font-weight:600}td.num{text-align:right;font-variant-numeric:tabular-nums}
/* all fields panel */
.panel{position:fixed;inset:0;z-index:25;background:var(--bg);overflow:auto;padding:0 0 40px}
.panel .wrap{padding-top:18px}.panel h2{font:800 38px/1 var(--disp);margin:0 0 14px;text-align:center}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:8px}
.pf{text-align:left;border:1px solid var(--line);background:var(--surf);padding:10px 12px;border-radius:14px}.pf:hover{border-color:var(--goldf)}
.pf b{display:block;font:700 18px/1.05 var(--disp)}.pf span{font-size:12.5px;color:var(--mute)}.pf.off{border-style:dashed}
.pclose{float:right}.panel .tb,.ov .tb{border-color:var(--line);background:var(--surf);color:var(--ink)}
/* card */
.ov{position:fixed;inset:0;background:rgba(10,15,30,.6);backdrop-filter:blur(3px);display:flex;align-items:flex-start;justify-content:center;padding:5vh 12px;z-index:30;overflow:auto}
.card{background:var(--surf);border:1px solid var(--line);border-radius:22px;max-width:640px;width:100%;padding:22px 22px 18px;position:relative;box-shadow:var(--shadow)}
.card h2{font:800 44px/.95 var(--disp);margin:0 0 4px;color:var(--gold)}.card .sub{font-size:13.5px;color:var(--mute);margin:0 0 12px}
.card .x{position:absolute;top:14px;right:14px}
.kv{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:8px;margin:0 0 12px}
.kv div{background:var(--surf2);border-radius:12px;padding:10px}.kv b{display:block;font:800 26px/1.05 var(--disp)}.kv span{font-size:12px;color:var(--mute)}
.card h4{font:800 19px/1.2 var(--disp);margin:14px 0 4px}.card p,.card li{font-size:14.5px;color:var(--mute)}.card ul{padding-left:18px;margin:4px 0}
.duel{display:grid;grid-template-columns:1fr auto 1fr;gap:6px 10px;font-size:14.5px;align-items:center}.duel .c{font-size:12px;color:var(--mute);text-align:center}
.duel .w{font-weight:700;color:var(--gold)}.duel .r{text-align:right}
select{background:var(--surf2);border:1px solid var(--line);border-radius:10px;padding:8px;color:var(--ink)}
.rv{font-size:11.5px;color:var(--mute);margin-top:10px}
footer{padding:26px 0 46px;font-size:13px;color:var(--mute);text-align:center}
@media (max-width:600px){.brow{grid-template-columns:minmax(0,1fr) auto}.brow span{grid-column:1/-1;grid-row:2}.tl li{grid-template-columns:1.8em minmax(0,1fr) 3.6em 2.2em}.brand{font-size:19px}.tb,.allf,.thm{padding:7px 9px;font-size:12px}.con{padding:18px 12px 14px;border-radius:18px}.board{padding:4px 12px}}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
</style></head><body>
<header class="solid"><div class="wrap"><a class="brand" href="/" id="home" aria-label="AllTimePeak.com">__LOGO__<span>AllTimePeak<i>.com</i></span></a><nav class="area" aria-label="Bereiche"><a href="/sport/" aria-current="page" id="aSport">Sport</a><a href="/economy/" id="aEco">Wirtschaft</a><a href="/history/" id="aHist">Geschichte</a><a href="/questions/" id="aQ">Fragen</a><a href="/books/" id="aBk">Bücher</a><a href="/video-games/" id="aGm">Videospiele</a></nav>
<div class="tools"><button class="allf" id="allf"></button><button class="tb" data-l="de">DE</button><button class="tb" data-l="en">EN</button><button class="thm" id="th" aria-label="Hell oder dunkel"></button></div></div></header>
<div class="panel" id="pn" hidden></div>
<div class="wrap"><main id="m"></main><footer id="ft"></footer></div>
<div class="ov" id="ov" hidden></div>
__SCRIPTS__<script>
const SY=t=>lang==='de'?t.replace(/\b(\d{4})[-–](\d{2})[-–](\d{4})[-–](\d{2})\b/g,'$1/$2–$3/$4').replace(/\b(\d{4})[-–](\d{2})\b/g,'$1/$2'):t.replace(/\b(\d{4})[-–](\d{2})[-–](\d{4})[-–](\d{2})\b/g,'$1–$2 to $3–$4').replace(/\b(\d{4})-(\d{2})\b/g,'$1–$2');
const $=id=>document.getElementById(id),esc=s=>SY(String(s)).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
let lang='de',theme='dark';try{const qp=new URLSearchParams(location.search).get('lang');if(qp==='de'||qp==='en'){localStorage.setItem('atp-lang',qp);history.replaceState(null,'',location.pathname+location.hash)}lang=localStorage.getItem('atp-lang')||(navigator.language||'de').slice(0,2);if(lang!=='en')lang='de';theme=localStorage.getItem('atp-theme')||'dark'}catch(e){}
const HDB='"The information used herein was obtained free of charge from and is copyrighted by the Hockey Databank project. For more information about the Hockey Databank project please visit http://sports.groups.yahoo.com/group/hockey-databank"';
const SRC=[
['English Wikipedia','https://en.wikipedia.org','CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/',{de:'Titel, Medaillen und Siege aller Titelsportarten, Cricket, Auszeichnungen, NHL-Scorer ab 2018/19, Kader und Meister der NBA ab 2010/11',en:'Titles, medals and wins of all title sports, cricket, awards, NHL scoring leaders from 2018–19, NBA rosters and champions from 2010–11'}],
['Wikidata','https://www.wikidata.org','CC0 1.0','https://creativecommons.org/publicdomain/zero/1.0/',{de:'FIDE-Wertungen ab 2001, Positionen, Länder, Lebensdaten',en:'FIDE ratings from 2001, positions, countries, life dates'}],
['Tennis databases, files, and algorithms by Jeff Sackmann / Tennis Abstract (tennis_atp, tennis_wta)','https://github.com/JeffSackmann',{de:'CC BY-NC-SA 4.0 (nichtkommerziell)',en:'CC BY-NC-SA 4.0 (non-commercial)'},'https://creativecommons.org/licenses/by-nc-sa/4.0/',{de:'Tennis: alle Tour-Matches ab 1968',en:'Tennis: every tour match from 1968'}],
['Jolpica-F1','https://github.com/jolpica/jolpica-f1',{de:'CC BY-NC-SA 4.0 (nichtkommerziell)',en:'CC BY-NC-SA 4.0 (non-commercial)'},'https://creativecommons.org/licenses/by-nc-sa/4.0/',{de:'Formel 1: Ergebnisse 1950–2026',en:'Formula 1: results 1950–2026'}],
['F1DB','https://github.com/f1db/f1db','CC BY 4.0','https://creativecommons.org/licenses/by/4.0/',{de:'Formel 1: Gegenprobe der Ergebnisse',en:'Formula 1: cross-check of the results'}],
['FiveThirtyEight','https://github.com/fivethirtyeight/data','CC BY 4.0','https://creativecommons.org/licenses/by/4.0/',{de:'Basketball: RAPTOR 1976/77–2021/22 und Spiel-Elo; Quarterback-Werte bis 2022 (über nfeloqb)',en:'Basketball: RAPTOR 1976–77 to 2021–22 and game Elo; quarterback values to 2022 (via nfeloqb)'}],
['nflverse','https://github.com/nflverse/nflverse-data','CC BY 4.0','https://creativecommons.org/licenses/by/4.0/',{de:'American Football: Quarterback-Saisons (EPA)',en:'American football: quarterback seasons (EPA)'}],
['databaseBasketball.com (www.databaseBasketball.com)','https://www.databasebasketball.com',{de:'frei nutzbar, mit Namensnennung',en:'free to use, with credit'},'',{de:'Basketball: Kader und Mannschaften bis 2009/10',en:'Basketball: rosters and teams to 2009–10'}],
['Baseball Databank (Chadwick Bureau)','https://github.com/chadwickbureau/baseballdatabank','CC BY-SA 3.0','https://creativecommons.org/licenses/by-sa/3.0/',{de:'Baseball: Major Leagues 1871–2021',en:'Baseball: major leagues 1871–2021'}],
['Hockey Databank','https://github.com/rippinrobr/hockey-databank',{de:'frei nutzbar, mit dem Hinweis unten',en:'free to use, with the notice below'},'',{de:'Eishockey: NHL bis 2017/18',en:'Ice hockey: NHL to 2017–18'}],
['David Schoch: football-data (schochastics)','https://github.com/schochastics/football-data','Open Data Commons Attribution 1.0','https://opendatacommons.org/licenses/by/1-0/',{de:'Fußball: Tore und Vorlagen der fünf Topligen; Ergebnisse für Club-Elo und Liga-Stärke',en:'Football: goals and assists in the top five leagues; results for club Elo and league strength'}],
['RSSSF (Rec.Sport.Soccer Statistics Foundation)','https://www.rsssf.org',{de:'Kopieren mit Nennung erlaubt (Angaben je Seite und Autor)',en:'copying allowed with acknowledgement (given per page and author)'},'',{de:'Fußball: Karrierezahlen und Tabellen früherer Jahrzehnte, mit Nennung des Autors der jeweiligen Seite in den Daten',en:'Football: career figures and tables of earlier decades, with the author of each page named in the data'}],
['Ipsos: Global Views on Sports and Exercise (2021)','https://www.ipsos.com/en-us/news-polls/global-views-to-sports-2021',{de:'Umfrage, nur einzelne Zahlen (Fakten), keine Lizenz',en:'survey, single figures only (facts), no licence'},'',{de:'Größe der Sportart: Anteil der Menschen, die den Sport in einer normalen Woche ausüben (29 Länder)',en:'Size of the sport: share of people who practise it in a normal week (29 countries)'}],
[{de:'Mitgliederzahlen der Weltverbände',en:'Member counts of the world federations'},'',{de:'Fakten, keine Lizenz',en:'facts, no licence'},'',{de:'Größe der Sportart (Zahl der Mitgliedsverbände), je Sport von der Seite des Weltverbands; Stand und Quelle sind je Sport bei den Daten geführt',en:'Size of the sport (number of member federations), per sport from the world federation; date and source are kept per sport with the data'}]];
const T={de:{wQ:'Was zählt wie viel?',wD:'Dominanz',wDx:'Vorsprung der besten fünf Saisons',wP:'Beste Phase',wPx:'der stärkste Abschnitt am Stück',wL:'Jahre an der Spitze',wLx:'Zahl der Spitzenjahre',wT:'Titel',wTx:'Titel pro Saison',noW:'Hier zählen Titel, Siege oder Medaillen, keine Bausteine. Drehen kannst du an den Listen.',noW1:'Hier zählt eine Liste aus Titeln, Siegen oder Medaillen. Zu drehen gibt es nichts.',own2:'Alle Daten wurden ausgewertet und verdichtet; die Zahlen auf dieser Seite sind abgeleitet, nicht die Originale. Die abgeleiteten Listen stehen jeweils unter der Lizenz ihrer Quelle: Felder aus Wikipedia unter CC BY-SA 4.0, Tennis und Formel 1 unter CC BY-NC-SA 4.0 (Namensnennung, nur nichtkommerziell, Weitergabe unter gleichen Bedingungen), die übrigen wie oben genannt.',vTieN:'{a} liegen gleichauf.',gapS:'{d} Abstand',yrsS:'Nach deinen Regeln: {d} Abstand',leadL:'Vorsprung {x} · {d} vor {b}',ctaA:'Dreh an den Regeln',ctaB:'Alle {n} Felder',heroN:'Ein Ergebnis ist ein Modell, kein Beweis.',dare:'Dreh selbst an der Formel und versuch, die Nr. 1 vom Thron zu kippen.',thr:'Thron-Festigkeit: vorn in {h} von {n} Regelvarianten',thrTie:'Kopf an Kopf: {a} vorn in {x}, {b} in {y}, gleichauf in {z} von {n} Varianten',hard:'Härtetest gegen die Nr. 1',sMain:'HAUPTWERTUNG',sLevel:'GLEICHAUF',sFall:'THRONSTURZ',sShrink:'VORSPRUNG SCHMILZT',sHold:'HÄLT STAND',vHold:'Auch nach deinen Regeln bleibt {a} vorn, {d} vor {b}.',vShrink:'{a} bleibt vorn, aber nur noch {d} vor {b}.',vFall:'Nach deinen Regeln liegt {a} vorn, {d} vor {b}. In der Hauptwertung: Platz {r}.',vLevel:'Nach deinen Regeln liegen {a} und {b} gleichauf.',gapW:'Abstand',yrs:'deine Regeln',railA:'Zielfoto: die Top 10 dieses Feldes auf ihrer eigenen Skala',gapL:'Lücke',top10:'Top 10, Karten und Duelle',sealed:'LÜCKE',fcnt:'{n} Felder',fcnt1:'1 Feld',gcnt:'{n} offen',allB:'{n} Felder',gapP:'Lieber eine Lücke als eine Schätzung. Die Daten für mehr gibt es. Sie sind nur nicht frei zugänglich.',rs:'Dein Prüfstand: Dreh an den Regeln.',rsT:'Wähle ein Feld, dreh an den Regeln oder starte den Härtetest. Gold ist die Hauptwertung, Eisblau sind deine Regeln. Hält die Nr. 1?',allF:'Alle {n} Felder',goS:'Ganze Sportart ansehen: {s}',own:'Deine Regeln',ownT:'Stell um, was dir fair erscheint: Dominanz, beste Phase, Jahre an der Spitze, Titel. Gerechnet wird mit derselben Formel wie die Hauptwertung.',qt:'Schnelltest:',q1:'Nur gegen die Nächsten',q2:'Gegen die breite Spitze',q3:'Nur die erste Liste',t10:'Top 10',t20:'Top 20',fr:'ab Platz {c}',all3:'alle drei',share:'Teilen',bldH:'Bau deine eigene Wertung',bldT:'Was zählt für dich mehr? Schieb die Regler, die Rangliste rechnet sofort neu. Hält die Nr. 1?',shM:'{f}: {a} liegt vorn, {d} vor {b}. Gemessen aus frei zugänglichen Daten. Und nach deinen Regeln?',shMT:'{f}: {a} liegen gleichauf. Gemessen aus frei zugänglichen Daten. Und nach deinen Regeln?',shP:'Wer setzte sich am weitesten von der Konkurrenz ab? Gemessen in jeder Sportart, aus frei zugänglichen Daten.',copied:'Link kopiert. Füg ihn ein, wo du willst.',stamp:'NUR FÜR DIESES FELD · NICHT ÜBER SPORTARTEN VERGLEICHBAR',robust:'Robust: Keine einzelne Einstellung ändert Platz 1.',tip:'Kipp-Punkt: Mit „{x}“ liegt {a} vorn.',shareT:'{f}: Nach meinen Regeln liegt {a} vorn, {d} vor {b}. Wie sieht es nach deinen aus?',yrH:'dein Platz',vMain:'{a} liegt vorn, {d} vor {b}.',vTie:'{a} und {b} liegen gleichauf.',vSame:'Nach deinen Regeln bleibt {a} vorn, {d} vor {b}.',vNew:'Nach deinen Regeln liegt {a} vorn, {d} vor {b}. In der Hauptwertung: Platz {r}.',reset:'Zurück zur Hauptwertung',cnt:'{a} Felder, {b} gemessen, {d} offen.',idx:'Alle Sportarten',idxT:'Eine Zeile pro Sportart. Tipp drauf, und du stehst im Messpult.',h1:'Wer setzte sich am weitesten von der Konkurrenz ab?',pl:'Gemessen gegen die Konkurrenz der eigenen Zeit, aus frei zugänglichen Daten.',do:'Was diese Seite tut',doT:'Alle werden an der Konkurrenz ihrer Zeit gemessen: im eigenen Sport, in der eigenen Rolle, so weit die Daten reichen. Die Formel ist auf dieser Seite beschrieben.',dont:'Was sie nicht tut',dontT:'Wir messen, wer angetreten ist und Spuren hinterlassen hat, nicht, wer es hätte werden können. Kein Urteil über Sportarten hinweg. Kein Raten: Wo frei zugängliche Daten fehlen, bleibt eine Lücke. Wo die Daten schief sind, sagen wir es.',crit:'Die Daten für mehr gibt es. Sie sind nur nicht frei zugänglich.',critT:'Defensivwerte, Tracking und ganze Ligen liegen hinter Lizenzen und Bezahlschranken. Frühe Jahrzehnte sind oft gar nicht erfasst. Hier wird nichts zugekauft. Was nicht alle frei nachrechnen können, zählt nicht.',fields:'Felder',rf:'mit Wertung',rp:'davon mit benannten Lücken',ro:'noch nicht messbar',model:'Ein Ergebnis ist ein Modell, kein Beweis.',meth:'Methodik und Quellen',miss:'Fehlt',has:'Gemessen',reach:'Wie weit die Daten reichen',level:'gleichauf',open:'Alle Listen',back:'← Alle Sportarten',gap:'Lücke',lead:'Vorsprung',gap2:'Abstand zum Zweiten',nc:'<b>Diese Zahlen gelten nur innerhalb ihres Feldes.</b> Sportarten sind verschieden groß, verschieden gemessen und verschieden dicht besetzt. Wer sie über Sportarten vergleicht, vergleicht&nbsp;Unvergleichbares.',ranking:'Feldwertung',lists:'Die Listen dieser Sportart',
 how:'So wird gemessen',howL:['Das Verfahren heißt <b>Dreier-Peak-Index</b>: ein offenes Modell von Steve Dreier (Dreier Labs), frei nutzbar unter CC BY 4.0 mit Namensnennung.','Jede Saison: Wie weit lag jemand vor den Besten im eigenen Sport? Maßstab ist, wie weit die Besten untereinander auseinanderliegen. In jeder Saison zählt die Mitte der Spitze erst ab Platz 4, damit ein Ausreißer sich nicht selbst misst.','Daraus entstehen vier Bausteine: Dominanz der besten fünf Saisons (40 %), die beste Phase (25 %), die Zahl der Spitzenjahre (20 %) und Titel pro Saison (15 %).','Wo es mehrere frei zugängliche Listen gibt, zählt jede gleich: gemittelt über alle Listen, über Top 10 und Top 20 und, für die Feldwertung, über die Mitte ab Platz 2, 3 und 4. Der Vorsprung in der Feldwertung ist dieser Mittelwert. Das Pult rechnet genauso; dort drehst du an den vier Bausteinen, wo es sie gibt.','Gemessen wird der Vorsprung auf die Konkurrenz derselben Zeit. In einer schwachen Ära kann er größer wirken, als er war.','Liegen zwei weniger als 0,10 auseinander, gelten sie als gleichauf, ohne Reihenfolge.','Die Zahlen gelten nur innerhalb eines Feldes. Über Sportarten hinweg sind sie nicht vergleichbar, auch wenn sie so aussehen. Felder sind verschieden groß, verschieden gemessen und verschieden dicht besetzt. Wer allein weit vorn liegt, stößt je nach Einstellung bei etwa 3,3 bis 4,6 an die Obergrenze der Formel.','Männer und Frauen getrennt. Im Teamsport hat jede Rolle ihre eigene Wertung; eine Rolle steht nie für den ganzen Sport.'],
 not:'Was nicht gemessen wird',notL:['Wer über Sportarten hinweg der Größte ist: Sportarten sind verschieden groß, verschieden gemessen und verschieden dokumentiert. Jede Zahl dafür wäre ausgedacht, nicht gemessen.','Wie stark eine Liga früher war (Erweiterungen, Konkurrenzligen, Boykotte): Frei zugängliche Daten messen das nicht. Alle werden an ihren Zeitgenossen gemessen.','Ruhm und Reichweite zählen nicht in die Rangfolge.','Felder ohne fairen Maßstab bleiben offen, mit Grund.'],
 bk:'Baukasten',bkT:'Stell selbst ein, was zählt: Dominanz, beste Phase, Jahre an der Spitze, Titel. Die Rangliste rechnet sich sofort neu. Steht alles auf 40, 25, 20 und 15, siehst du die Hauptwertung.',bkL:'Welche Listen zählen?',bkN:'Wie breit ist die Spitze?',bkC:'Ab welchem Platz zählt die Mitte?',all:'alle',both:'beide',yours:'Deine Rangliste',same:'= Hauptwertung',card:{rank:'Platz im Feld',lead:'Vorsprung',years:'Jahre',lists:'In den Listen der Sportart',rec:'Bilanz',nm:'Was nicht gemessen ist',duel:'Duell in derselben Sportart',pick:'Gegner wählen',close:'Schließen',rv:'Regel:',inf:'nur im eigenen Feld',wiki:'Wikipedia'},src:'Quellen und Lizenzen',srcT:'Gezählt wird nur, was frei zugänglich ist. Diese Quellen tragen die Wertungen. Zwei davon erlauben nur nichtkommerzielle Nutzung, darum bleibt die Seite nichtkommerziell: keine Werbung, keine Bezahlinhalte.',ind:'Unabhängiges Hobbyprojekt. Keine Verbindung zu und keine Billigung oder Förderung durch Verbände, Ligen, Vereine, Sportlerinnen und Sportler, Datenanbieter oder das IOC. Alle Namen und Marken gehören ihren Inhabern.',imp:'Impressum',dsg:'Datenschutz'},
 en:{wQ:'How much does each count?',wD:'Dominance',wDx:'lead in the best five seasons',wP:'Best spell',wPx:'the strongest stretch in a row',wL:'Years at the top',wLx:'number of top years',wT:'Titles',wTx:'titles per season',noW:'Here titles, wins or medals count, not building blocks. You can choose the lists.',noW1:'Here one list of titles, wins or medals counts. There is nothing to tweak.',own2:'All data were processed and condensed; the numbers on this page are derived, not the originals. The derived lists each carry the licence of their source: fields from Wikipedia under CC BY-SA 4.0, tennis and Formula 1 under CC BY-NC-SA 4.0 (credit, non-commercial only, share alike), the others as listed above.',vTieN:'{a} are level.',gapS:'{d} clear',yrsS:'Your rules: {d} clear',leadL:'Lead {x} · {d} ahead of {b}',ctaA:'Tweak the rules',ctaB:'All {n} fields',heroN:'Every result is a model, not a proof.',dare:'Tweak the formula yourself and try to knock number one off the throne.',thr:'Throne hold: first in {h} of {n} rule variants',thrTie:'Dead heat: {a} first in {x}, {b} in {y}, level in {z} of {n} variants',hard:'Stress-test number one',sMain:'MAIN RANKING',sLevel:'DEAD HEAT',sFall:'DETHRONED',sShrink:'LEAD SHRINKS',sHold:'HOLDS FIRM',vHold:'Under your rules too, {a} stays first, {d} ahead of {b}.',vShrink:'{a} stays first, but only {d} ahead of {b}.',vFall:'Under your rules {a} leads, {d} ahead of {b}. Main ranking: #{r}.',vLevel:'Under your rules {a} and {b} are level.',gapW:'Gap',yrs:'your rules',railA:'Photo finish: the top 10 of this field on its own scale',gapL:'Gap',top10:'Top 10, cards and head-to-heads',sealed:'GAP',fcnt:'{n} fields',fcnt1:'1 field',gcnt:'{n} open',allB:'{n} fields',gapP:'Better an honest gap than an estimate. More data exist. They are just not openly available.',rs:'Your test bench: tweak the rules.',rsT:'Pick a field, tweak the rules or run the stress test. Gold is the main ranking, ice blue is your rules. Does number one hold?',allF:'All {n} fields',goS:'See the whole sport: {s}',own:'Your rules',ownT:'Set what seems fair to you: dominance, best spell, years at the top, titles. It uses the same formula as the main ranking.',qt:'Quick test:',q1:'Only against the nearest',q2:'Against the wide top',q3:'First list only',t10:'Top 10',t20:'Top 20',fr:'from #{c}',all3:'all three',share:'Share',bldH:'Build your own ranking',bldT:'What matters more to you? Move the sliders and the ranking recalculates at once. Does number one hold?',shM:'{f}: {a} leads, {d} ahead of {b}. Measured from open data. And under your rules?',shMT:'{f}: {a} are level. Measured from open data. And under your rules?',shP:'Who pulled furthest away from the competition? Measured within each sport, from open data.',copied:'Link copied. Paste it anywhere.',stamp:'THIS FIELD ONLY · NOT COMPARABLE ACROSS SPORTS',robust:'Robust: no single setting changes first place.',tip:'Tipping point: with “{x}”, {a} leads.',shareT:'{f}: under my rules {a} leads, {d} ahead of {b}. What do yours say?',yrH:'your rank',vMain:'{a} leads, {d} ahead of {b}.',vTie:'{a} and {b} are level.',vSame:'Under your rules {a} stays first, {d} ahead of {b}.',vNew:'Under your rules {a} leads, {d} ahead of {b}. Main ranking: #{r}.',reset:'Back to the main ranking',cnt:'{a} fields, {b} measured, {d} open.',idx:'All sports',idxT:'One line per sport. Tap one to open it at the console.',h1:'Who pulled furthest away from the&nbsp;competition?',pl:'Measured against the competition of their own time, from open data.',do:'What this site does',doT:'Everyone is measured against the competition of their time: in their own sport, in their own role, as far as the data go. The formula is described on this page.',dont:'What it does not do',dontT:'We measure who competed and left traces, not who could have been. No verdict across sports. No guessing: where open data are missing, a gap remains. Where the data are skewed, we say so.',crit:'More data exist. They are just not openly available.',critT:'Defensive values, tracking and whole leagues sit behind licences and paywalls. Early decades are often not recorded at all. Nothing here is bought in. If not everyone can recalculate it for free, it does not count.',fields:'fields',rf:'with a ranking',rp:'of these with named gaps',ro:'not yet measurable',model:'Every result is a model, not a proof.',meth:'Method and sources',miss:'Missing',has:'Measured',reach:'How far the data reach',level:'level',open:'All lists',back:'← All sports',gap:'Gap',lead:'Lead',gap2:'gap to second',nc:'<b>These numbers hold only within their field.</b> Sports differ in size, in what is measured and in how dense the top is. Comparing them across sports is comparing apples and&nbsp;oranges.',ranking:'Field ranking',lists:'Lists for this sport',
 how:'How it is measured',howL:['The method is called the <b>Dreier Peak Index</b>: an open model by Steve Dreier (Dreier Labs), free to use under CC BY 4.0 with credit.','Each season: how far ahead of the best in their sport was someone? The yardstick is how far apart the best are from each other. In every season the centre of the top is taken from place 4 down, so an outlier never measures itself.','This gives four building blocks: dominance of the best five seasons (40%), the best spell (25%), the number of top years (20%) and titles per season (15%).','Where several openly available lists exist, each counts the same: averaged over all lists, over top 10 and top 20 and, for the field ranking, over the centre from place 2, 3 and 4. The lead in the field ranking is that average. The console works the same way; there you tweak the four building blocks where a field has them.','The lead is measured against the competition of the same time. In a weak era it can look bigger than it was.','Less than 0.10 apart counts as level, with no order.','The numbers hold only within one field. Across sports they are not comparable, even if they look it. Fields differ in size, in what is measured and in how dense the top is. A lone leader hits the ceiling of the formula at about 3.3 to 4.6, depending on the setting.','Men and women are ranked separately. In team sports each role has its own ranking; a role never stands for the whole sport.'],
 not:'What is not measured',notL:['Who is greatest across sports: sports differ in size, in measure and in records. Any number for that would be made up, not measured.','How strong a league used to be (expansions, rival leagues, boycotts): openly available data do not measure it. Everyone is measured against their contemporaries.','Fame and reach do not count towards the ranking.','Fields without a fair measure stay open, with the reason.'],
 bk:'Builder',bkT:'Set what counts: dominance, best spell, years at the top, titles. The ranking recomputes at once. Set to 40, 25, 20 and 15, you see the main ranking.',bkL:'Which lists count?',bkN:'How wide is the top?',bkC:'Where does the centre start?',all:'all',both:'both',yours:'Your ranking',same:'= main ranking',card:{rank:'Rank in the field',lead:'Lead',years:'Years',lists:'In their sport’s lists',rec:'Record',nm:'What is not measured',duel:'Head-to-head in the same sport',pick:'Choose an opponent',close:'Close',rv:'Rule:',inf:'within the field only',wiki:'Wikipedia'},src:'Sources and licences',srcT:'Only openly available data count. These sources carry the rankings. Two of them allow non-commercial use only, so the page stays non-commercial: no ads, no paid content.',ind:'Independent hobby project. Not affiliated with, endorsed or sponsored by any federation, league, club, athlete, data provider or the IOC. All names and trade marks belong to their owners.',imp:'Legal notice',dsg:'Privacy'}};
const L=()=>lang==='de'?1:0,num=x=>{const t=String(x).replace('-','−');return lang==='de'?t.replace('.',','):t};
const cap=x=>x?x[0].toUpperCase()+x.slice(1):x,lab=e=>cap((L()?e.pd:e.p)||(lang==='de'?'Gesamt':'Overall'));
const fill=(s,o)=>s.replace(/\{(\w)\}/g,(_,k)=>o[k]);
const FIELDS=()=>DATA.flatMap(x=>x.fields.map(e=>[x,e]));
const OK=()=>FIELDS().filter(([x,e])=>e.st==='ok'&&e.v);
const tnames=(e,sep)=>e.top.slice(0,1+(e.tn||1)).map(r=>esc(r[0])).join(sep);
const fieldOf=f=>DATA.flatMap(x=>x.fields).find(x=>x.f===f),sportOf=e=>DATA.find(y=>y.fields.includes(e));
let HERO='';const SEL={};
function flab(x,e){const l=lab(e),s=L()?x.gd:x.g;return x.fields.length>1||l.toLowerCase()!==s.toLowerCase()?`${s} · ${l}`:s}
// ---------- the formula (same as cross_sport_run.field_x)
const ident=nm=>{let n=nm.normalize('NFKD').replace(/[^\x00-\x7f]/g,'').toLowerCase().trim(),first,last;
 if(n.includes(',')){const i=n.indexOf(',');last=n.slice(0,i).trim();first=n.slice(i+1).trim()}else{const parts=n.replace(/\b(jr|sr|iii|ii)\b\.?/g,'').split(/\s+/).filter(Boolean);first=parts.length>1?parts[0]:'';last=parts[parts.length-1]||''}
 return last.replace(/[^a-z]/g,'')+' '+((first.split(/\s+/).filter(Boolean)[0]||'').replace(/[^a-z]/g,''))};
// field_x of cross_sport_run: scale = SD of places 1..n, centre = mean of places c..c+n-1; keyed by ident, a later same ident overwrites
function fx(d,n,c){const v=d.map(r=>r[1]).sort((a,b)=>b-a),sc=v.slice(0,n),ce=v.slice(c-1,c-1+n).length?v.slice(c-1,c-1+n):sc,mu=ce.reduce((a,b)=>a+b,0)/ce.length,m2=sc.reduce((a,b)=>a+b,0)/sc.length,sd=Math.sqrt(sc.reduce((a,b)=>a+(b-m2)**2,0)/sc.length),o={};
 [...d].sort((a,b)=>b[1]-a[1]).slice(0,Math.max(10,n)).forEach(([p,x])=>{o[ident(p)]=[p,sd?(x-mu)/sd:0]});return o}
const W0=[40,25,20,15],BS={},DEFS=e=>({v:e.v.map(()=>true),n:[10,20],c:[2,3,4],w:[...W0]});
function bst(e){return BS[e.f]||(BS[e.f]=DEFS(e))}
const wDef=S=>!S.w||S.w.every((x,i)=>x===W0[i]);
function isDef(e){const S=bst(e);return S.v.every(x=>x)&&wDef(S)}
// model 1.6: a list's values under the chosen weights (shares of their sum); at the main weights the published values
function vals(V,S){if(!V.b||wDef(S))return V.d;const sw=S.w.reduce((x,y)=>x+y,0)||1,f=S.w.map((w,k)=>w/sw/(W0[k]/100)*V.a[k]);return V.b.map(r=>[r[0],f[0]*r[1]+f[1]*r[2]+f[2]*r[3]+f[3]*r[4]+(r[5]||0)])}
// field_ranking.field_value: the 10 best of the main list; missing in a setting = that setting's lowest value
function calc(e,S){const main=[...vals(e.v[0],S)].sort((a,b)=>b[1]-a[1]),listed=[],disp={};
 for(const [p] of main){const i=ident(p);if(!(i in disp)){disp[i]=p;listed.push(i)}if(listed.length===10)break}
 const acc={};listed.forEach(i=>acc[i]=[]);
 e.v.forEach((V,k)=>{if(!S.v[k])return;const D=vals(V,S);for(const n of S.n)for(const c of S.c){const o=fx(D,n,c),vals=Object.values(o).map(r=>r[1]),mn=Math.min(...vals);listed.forEach(i=>acc[i].push(i in o?o[i][1]:mn))}});
 return listed.map(i=>[disp[i],acc[i].reduce((x,y)=>x+y,0)/acc[i].length]).sort((a,b)=>b[1]-a[1]||(ident(a[0])<ident(b[0])?-1:1))}
const same=(A,B)=>JSON.stringify(A)===JSON.stringify(B);
// model 1.6: every non-empty set of lists x the main weights and each weight x0.5 and x1.5 (others rescaled, model.weight_variants)
const VCACHE={};
function wVars(e){if(!e.w)return [[...W0]];const out=[[...W0]];for(let k=0;k<4;k++)for(const f of [.5,1.5]){const w=[...W0];w[k]=W0[k]*f;const rest=100-w[k],oth=100-W0[k];for(let j=0;j<4;j++)if(j!==k)w[j]=W0[j]*rest/oth;out.push(w.map(x=>Math.round(x*100)/100))}return out}
function variants(e){if(VCACHE[e.f])return VCACHE[e.f];const k=e.v.length,out=[];
 for(let m=1;m<(1<<k);m++)for(const w of wVars(e)){const S={v:e.v.map((_,i)=>!!(m>>i&1)),n:[10,20],c:[2,3,4],w},r=calc(e,S);out.push({S,r,g:r[1]?r[0][1]-r[1][1]:9})}
 return VCACHE[e.f]=out}
function throne(e){const t=T[lang],V=variants(e),lead=e.top[0][0];if(V.length<2)return '';
 if(e.tie){const cnt={};V.forEach(v=>{const k=v.g<0.1?'=':v.r[0][0];cnt[k]=(cnt[k]||0)+1});const a=e.top[0][0],b=e.top[1][0];
  return fill(t.thrTie,{a:esc(a),x:cnt[a]||0,b:esc(b),y:cnt[b]||0,z:cnt['=']||0,n:V.length})}
 const h=V.filter(v=>v.r[0][0]===lead).length;return fill(t.thr,{h:`<b>${h}</b>`,n:V.length})}
function hardest(e){const lead=e.top[0][0];let best=null,bs=1e9;for(const v of variants(e)){const me=v.r.find(r=>r[0]===lead),other=v.r.find(r=>r[0]!==lead),s=(me?me[1]:-9)-(other?other[1]:0);if(s<bs){bs=s;best=v.S}}return best}
// ---------- the photo-finish rail (SVG, own scale per field)
function railW(){const mw=($('m')&&$('m').clientWidth)||1000;return Math.round(Math.max(300,Math.min(980,mw-40)))}
function railSVG(e,main,mine){const t=T[lang],W=railW(),P=26,ty=78,yy=128,H=mine?166:120;
 const vals=[...main.map(r=>r[1]),...(mine||[]).map(r=>r[1])],mx=Math.max(...vals),lo=Math.min(0,...vals),X=x=>(P+(W-2*P)*(x-lo)/((mx-lo)||1)).toFixed(1);
 const a=main[0],b=main[1];let g=`<line class="trk" x1="${P}" x2="${W-P}" y1="${ty}" y2="${ty}"/>`;
 if(b&&!e.tie)g+=`<path class="br" d="M${X(b[1])} ${ty-30}v6H${X(a[1])}v-6"/><text class="gtx" x="${((+X(a[1])+ +X(b[1]))/2).toFixed(1)}" y="${ty-36}" text-anchor="middle">${fill(t.gapS,{d:num((a[1]-b[1]).toFixed(2))})}</text>`;
 main.slice(2).forEach(r=>{g+=`<circle class="pk" data-p="${esc(r[0])}" cx="${X(r[1])}" cy="${ty}" r="5"/>`});
 if(b)g+=`<circle class="p2" data-p="${esc(b[0])}" cx="${X(b[1])}" cy="${ty}" r="8"/>`;
 g+=`<circle class="glow" cx="${X(a[1])}" cy="${ty}" r="22"/><circle class="p1" data-p="${esc(a[0])}" cx="${X(a[1])}" cy="${ty}" r="12"/>`;
 const lab=(x,txt,cls,y)=>{const px=+x,anc=px>W*.72?'end':px<W*.28?'start':'middle';return `<text class="${cls}" x="${px}" y="${y}" text-anchor="${anc}">${txt}</text>`};
 g+=lab(X(a[1]),esc(a[0]),'n1',ty+36);if(b&&W>=600&&Math.abs(X(a[1])-X(b[1]))>170)g+=lab(X(b[1]),esc(b[0]),'n2',ty+34);
 if(mine){g+=`<line class="trk y" x1="${P}" x2="${W-P}" y1="${yy}" y2="${yy}"/>`;mine.forEach((r,i)=>{g+=`<circle class="py" cx="${X(r[1])}" cy="${yy}" r="${i===0?9:5}"/>`});
  if(mine[1])g+=`<text class="gtx c" x="${W/2}" y="${yy+30}" text-anchor="middle">${fill(t.yrsS,{d:num((mine[0][1]-mine[1][1]).toFixed(2))})}</text>`}
 return `<svg class="rail" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t.railA)}">${g}</svg>`}
function verdictHTML(e,main,mine){const t=T[lang],a=main[0],b=main[1];
 if(!mine)return '';
 const m0=mine[0],m1=mine[1],yg=m1?m0[1]-m1[1]:0,mg=b?a[1]-b[1]:0,mr=main.findIndex(r=>r[0]===m0[0]);let st,cl,s;
 if(yg<0.1){st=t.sLevel;cl='och';s=fill(t.vLevel,{a:esc(m0[0]),b:esc(m1?m1[0]:'')})}
 else if(m0[0]!==a[0]){st=t.sFall;cl='ver';s=fill(t.vFall,{a:esc(m0[0]),d:num(yg.toFixed(2)),b:esc(m1[0]),r:mr<0?'>10':mr+1})}
 else if(yg<mg*0.8){st=t.sShrink;cl='cy';s=fill(t.vShrink,{a:esc(m0[0]),d:num(yg.toFixed(2)),b:esc(m1[0])})}
 else{st=t.sHold;cl='cy';s=fill(t.vHold,{a:esc(m0[0]),d:num(yg.toFixed(2)),b:esc(m1[0])})}
 return `<div class="verdict"><span class="vs ${cl}">${st}</span><p class="c">${s}</p></div>`}
function consoleHTML(e,ctx){const t=T[lang],x=sportOf(e),S=bst(e),def=isDef(e),main=e.top.slice(0,10),mine=def?null:calc(e,S);
 const yr={};if(mine)mine.forEach(([p],i)=>yr[p]=i+1);const a=main[0],b=main[1];
 const who=e.tie?tnames(e,' <span class="eq">=</span> '):esc(a[0]);
 const tl_=e.top.slice(0,1+(e.tn||1)).map(r=>esc(r[0])),lead=e.tie?fill(t.vTieN,{a:tl_.slice(0,-1).join(', ')+(lang==='de'?' und ':' and ')+tl_[tl_.length-1]}):fill(t.leadL,{x:num(a[1].toFixed(2)),d:num((a[1]-b[1]).toFixed(2)),b:esc(b[0])});
 const head=`<div class="con-h"><p class="fl">${esc(ctx==='hero'?flab(x,e):lab(e))}</p><h2><button class="an" data-a="${esc(a[0])}">${who}</button></h2><p class="lead">${lead}</p><span class="throne">${throne(e)}</span></div>`;
 const pill=(k,val,l,on)=>`<button class="k" data-bk="${esc(e.f)}" data-k="${k}" data-val="${val}" aria-pressed="${on}">${l}</button>`;
 const can=!!e.w||e.v.length>1,sw=`${can?`<div class="bld"><h3>${t.bldH}</h3><p class="bldT">${t.bldT}</p>`:''}<div class="sw"><div class="acts">${variants(e).length>1?`<button class="hard" data-hard="${esc(e.f)}">${t.hard}</button>`:''}${mine?`<button class="reset" data-reset="${esc(e.f)}">${t.reset}</button>`:''}<span class="cp" aria-live="polite"></span></div>
  ${e.v.length>1?`<div class="swr"><span>${t.bkL}</span>${e.v.map((V,i)=>`<label><input type="checkbox" data-bk="${esc(e.f)}" data-k="v" data-val="${i}"${S.v[i]?' checked':''}> ${esc(V.t[L()])}</label>`).join('')}</div>`:''}
  ${e.w?`<div class="wq"><span>${t.wQ}</span>${['D','P','L','T'].map((k,i)=>{const sw=S.w.reduce((x,y)=>x+y,0)||1;return `<label class="wr"><b>${t['w'+k]}</b><em>${t['w'+k+'x']}</em><input type="range" min="0" max="100" step="5" value="${S.w[i]}" data-bk="${esc(e.f)}" data-k="w" data-val="${i}" aria-label="${t['w'+k]}"><output>${Math.round(100*S.w[i]/sw)} %</output></label>`}).join('')}</div>`:`<p class="nw">${e.v.length>1?t.noW:t.noW1}</p>`}</div>${can?'</div>':''}${shareBar('f:'+e.f)}`;
 const rows=[...main];if(mine)mine.forEach(([p])=>{if(!rows.some(r=>r[0]===p))rows.push([p,null])});
 const tl=`<details class="tt"${ctx==='sport'?' open':''}><summary>${t.top10}</summary>${e.rl?`<p class="role">${esc(e.rl[L()])}${e.gp?' · '+t.gapL+': '+esc(e.gp[L()]):''}</p>`:''}<ol class="tl">${rows.map(([p,v],i)=>`<li><span class="n">${v==null?'':i+1}</span><span class="nm"><button class="an" data-a="${esc(p)}">${esc(p)}</button></span><span class="x">${v==null?'–':num(v.toFixed(2))}</span><span class="ur">${mine?(yr[p]||'–'):''}</span></li>`).join('')}</ol></details>`;
 return `<section class="con" data-m="${esc(e.f)}" data-ctx="${ctx}">${head}${verdictHTML(e,main,mine)}${railSVG(e,main,mine)}<p class="stamp">${t.stamp}</p>${sw}${tl}${ctx==='hero'?`<a class="go" href="#s=${encodeURIComponent(x.g)}">${fill(t.goS,{s:esc(L()?x.gd:x.g)})}</a>`:''}</section>`}
// ---------- needle motion: 420 ms, the only animation
function slide(box,old){if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;const ls=[...box.querySelectorAll('circle[data-p]')].map(l=>[l,old[l.dataset.p],+l.getAttribute('cx')]).filter(x=>x[1]!=null&&x[1]!==x[2]);if(!ls.length)return;
 const t0=performance.now(),ease=k=>1-Math.pow(1-k,4);(function f(n){const k=Math.min(1,(n-t0)/420),q=ease(k);ls.forEach(([l,a,b])=>{l.setAttribute('cx',(a+(b-a)*q).toFixed(1))});if(k<1)requestAnimationFrame(f)})(t0)}
function reMeasure(f){const e=fieldOf(f),box=document.querySelector(`.con[data-m="${CSS.escape(f)}"]`);if(!box)return;const old={};box.querySelectorAll('circle[data-p]').forEach(l=>old[l.dataset.p]=+l.getAttribute('cx'));
 const open=box.querySelector('details.tt')?.open;const ctx=box.dataset.ctx;box.outerHTML=consoleHTML(e,ctx);const nb=document.querySelector(`.con[data-m="${CSS.escape(f)}"]`);if(open)nb.querySelector('details.tt').open=true;slide(nb,old);if(ctx==='hero')benchURL()}
function bkSet(el){const f=el.dataset.bk,e=fieldOf(f),S=bst(e),k=el.dataset.k,v=el.dataset.val;
 if(k==='v'){S.v[+v]=el.checked;if(!S.v.some(x=>x))S.v[+v]=true}
 if(k==='w'){S.w[+v]=+el.value;if(S.w.every(x=>!x))S.w[+v]=5}
 reMeasure(f);if(k==='w'){const n=document.querySelector(`.con[data-m="${CSS.escape(f)}"] input[data-k="w"][data-val="${v}"]`);if(n)n.focus()}}
function hardSet(el){const f=el.dataset.hard,e=fieldOf(f);BS[f]=JSON.parse(JSON.stringify(hardest(e)));reMeasure(f)}
function share(el){const t=T[lang],f=el.dataset.share,e=fieldOf(f),x=sportOf(e),r=calc(e,bst(e));benchURL(f);
 const txt=fill(t.shareT,{f:flab(x,e),a:r[0][0],d:num((r[0][1]-(r[1]?r[1][1]:0)).toFixed(2)),b:r[1]?r[1][0]:''}),url=location.href,cp=el.parentNode.querySelector('.cp');
 const copy=()=>{const done=()=>{if(cp)cp.textContent=t.copied};try{navigator.clipboard.writeText(txt+' '+url).then(done,()=>{if(cp)cp.textContent=url})}catch(z){if(cp)cp.textContent=url}};
 if(navigator.share){navigator.share({title:'AllTimePeak.com',text:txt,url}).catch(z=>{if(z&&z.name!=='AbortError')copy()})}else copy()}
// state in the address: #r=<field>~<lists>~<n>~<c>
function benchURL(f){const own=!!f;f=f||HERO;const e=fieldOf(f);if(!e)return;if(!own&&/^#s=/.test(location.hash))return;const S=bst(e);
 const h=isDef(e)?'':'#r='+encodeURIComponent(f)+'~'+S.v.map(x=>+x).join('')+'~'+S.w.join('.');
 if(h||!own)history.replaceState(null,'',location.pathname+location.search+h)}
function benchFromURL(){const m=location.hash.match(/^#r=(.+)$/);if(!m)return;const [f,v,n,c]=decodeURIComponent(m[1]).split('~'),e=DATA.flatMap(x=>x.fields).find(x=>x.f===f&&x.v);if(!e)return;
 HERO=f;const S=DEFS(e);if(v&&v.length===e.v.length&&/1/.test(v))S.v=[...v].map(x=>x==='1');
 const ww=(n||'').split('.').map(Number);if(e.w&&ww.length===4&&ww.every(x=>x>=0&&x<=100)&&ww.some(x=>x>0))S.w=ww;BS[f]=S}
// ---------- home
// gold coin per sport (Gemini, 10.12.2026), assets/sport-icons -> site/img/sport
const icoS=(g,c,w)=>`<img class="${c}" src="/img/sport/${g.toLowerCase().replace(/[^a-z0-9]+/g,'-')}.webp" alt="" width="${w}" height="${w}" loading="lazy">`;
function boardHTML(){const t=T[lang],S=[...DATA].sort((a,b)=>(a.fields.every(e=>e.st!=='ok'))-(b.fields.every(e=>e.st!=='ok'))||(L()?a.gd:a.g).localeCompare(L()?b.gd:b.g,lang));
 return `<section class="board"><h2>${t.idx}</h2>${S.map(s=>{const ok=s.fields.filter(e=>e.st==='ok'),gaps=s.fields.length-ok.length;
  const who=ok.length?ok.map(e=>e.tie?tnames(e,' = '):esc(e.top[0][0])).join(' · '):`<span class="seal">${t.sealed}</span>`;
  return `<button class="brow${ok.length?'':' off'}" data-s="${esc(s.g)}"><b>${icoS(s.g,'ico',30)}${esc(L()?s.gd:s.g)}</b><span>${who}</span><em>${s.fields.length===1?t.fcnt1:fill(t.fcnt,{n:s.fields.length})}${gaps&&ok.length?' · '+fill(t.gcnt,{n:gaps}):''}</em></button>`}).join('')}</section>`}
function sourcesHTML(){const t=T[lang];return `<details class="dr"><summary>${t.src}</summary><div class="in"><p>${t.srcT}</p><ul class="src">${SRC.map(x=>{const lic=typeof x[2]==='string'?x[2]:x[2][lang];return `<li><b>${x[1]?`<a href="${x[1]}" rel="noopener">${typeof x[0]==='string'?x[0]:x[0][lang]}</a>`:(typeof x[0]==='string'?x[0]:x[0][lang])}</b> · ${x[3]?`<a href="${x[3]}" rel="noopener">${lic}</a>`:lic}<br><span>${x[4][lang]}</span></li>`}).join('')}</ul><p>${t.own2}</p><p class="hdb">${lang==='de'?'Hinweis im Wortlaut der Lizenz: ':''}${HDB}</p><p>${t.ind}</p></div></details>`}
function drawersHTML(){const t=T[lang];return `<details class="dr"><summary>${t.how}</summary><div class="in"><ul>${t.howL.map(x=>`<li>${x}</li>`).join('')}</ul></div></details>
 <details class="dr"><summary>${t.not}</summary><div class="in"><p><b>${t.do}:</b> ${t.doT}</p><p><b>${t.dont}:</b> ${t.dontT}</p><p class="crit">${t.crit}</p><p>${t.critT}</p><ul>${t.notL.map(x=>`<li>${x}</li>`).join('')}</ul></div></details>`}
// drawn photo-finish band instead of a photo (Steve 09.12.: the ibex only on the start page, the areas cleaner)
function finishSVG(){const W=900,H=96,y=58,xs=[40,82,110,146,180,214,252,290,330,372,410];
 return `<svg class="finish" viewBox="0 0 ${W} ${H}" aria-hidden="true"><line x1="20" x2="${W-20}" y1="${y}" y2="${y}" class="t"/>${xs.map(x=>`<circle cx="${x}" cy="${y}" r="6" class="d"/>`).join('')}<path d="M410 ${y-30}v7H${W-110}v-7" class="b"/><circle cx="${W-110}" cy="${y}" r="28" class="gl"/><circle cx="${W-110}" cy="${y}" r="15" class="p"/></svg>`}
// no field is put first: the page opens with all sports, side by side (Steve 09.12.: picking some is not fair)
function homeHTML(){const t=T[lang],F=FIELDS(),nk=F.filter(([x,e])=>e.st==='ok').length;
 return `<section class="intro pic"><p class="kick">SPORT · ${fill(t.fcnt,{n:F.length})}</p><h1>${t.h1}</h1><p class="pl">${t.pl}</p><p class="dare">${t.dare}</p><div class="scene"></div>
</section>
 <div class="sec-h" id="alle"><h2>${t.idx}</h2><p>${t.idxT}</p></div>${boardHTML()}${shareBar('p')}
 <p class="cnt">${fill(t.cnt,{a:F.length,b:nk,d:F.length-nk})} ${t.model}</p>${drawersHTML()}`}
// ---------- sport page
function tableHTML(l){const de=lang==='de',c=l.c,isn=j=>l.r.slice(0,20).every(r=>r[j]===''||!isNaN(+r[j]));
 return `<div class="tw"><table><thead><tr>${c.map(h=>`<th>${esc(atpFeld(h,null,de))}</th>`).join('')}</tr></thead><tbody>${l.r.map(r=>`<tr>${r.map((v,j)=>`<td${isn(j)?' class="num"':''}>${esc(isn(j)&&de?String(v).replace('.',','):v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`}
function sportHTML(s){const t=T[lang],cur=s.fields.find(e=>e.f===SEL[s.g])||s.fields.find(e=>e.st==='ok')||s.fields[0];
 const tabs=s.fields.length>1?`<div class="roles">${s.fields.map(e=>`<button class="rt${e.st==='ok'?'':' gapt'}" data-role="${esc(e.f)}" aria-pressed="${e===cur}"><b>${esc(lab(e))}</b><span>${e.st==='ok'?(e.tie?tnames(e,' = '):esc(e.top[0][0])):t.gap}</span></button>`).join('')}</div>`:'';
 const rb=(s.has.length||s.miss.length)?`<p class="reach">${s.has.length?`<b>${t.has}:</b> ${s.has.map(m=>esc(m[L()])).join(' · ')}<br>`:''}${s.miss.length?`<b>${t.miss}:</b> ${s.miss.map(m=>esc(m[L()])).join(' · ')}`:''}</p>`:'';
 const body=cur.st==='ok'&&cur.v?consoleHTML(cur,'sport'):`<div class="gapfile"><span class="seal">${t.sealed}</span><h2>${esc(lab(cur))}</h2><p>${esc((cur.why||['',''])[L()])}</p><p>${t.gapP}</p></div>`;
 return `<p class="back"><a href="#">${t.back}</a></p>${icoS(s.g,'sico',80)}<h1 class="sh">${esc(L()?s.gd:s.g)}</h1><p class="nc">${t.nc}</p>${rb}${tabs}${body}
 <section class="lsec"><h2>${t.lists}</h2>${s.lists.map((l,i)=>`<details class="ls" data-i="${i}"><summary>${esc(l.t[L()])}</summary><p>${esc(l.n[L()])}</p><div class="tb-slot"></div></details>`).join('')}</section>`}
// ---------- all fields panel
function panelHTML(){const t=T[lang];return `<div class="wrap"><button class="tb pclose" data-pclose="1">${t.card.close}</button><h2>${fill(t.allF,{n:FIELDS().length})}</h2><div class="pgrid">${FIELDS().map(([x,e])=>`<button class="pf${e.st==='ok'?'':' off'}" data-go="${esc(x.g)}" data-gf="${esc(e.f)}"><b>${esc(flab(x,e))}</b><span>${e.st==='ok'?esc(e.top[0][0]):t.gap}</span></button>`).join('')}</div></div>`}
// ---------- cards and duels (same field only)
function varX(e,p){return (e.v||[]).map(V=>{const a=[];for(const n of [10,20])for(const c of [2,3,4]){const o=fx(V.d,n,c);if(p in o)a.push(o[p])}return a.length?a.reduce((x,y)=>x+y,0)/a.length:null})}
const ATP_FELD={"wins": ["Siege", "Wins"], "ap_mvp": ["AP-MVP", "AP MVP"], "championships_as_starter": ["Meistertitel als Starter", "Championships as starter"], "olympic_gold": ["Olympia-Gold", "Olympic gold"], "world_gold": ["WM-Gold", "World gold"], "gold": ["Gold", "Gold"], "medals": ["Medaillen", "Medals"], "HR": ["Home Runs", "Home runs"], "W": ["Siege", "Wins"], "mvp": ["MVP", "MVP"], "champion_years": ["Jahre als Weltmeister", "Years as world champion"], "peak_rating": ["höchste Wertungszahl", "Peak rating"], "peak_elo": ["höchste Elo", "Peak Elo"], "tests": ["Tests", "Tests"], "runs": ["Runs", "Runs"], "average": ["Durchschnitt", "Average"], "average_era": ["Schnitt gegen Zeitgenossen", "Average vs. contemporaries"], "grand_tours": ["Grand Tours", "Grand Tours"], "monuments": ["Monumente", "Monuments"], "world_championships": ["WM-Titel", "World titles"], "ballon_dor": ["Ballon d'Or", "Ballon d'Or"], "league_titles": ["Meistertitel", "League titles"], "goals": ["Tore", "Goals"], "assists": ["Vorlagen", "Assists"], "titles": ["Titel", "Titles"], "slams": ["Grand Slams", "Grand Slams"], "hart": ["Hart Trophy", "Hart Trophy"], "norris": ["Norris Trophy", "Norris Trophy"], "vezina": ["Vezina Trophy", "Vezina Trophy"], "stanley_cups": ["Stanley Cups", "Stanley Cups"], "olympic": ["Olympiasiege", "Olympic titles"], "world": ["WM-Titel", "World titles"], "world_player_of_the_year": ["Welthandballer", "World Player of the Year"], "tournament_mvp": ["bester Turnierspieler", "Tournament MVP"], "title_bouts": ["Titelkämpfe (gewonnen/gesamt)", "Title bouts (won/total)"], "classes": ["Gewichtsklassen", "Weight classes"], "m": ["Major-Siege", "Major wins"], "y": ["Turniersiege (Yūshō)", "Tournament wins (yūshō)"], "p": ["PDC-WM-Titel", "PDC world titles"], "b": ["BDO-WM-Titel bis 1993", "BDO world titles to 1993"], "s": ["BDO/WDF-WM-Titel ab 1994", "BDO/WDF world titles from 1994"], "w": ["WM-Titel", "World titles"], "o": ["Olympiasiege", "Olympic titles"], "u": ["UFC-Titelkämpfe gewonnen", "UFC title fights won"]},ATP_FELD_SPORT={"MMA": {"o": ["Titelkämpfe gewonnen (andere Ligen)", "Title fights won (other promotions)"]}};
function atpFeld(k,s,de){const f=(s===null&&k.length<2)?null:(((ATP_FELD_SPORT[s]||{})[k])||ATP_FELD[k]);
 if(de)return COLS_DE[k]||(f&&f[0])||k;if(f)return f[1];return k.includes('_')?k.replace(/_/g,' ').replace(/^[a-z]/,c=>c.toUpperCase()):k}
function cardHTML(p,q){const C=CARDS[p],t=T[lang],ct=t.card,e=fieldOf(C.f),de=L();
 const fa=(C.fa||[]).map(([k,v])=>`<div><b>${esc(de&&!isNaN(+v)?String(v).replace('.',','):v)}</b><span>${esc(atpFeld(k,C.s,de))}</span></div>`).join('');
 let duel='';const opts=e.top.filter(r=>r[0]!==p).map(r=>`<option${r[0]===q?' selected':''}>${esc(r[0])}</option>`).join('');
 if(q&&CARDS[q]){const D=CARDS[q],xa=varX(e,p),xb=varX(e,q),row=(l,a,b,hi)=>`<span class="${hi&&a!=null&&b!=null&&a>b?'w':''}">${a==null?'–':esc(typeof a==='number'?num(a.toFixed(2)):a)}</span><span class="c">${esc(l)}</span><span class="r ${hi&&a!=null&&b!=null&&b>a?'w':''}">${b==null?'–':esc(typeof b==='number'?num(b.toFixed(2)):b)}</span>`;
  duel=`<div class="duel">${row('',p,q,false)}${row(ct.lead,C.x,D.x,true)}${row(ct.rank,String(C.rk),String(D.rk),false)}${e.v.map((V,i)=>row(V.t[L()],xa[i],xb[i],true)).join('')}${row(ct.years,C.yr||'–',D.yr||'–',false)}</div>`}
 return `<div class="card" role="dialog" aria-modal="true" aria-label="${esc(p)}"><button class="tb x" data-close="1">${ct.close}</button>
 <h2>${esc(p)}</h2><p class="sub">${esc(de?DATA.find(x=>x.g===C.s).gd:C.s)} · ${esc(C.fl[de]||(de?'Gesamt':'Overall'))}${C.yr?' · '+esc(C.yr):''}</p>
 <div class="kv"><div><b>${C.rk}</b><span>${ct.rank}</span></div><div><b>${num(C.x.toFixed(2))}</b><span>${ct.lead} (${ct.inf})</span></div>${fa}</div>
 ${C.r[de]?`<h4>${ct.rec}</h4><p>${esc(C.r[de])}</p>`:''}${C.m[de]?`<h4>${ct.nm}</h4><p>${esc(C.m[de])}</p>`:''}${C.rv&&C.rv.length?`<p class="rv">${ct.rv} ${C.rv.join(', ')}</p>`:''}
 ${C.ls.length?`<h4>${ct.lists}</h4><ul>${C.ls.map(([tt,r])=>`<li>${esc(tt[de])}: ${lang==='de'?'Platz':'place'} ${esc(r)}</li>`).join('')}</ul>`:''}
 <h4>${ct.duel}</h4><p><select id="dsel" data-p="${esc(p)}"><option value="">${ct.pick}</option>${opts}</select></p>${duel}</div>`}
function ovShow(){const m=location.hash.match(/^#(a|d)=(.+)$/);const ov=$('ov');if(!m){ov.hidden=true;ov.innerHTML='';return}
 const [p,q]=decodeURIComponent(m[2]).split('|');if(!CARDS[p]){ov.hidden=true;return}ov.innerHTML=cardHTML(p,q);ov.hidden=false;ov.querySelector('[data-close]').focus()}
// ---------- render and events
// name search (search_index.py): #s=<sport>&l=<list>&n=<name> unfolds that list and marks the row
function seekRow(sp){const h=new URLSearchParams(location.hash.slice(1)),i=h.get('l'),n=h.get('n');if(i==null||!n||!sp.lists[+i])return;
 const d=document.querySelector(`details.ls[data-i="${+i}"]`);if(!d)return;const slot=d.querySelector('.tb-slot');if(!slot.innerHTML)slot.innerHTML=tableHTML(sp.lists[+i]);d.open=true;
 const tr=[...slot.querySelectorAll('tbody tr')].find(r=>[...r.cells].some(c=>c.textContent===n));if(tr){tr.classList.add('hit');requestAnimationFrame(()=>tr.scrollIntoView({block:'center'}))}else d.scrollIntoView()}
function render(){benchFromURL();document.documentElement.lang=lang;$('aEco').textContent=lang==='de'?'Wirtschaft':'Economy';$('aHist').textContent=lang==='de'?'Geschichte':'History';$('aQ').textContent=lang==='de'?'Fragen':'Questions';$('aBk').textContent=lang==='de'?'Bücher':'Books';$('aGm').textContent=lang==='de'?'Videospiele':'Video games';document.documentElement.dataset.theme=theme;$('th').textContent=theme==='dark'?'☀':'☾';$('th').setAttribute('aria-label',lang==='de'?(theme==='dark'?'Helle Ansicht':'Dunkle Ansicht'):(theme==='dark'?'Light view':'Dark view'));const t=T[lang];
 document.querySelectorAll('[data-l]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));$('allf').textContent=fill(t.allB,{n:FIELDS().length});
 const m=location.hash.match(/^#s=([^&]+)/),cm=decodeURIComponent(location.hash).match(/^#(?:a|d)=([^|]+)/),cn=cm&&CARDS[cm[1]],s=(m&&DATA.find(x=>x.g===decodeURIComponent(m[1])))||(cn&&DATA.find(x=>x.g===cn.s));
 if(cn&&s&&!SEL[s.g])SEL[s.g]=cn.f;
 let sp=s;if(!sp&&/^#r=/.test(location.hash)&&fieldOf(HERO)){sp=sportOf(fieldOf(HERO));SEL[sp.g]=HERO}
 $('m').innerHTML=sp?sportHTML(sp):homeHTML();$('ft').innerHTML=sourcesHTML()+'<p>'+esc(MODEL[L()]+' '+t.model)+` · <a href="/${lang==='de'?'impressum':'en/legal'}">${t.imp}</a> · <a href="/${lang==='de'?'datenschutz':'en/privacy'}">${t.dsg}</a></p><p><a href="https://dreierlabs.com" rel="noopener">A Dreier Labs™ project</a></p>`;
 if(sp)document.querySelectorAll('details.ls').forEach(d=>d.addEventListener('toggle',()=>{const slot=d.querySelector('.tb-slot');if(d.open&&!slot.innerHTML)slot.innerHTML=tableHTML(s.lists[+d.dataset.i])}));
 if(sp)seekRow(sp);
 if(!$('pn').hidden)$('pn').innerHTML=panelHTML();
 document.title=(sp?(L()?sp.gd:sp.g)+' – ':'')+'AllTimePeak.com';ovShow()}
document.addEventListener('input',e=>{const r=e.target;if(r.dataset&&r.dataset.k==='w'){const box=r.closest('.wq'),ins=[...box.querySelectorAll('input')],sw=ins.reduce((x,i)=>x+ +i.value,0)||1;ins.forEach(i=>i.nextElementSibling.textContent=Math.round(100*i.value/sw)+' %')}});
document.addEventListener('change',e=>{if(e.target.dataset.bk){bkSet(e.target);return}if(e.target.id==='dsel'){const p=e.target.dataset.p,q=e.target.value;location.hash=(q?'d=':'a=')+encodeURIComponent(q?p+'|'+q:p)}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(!$('ov').hidden)history.back();else if(!$('pn').hidden){$('pn').hidden=true}}});
document.addEventListener('click',e=>{const T_=e.target;const jp=T_.closest('[data-jump]');if(jp){e.preventDefault();const el=$(jp.dataset.jump);if(el)el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});return}
 const bk=T_.closest('button[data-bk]');if(bk){bkSet(bk);return}
 const hd=T_.closest('[data-hard]');if(hd){hardSet(hd);return}
 const sh=T_.closest('[data-share]');if(sh){share(sh);return}
 const rs=T_.closest('[data-reset]');if(rs){delete BS[rs.dataset.reset];reMeasure(rs.dataset.reset);return}
 const ro=T_.closest('[data-role]');if(ro){const x=sportOf(fieldOf(ro.dataset.role));SEL[x.g]=ro.dataset.role;$('m').innerHTML=sportHTML(x);document.querySelectorAll('details.ls').forEach(d=>d.addEventListener('toggle',()=>{const slot=d.querySelector('.tb-slot');if(d.open&&!slot.innerHTML)slot.innerHTML=tableHTML(x.lists[+d.dataset.i])}));return}
 if(T_.closest('#allf')){const p=$('pn');p.innerHTML=panelHTML();p.hidden=false;p.querySelector('button').focus();return}
 if(T_.closest('[data-pclose]')){$('pn').hidden=true;return}
 const pf=T_.closest('[data-go]');if(pf){SEL[pf.dataset.go]=pf.dataset.gf;$('pn').hidden=true;location.hash='s='+encodeURIComponent(pf.dataset.go);scrollTo(0,0);return}
 if(T_.closest('[data-close]')||T_.id==='ov'){const C=CARDS[(decodeURIComponent(location.hash).match(/^#(?:a|d)=([^|]+)/)||[,''])[1]];location.hash=C?'s='+encodeURIComponent(C.s):'';return}
 const an=T_.closest('.an');if(an){location.hash='a='+encodeURIComponent(an.dataset.a);return}
 const b=T_.closest('[data-s]');if(b){location.hash='s='+encodeURIComponent(b.dataset.s);scrollTo(0,0);return}
 if(T_.closest('#th')){theme=theme==='dark'?'light':'dark';try{localStorage.setItem('atp-theme',theme)}catch(x){}render();return}
 const l=T_.closest('[data-l]');if(l){lang=l.dataset.l;try{localStorage.setItem('atp-lang',lang)}catch(x){}render();return}});
addEventListener('scroll',()=>{document.querySelector('header').classList.toggle('solid',scrollY>innerHeight*.6||!document.querySelector('.hero'))},{passive:true});addEventListener('hashchange',render);let RZ=0,LW=innerWidth;addEventListener('resize',()=>{clearTimeout(RZ);RZ=setTimeout(()=>{if(Math.abs(innerWidth-LW)>40){LW=innerWidth;document.querySelectorAll('.con[data-m]').forEach(c=>reMeasure(c.dataset.m))}},200)});render();
</script></body></html>
"""

if __name__ == "__main__":
    main()
