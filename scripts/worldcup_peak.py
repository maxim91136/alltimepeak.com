"""World Cup peak by position (RULES v1.81 point 4): four lists (goalkeepers, defenders, midfielders, forwards), not in the index.
Data: data/raw/football/worldcup (openfootball CC0: matches, line-ups, squads; martj42 CC0: internationals for Elo; jfjelstul CC BY-SA: check of positions).
Usage: python3 scripts/worldcup_peak.py -> results/worldcup_peak_{gk,df,mf,fw}_v1.csv, results/worldcup_peak_check_v1.txt"""
import csv, glob, gzip, json, math, os, re, unicodedata
from collections import defaultdict
from statistics import mean, pstdev

D = "data/raw/football/worldcup"
POS = ("GK", "DF", "MF", "FW")
NAME = {"GK": "goalkeepers", "DF": "defenders", "MF": "midfielders", "FW": "forwards"}
MINUTES, REF_N = 270, 13


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = s.replace("oe", "o").replace("ue", "u").replace("ae", "a").replace("ss", "s")
    return frozenset(t for t in re.split(r"[^a-z]+", s) if len(t) > 1)


def minute(m):
    m = str(m).strip().rstrip("'")
    if "+" in m:
        a, b = m.split("+", 1)
        return int(a) + 0.5 if int(a) in (45,) else float(int(a))   # stoppage time counts at the end of its half
    return float(m)


# ---------- Elo (World Football Elo formula) from all internationals ----------
TEAM_ALIAS = {"West Germany": "Germany", "FR Germany": "Germany", "Germany FR": "Germany", "Soviet Union": "Russia", "USSR": "Russia", "CIS": "Russia",
              "Czechoslovakia": "Czech Republic", "Yugoslavia": "Serbia", "FR Yugoslavia": "Serbia", "Serbia and Montenegro": "Serbia",
              "Zaire": "DR Congo", "Dutch East Indies": "Indonesia", "Korea Republic": "South Korea", "Korea DPR": "North Korea",
              "IR Iran": "Iran", "Côte d'Ivoire": "Ivory Coast", "Cote d'Ivoire": "Ivory Coast", "USA": "United States", "China PR": "China",
              "Bosnia-Herzegovina": "Bosnia and Herzegovina", "Republic of Ireland": "Republic of Ireland", "Ireland": "Republic of Ireland",
              "Czechia": "Czech Republic", "Türkiye": "Turkey", "Cabo Verde": "Cape Verde", "Curacao": "Curaçao", "East Germany": "German DR"}
CONT = ("UEFA Euro", "Copa América", "African Cup of Nations", "AFC Asian Cup", "Gold Cup", "CONCACAF Championship", "Oceania Nations Cup",
        "CONMEBOL–UEFA Cup of Champions", "Confederations Cup")


def k_of(t):
    if t == "FIFA World Cup":
        return 60
    if "qualification" in t:
        return 40
    if t in CONT:
        return 50
    if t == "Friendly":
        return 20
    return 30


def team(n):
    return TEAM_ALIAS.get(n, n)


def elo_before():
    """(date, team) -> Elo before that day's match."""
    R = defaultdict(lambda: 1500.0)
    out = {}
    rows = list(csv.DictReader(gzip.open(f"{D}/martj42/results.csv.gz", "rt", encoding="utf-8")))
    rows.sort(key=lambda r: r["date"])
    for r in rows:
        if r["home_score"] in ("NA", "") or r["away_score"] in ("NA", ""):
            continue
        h, a = team(r["home_team"]), team(r["away_team"])
        out[(r["date"], h)], out[(r["date"], a)] = R[h], R[a]
        hs, as_ = int(r["home_score"]), int(r["away_score"])
        dr = R[h] - R[a] + (0 if r["neutral"] == "TRUE" else 100)
        we = 1 / (10 ** (-dr / 400) + 1)
        w = 1 if hs > as_ else 0.5 if hs == as_ else 0
        n = abs(hs - as_)
        g = 1 if n <= 1 else 1.5 if n == 2 else (11 + n) / 8
        d = k_of(r["tournament"]) * g * (w - we)
        R[h] += d; R[a] -= d
    return out, {(r["date"], team(r["home_team"]), team(r["away_team"])): r["neutral"] == "TRUE" or r["country"] in ("",) for r in rows}, rows


# ---------- squads: position and identity ----------
def squads(year):
    out = {}   # team -> list of (tokens, name, pos, dob)
    if year == 2026:
        for t in json.load(open(f"{D}/openfootball_json/2026/worldcup.squads.json", encoding="utf-8")):
            out[t["name"]] = [(norm(p["name"]), p["name"], p["pos"], p.get("date_of_birth", "")) for p in t["players"]]
        return out
    cur = None
    for line in open(f"{D}/openfootball_squads/{year}_squads.txt", encoding="utf-8"):
        m = re.match(r"==\s*(.+?)\s*(#.*)?$", line)
        if m and not line.startswith("= "):
            cur = m.group(1).strip(); out[cur] = []; continue
        m = re.match(r"\s*(\d+)?\s*,?\s*([^,]+?),\s*(GK|DF|MF|FW)\s*,?\s*(?:b\.\s*([\d/]+))?", line)
        if cur and m:
            out[cur].append((norm(m.group(2)), m.group(2).strip(), m.group(3), (m.group(4) or "").replace("/", "-")))
    return out


def match_player(tok, sq):
    best, bs = None, 0
    for p in sq:
        s = len(tok & p[0])
        if s > bs or (s == bs and best and len(p[0]) < len(best[0])):
            best, bs = p, s
    return best if bs >= min(len(tok), 1) and bs > 0 else None


# ---------- matches ----------
def matches(year):
    d = json.load(open(f"{D}/openfootball_json/{year}/worldcup-full.json", encoding="utf-8"))
    return d["matches"] if "matches" in d else [m for r in d["rounds"] for m in r["matches"]]


def main():
    elo, _, _ = elo_before()
    years = sorted(int(os.path.basename(p)) for p in glob.glob(f"{D}/openfootball_json/*") if os.path.basename(p).isdigit())
    games, unmatched, nolineup = [], defaultdict(int), 0
    for y in years:
        sq = squads(y)
        for m in matches(y):
            if not m.get("lineup") or len(m["lineup"]) < 2 or "score" not in m:
                nolineup += 1; continue
            sc = m["score"] if isinstance(m["score"], dict) else {"ft": m["score"]}
            length = 120 if "et" in sc else 90
            t1, t2 = m["team1"], m["team2"]
            e1, e2 = elo.get((m["date"], team(t1))), elo.get((m["date"], team(t2)))
            if e1 is None or e2 is None:
                unmatched[("elo", t1 if e1 is None else t2, m["date"])] += 1; continue
            side = []
            for i, (tn, lu) in enumerate(((t1, m["lineup"][0]), (t2, m["lineup"][1]))):
                on = {}
                for p in lu.get("starter", []):
                    on[p["name"]] = [0.0, float(length)]
                for s_ in lu.get("subs", []):
                    mi = minute(s_["minute"])
                    if s_.get("off") in on:
                        on[s_["off"]][1] = mi
                    on[s_["on"]] = [mi, float(length)]
                for b in (m.get("bookings") or [[], []])[i] if m.get("bookings") else []:
                    if b.get("type") in ("R", "YR", "Y2") and b["name"] in on:
                        on[b["name"]][1] = min(on[b["name"]][1], minute(b["minute"]))
                players = []
                sqt = sq.get(tn) or sq.get(next((k for k in sq if team(k) == team(tn)), ""), [])
                for n, (a, b_) in on.items():
                    p = match_player(norm(n), sqt)
                    if not p:
                        unmatched[(y, tn, n)] += 1; continue
                    players.append((p, a, b_))
                goals = []
                for g in m.get("goals%d" % (i + 1), []):
                    goals.append((minute(g["minute"]), g["name"], bool(g.get("penalty")), bool(g.get("owngoal"))))
                side.append((tn, players, goals))
            games.append((y, m["date"], length, e1, e2, side))
    # ---------- expected goals: one Poisson model, Elo slope shared, one level per World Cup ----------
    obs = []   # (year, x, goals)
    for y, dt, L, e1, e2, side in games:
        g1, g2 = len(side[0][2]), len(side[1][2])
        obs.append((y, (e1 - e2) / 400, g1)); obs.append((y, (e2 - e1) / 400, g2))
    lv = {y: math.log(max(0.3, mean(g for yy, _, g in obs if yy == y))) for y in years if any(o[0] == y for o in obs)}
    b = 0.0
    for _ in range(50):   # Newton steps on b, then levels
        gr = sum((g - math.exp(lv[y] + b * x)) * x for y, x, g in obs); he = sum(math.exp(lv[y] + b * x) * x * x for y, x, g in obs)
        b += gr / he
        for y in lv:
            o = [(x, g) for yy, x, g in obs if yy == y]
            lv[y] = math.log(sum(g for _, g in o) / sum(math.exp(b * x) for x, _ in o))
    xg = lambda y, d: math.exp(lv[y] + b * d)
    # ---------- per player and tournament ----------
    acc = defaultdict(lambda: defaultdict(float))
    info = {}
    for y, dt, L, e1, e2, side in games:
        x1, x2 = xg(y, (e1 - e2) / 400), xg(y, (e2 - e1) / 400)
        mean_x = math.exp(lv[y])
        for i in (0, 1):
            tn, players, goals = side[i]
            opp_goals = side[1 - i][2]
            xf, xa = (x1, x2) if i == 0 else (x2, x1)
            for (p, a, b_) in players:
                key = (p[0], p[3]) if p[3] else (p[0], team(tn))   # identity: name tokens and date of birth from the squad list
                info.setdefault(key, {"name": p[1], "team": team(tn), "pos": defaultdict(float)})
                mins = max(0.0, b_ - a)
                info[key]["pos"][p[2]] += mins
                A = acc[(key, y)]
                A["min"] += mins
                A["xga"] += xa * mins / L; A["xgf"] += xf * mins / L
                A["ga"] += sum(1 for (mi, *_r) in opp_goals if a <= mi <= b_)
                A["gf"] += sum(1 for (mi, *_r) in goals if a <= mi <= b_)
                A["own"] += sum((0.5 if pen else 1.0) * mean_x / xf for (mi, nm, pen, og) in goals if not og and norm(nm) and len(norm(nm) & p[0]) >= 1 and a <= mi <= b_)
    out = {}
    tcount = defaultdict(lambda: defaultdict(int))
    vals = defaultdict(dict)   # (pos, year) -> key -> rate
    for (key, y), A in acc.items():
        pos = max(info[key]["pos"], key=info[key]["pos"].get)
        if A["min"] < MINUTES:
            continue
        per = 90 / A["min"]
        if pos in ("GK", "DF"):
            r = (A["xga"] - A["ga"]) * per
        elif pos == "FW":
            r = A["own"] * per
        else:
            r = ((A["gf"] - A["xgf"]) - (A["ga"] - A["xga"])) * per
        vals[(pos, y)][key] = r
    best = defaultdict(list)
    gaps = []
    for (pos, y), v in vals.items():
        if len(v) < REF_N:
            gaps.append((pos, y, len(v))); continue
        s = sorted(v.values(), reverse=True)
        mu, sd = mean(s[3:13]), pstdev(s[:10])
        for k, r in v.items():
            best[k].append(((r - mu) / sd if sd else 0.0, y, r))
    rows = defaultdict(list)
    for k, ds in best.items():
        ds.sort(reverse=True)
        pos = max(info[k]["pos"], key=info[k]["pos"].get)
        rows[pos].append({"player": info[k]["name"], "team": info[k]["team"], "born": k[1] if re.match(r"\d{4}", k[1] or "") else "",
                          "best_d": round(ds[0][0], 3), "best_cup": ds[0][1], "second_d": round(ds[1][0], 3) if len(ds) > 1 else "",
                          "second_cup": ds[1][1] if len(ds) > 1 else "", "cups_counted": len(ds),
                          "cups": ";".join(str(y) for _, y, _ in sorted(ds, key=lambda t: t[1]))})
    for pos in POS:
        R = sorted(rows[pos], key=lambda r: -r["best_d"])
        for i, r in enumerate(R, 1):
            r["rank"] = i
        cols = ["rank", "player", "team", "born", "best_d", "best_cup", "second_d", "second_cup", "cups_counted", "cups"]
        with open(f"results/worldcup_peak_{pos.lower()}_v1.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); [w.writerow({c: r[c] for c in cols}) for r in R]
        print(NAME[pos], len(R), [(r["player"], r["team"], r["best_d"], r["best_cup"]) for r in R[:8]])
    with open("results/worldcup_peak_check_v1.txt", "w", encoding="utf-8") as fh:
        fh.write(f"matches used {len(games)}, without line-up {nolineup}; Elo slope b = {b:.3f} per 400 points\n")
        fh.write("tournament-position gaps (fewer than 13 with 270 minutes): " + "; ".join(f"{p} {y} ({n})" for p, y, n in sorted(gaps, key=lambda t: (t[1], t[0]))) + "\n")
        fh.write(f"names not found in the squad list: {len([k for k in unmatched if k[0] != 'elo'])}; Elo missing: {[k for k in unmatched if k[0] == 'elo'][:20]}\n")
        fh.write("unmatched names (first 60): " + "; ".join(f"{k[0]} {k[1]}: {k[2]}" for k in list(unmatched)[:60] if k[0] != "elo") + "\n")
    print(open("results/worldcup_peak_check_v1.txt").read()[:1500])


if __name__ == "__main__":
    main()
