"""All-Time Peak runs from open collections: NFL quarterbacks from 1950 (METRICS v2.33), Chessmetrics 1851–2004 (v2.34),
F1 source check against F1DB (v2.35). Usage: python3 scripts/open_runs.py [nfl|chess|f1]"""
import csv, io, os, re, sys, tarfile, unicodedata, zipfile
from statistics import mean
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
from alltimepeak import model as m


def ascii_(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


# ---------------------------------------------------------------- NFL
def nfl():
    Q = [r for r in rl.read_gz("data/raw/open/nfeloqb/qb_elos.csv.gz") if int(r["season"]) <= 2022]   # RULES v1.73: 538 data under CC BY 4.0 only to 2022
    starts, team_games = {}, {}
    for r in Q:
        y = int(r["season"])
        if r["game_type"] != "REG":
            continue
        for t, qb, v in ((r["team1"], r["qb1"], r["qb1_game_value"]), (r["team2"], r["qb2"], r["qb2_game_value"])):
            team_games[(t, y)] = team_games.get((t, y), 0) + 1
            if qb and v:
                e = starts.setdefault((qb, y), {})
                e.setdefault(t, []).append(float(v))
    vals = {}
    for (qb, y), by_t in starts.items():
        n = sum(len(v) for v in by_t.values())
        t = max(by_t, key=lambda k: len(by_t[k]))
        if n * 2 >= team_games[(t, y)]:
            vals.setdefault(y, {})[qb] = mean(x for v in by_t.values() for x in v)
    seasons = rl.season_ds(vals)
    # deciding games
    post = {}
    for r in Q:
        if r["game_type"] == "POST":
            post.setdefault(int(r["season"]), []).append(r)
    winners = {}
    for y, games in post.items():
        if 1960 <= y <= 1965:
            dec = [g for g in games if g["playoff"] == "c"]
        else:
            last = max(g["date"] for g in games)
            dec = [g for g in games if g["date"] == last and (y < 1966 or g["playoff"] in ("s", "w") or len(games) == 1)][-1:]
        winners[y] = [g["qb1"] if float(g["score1"]) > float(g["score2"]) else g["qb2"] for g in dec]
    SB = {1999: "Kurt Warner", 2000: "Trent Dilfer", 2001: "Tom Brady", 2002: "Brad Johnson", 2003: "Tom Brady", 2004: "Tom Brady",
          2005: "Ben Roethlisberger", 2006: "Peyton Manning", 2007: "Eli Manning", 2008: "Ben Roethlisberger", 2009: "Drew Brees",
          2010: "Aaron Rodgers", 2011: "Eli Manning", 2012: "Joe Flacco", 2013: "Russell Wilson", 2014: "Tom Brady", 2015: "Peyton Manning",
          2016: "Tom Brady", 2017: "Nick Foles", 2018: "Tom Brady", 2019: "Patrick Mahomes", 2020: "Tom Brady", 2021: "Matthew Stafford",
          2022: "Patrick Mahomes", 2023: "Patrick Mahomes", 2024: "Jalen Hurts"}
    diff = [(y, SB[y], winners.get(y)) for y in SB if winners.get(y) != [SB[y]]]
    print("Super Bowl starters 1999-2024 vs fixed list (v2.24): differences", diff)
    mvp = {}
    for l in open("data/raw/nfl/wikipedia_ap_mvp.txt", encoding="utf-8"):
        if not l.startswith("#"):
            y, n = l.strip().split(";")
            mvp.setdefault(int(y), set()).add(ascii_(n).replace(". ", ".").replace(" ", ""))
    k = lambda n: ascii_(n).replace(". ", ".").replace(" ", "")
    tit, extra = {}, {}
    for p, ss in seasons.items():
        ys = [y for y, _ in ss]
        a = sum(1 for y in ys if k(p) in mvp.get(y, ()))
        c = sum(1 for y in ys if p in winners.get(y, []))
        tit[p] = (a + 0.5 * c, len(ys)); extra[p] = {"ap_mvp": a, "championships_as_starter": c}
    rows = rl.score(seasons, tit, {p: p for p in seasons}, extra=extra)
    rl.write(rows, "results/nfl_qb_v3.csv")
    print("quarterbacks with 5+ eligible seasons:", sum(1 for s in seasons.values() if len(s) >= 5), "scored:", len(rows))
    rl.show(rows, 20, ("rank", "tier", "player", "seasons", "eligible_seasons", "ap_mvp", "championships_as_starter", "D", "P", "L", "T", "score", "rank_p5", "rank_p95"))


# ---------------------------------------------------------------- chess
CM_CHAMP = [("steinitz", 1886, 1893), ("lasker", 1894, 1920), ("capablanca", 1921, 1926), ("alekhine", 1927, 1934), ("euwe", 1935, 1936),
            ("alekhine", 1937, 1945), ("botvinnik", 1948, 1956), ("smyslov", 1957, 1957), ("botvinnik", 1958, 1959), ("tal", 1960, 1960),
            ("botvinnik", 1961, 1962), ("petrosian", 1963, 1968), ("spassky", 1969, 1971), ("fischer", 1972, 1974), ("karpov", 1975, 1984),
            ("kasparov", 1985, 1999), ("kramnik", 2000, 2004)]


def chess():
    champ = {y: n for n, a, b in CM_CHAMP for y in range(a, b + 1)}
    vals, full = {}, {}
    cm_key = lambda p: ascii_(p.split(",")[0]).strip() + "|" + ascii_(p.split(",")[1].strip()[:1] if "," in p else "")
    for f in ("ranking_chessplayers_1851_2000_yearly", "ranking_chessplayers_2001_2004"):
        for r in rl.read_gz(f"data/raw/open/chessmetrics/{f}.csv.gz", "latin-1"):
            if f.endswith("2004"):
                if not r["dateranking"].endswith("12"):
                    continue
                y = int(r["dateranking"][:4])
                parts = r["Player"].split()
                p = parts[-1] + ", " + " ".join(parts[:-1])          # "Garry Kasparov" -> "Kasparov, Garry"
            else:
                y, p = int(r["year"]), r["Player"]
                try:
                    p = p.encode("latin-1").decode("utf-8")       # the yearly file holds UTF-8 names read as Latin-1
                except UnicodeError:
                    pass
            p = full.get(cm_key(p), p)
            full.setdefault(cm_key(p), p)
            vals.setdefault(y, {})[p] = float(r["Rating"])
    seasons = rl.season_ds(vals)
    tit, extra, fields = {}, {}, {}
    for p, ss in seasons.items():
        last = ascii_(p.split(",")[0]).strip()
        ys = [y for y, _ in ss]
        wc = sum(1 for y in ys if champ.get(y) == last)
        tit[p] = (wc, len(ys))
        extra[p] = {"world_champion_years": wc, "peak_rating": max(vals[y][p] for y in ys)}
        fields[p] = [mean(sorted((v for q, v in vals[y].items() if q != p), reverse=True)[:10]) for y in ys]
    # E = own rating: use the S slot for rivals and add E through blocks
    keep = {p: s for p, s in seasons.items() if len(s) >= m.D_BEST}
    pop, ds_by, tt = {}, {}, {}
    for p, ss in keep.items():
        ds = [d for _, d in ss]
        el = [vals[y][p] for y, _ in ss]
        ds_by[p] = ds; tt[p] = tit[p]
        pop[p] = m.blocks(ds, *tit[p], el, fields[p])
    ref = m.relevant(ds_by)
    pop = {p: b for p, b in pop.items() if p in ref}
    sc = m.composite(pop, m.WEIGHTS, ref=ref); rk = m.ranks(sc)
    _, rank_ci = m.bootstrap({p: ds_by[p] for p in sc}, {p: tt[p] for p in sc}, weights=m.WEIGHTS, ref=ref,
                             elos={p: [vals[y][p] for y, _ in keep[p]] for p in sc}, fields={p: fields[p] for p in sc})
    wr = m.rank_range_over_weights(pop, m.WEIGHTS, ref=ref)
    tiers = m.tiers(rank_ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    rows = []
    for p in sorted(sc, key=lambda x: rk[x]):
        b, ss = pop[p], keep[p]
        best = max(ss, key=lambda x: x[1])
        rows.append({"rank": rk[p], "tier": tier_of[p], "player": p, "seasons": f"{ss[0][0]}–{ss[-1][0]}", "eligible_seasons": len(ss), **extra[p],
                     "best_d": round(best[1], 2), "best_d_season": best[0], "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3),
                     "E": round(b["E"]), "S": round(b["S"]), "score": round(sc[p], 3), "rank_p5": rank_ci[p][0], "rank_p95": rank_ci[p][1],
                     "rank_weights_best": wr[p][0], "rank_weights_worst": wr[p][1]})
    rl.write(rows, "results/chess_chessmetrics_v1.csv")
    print("players with 5+ years in the lists:", len(keep), "scored:", len(rows))
    rl.show(rows, 20, ("rank", "tier", "player", "seasons", "eligible_seasons", "world_champion_years", "peak_rating", "D", "P", "L", "T", "E", "S", "score", "rank_p5", "rank_p95"))


# ---------------------------------------------------------------- F1 source check
def f1():
    z = zipfile.ZipFile("data/raw/open/f1db/f1db-csv.zip")
    rd = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8")))
    print([n for n in z.namelist() if "standing" in n])
    st = rd("f1db-seasons-driver-standings.csv")
    drv = {r["id"]: r["name"] for r in rd("f1db-drivers.csv")}
    new = {}
    for r in st:
        if r["positionNumber"] and int(r["positionNumber"]) <= 10:
            new[(int(r["year"]), int(r["positionNumber"]))] = (ascii_(drv[r["driverId"]]), float(r["points"]))
    tf = tarfile.open("data/raw/jolpica/jolpica_1950_2026.tar.gz")
    old = {}
    import json
    for mbr in tf.getmembers():
        if "driverstandings" in mbr.name.lower() and mbr.isfile():
            d = json.load(tf.extractfile(mbr))
            for sl in d["MRData"]["StandingsTable"]["StandingsLists"]:
                for x in sl["DriverStandings"]:
                    if x.get("position") and int(x["position"]) <= 10:
                        old[(int(sl["season"]), int(x["position"]))] = (ascii_(x["Driver"]["givenName"] + " " + x["Driver"]["familyName"]), float(x["points"]))
    common = sorted(set(old) & set(new))
    diff = [(k, old[k], new[k]) for k in common if old[k][1] != new[k][1] or old[k][0].split()[-1] != new[k][0].split()[-1]]
    print("F1 top-ten standings compared:", len(common), "places in", len({k[0] for k in common}), "seasons; differences:", len(diff))
    for d in diff[:15]:
        print(" ", d)


if __name__ == "__main__":
    if sys.argv[1] not in ("olympics", "championships"):
        {"nfl": nfl, "chess": chess, "f1": f1}[sys.argv[1]]()


# ---------------------------------------------------------------- Olympic honours (v2.36)
def olympics():
    R = rl.read_gz("data/raw/open/olympics_wikipedia/results.csv.gz")
    for disc, out in (("Athletics", "athletics"), ("Swimming (Aquatics)", "swimming"), ("Artistic Gymnastics (Gymnastics)", "gymnastics")):
        acc = {}
        for r in R:
            if r["discipline"] != disc or r["type"] != "Summer" or r["team"] or not r["medal"] or not r["event"].endswith("(Olympic)"):
                continue                                  # v2.37: medals only; the source's place is not the final place
            e = acc.setdefault(r["athlete_id"], {"player": r["as"], "noc": r["noc"], "gender": "W" if "Women" in r["event"] else "M",
                                                 "games": set(), "gold": 0, "silver": 0, "bronze": 0})
            e["games"].add(int(float(r["year"])))
            if r["medal"]:
                e[r["medal"].lower()] += 1
        rows = sorted(acc.values(), key=lambda e: (-e["gold"], -e["silver"], -e["bronze"], e["player"]))  # name breaks ties: same order on every run
        res = []
        for i, e in enumerate(rows[:200]):
            res.append({"rank": i + 1, "player": e["player"], "noc": e["noc"], "gender": e["gender"],
                        "games": f"{min(e['games'])}–{max(e['games'])}", "editions_with_medal": len(e["games"]),
                        "gold": e["gold"], "silver": e["silver"], "bronze": e["bronze"], "medals": e["gold"] + e["silver"] + e["bronze"]})
        rl.write(res, f"results/olympic_{out}_v1.csv")
        print(out, len(acc), "athletes with an individual medal")
        rl.show(res, 10, ("rank", "player", "noc", "gender", "games", "gold", "silver", "bronze", "medals"))


if __name__ == "__main__" and sys.argv[1] == "olympics":
    olympics()


# ---------------------------------------------------------------- Olympics + World Championships (v2.39)
ALIAS_WC = {"valerie vili": "valerie adams", "aleksandr popov": "alexander popov", "michael gro": "michael gross",
            "tatjana smith": "tatjana schoenmaker"}   # data fix 2026-12-08 (plausibility check): Schoenmaker married, Olympic gold 2021 and 2024 under two names


def champ_key(n):
    n = re.sub(r"\s*\([^)]*\)", "", n)   # article suffixes such as "(gymnast)"
    t = re.sub(r"[^a-z \-]", "", ascii_(n)).split()
    k = (t[0] + " " + t[-1].split("-")[0]) if len(t) > 1 else " ".join(t)
    return ALIAS_WC.get(k, k)


def championships():
    wc = {}
    for l in open("data/raw/open/world_championships_golds.txt", encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        sp, g, n, a, b, c = l.strip().split("|")
        if n == "Wilson Boit Kipketer":
            continue
        e = wc.setdefault((sp, g, champ_key(n)), {"name": n, "wc_gold": 0, "wc_silver": 0, "wc_bronze": 0})
        e["wc_gold"] += int(a); e["wc_silver"] += int(b); e["wc_bronze"] += int(c)
        if len(n) > len(e["name"]):
            e["name"] = n
    # RULES v1.80: gymnastics World Championships 1950-2025, individual golds (silver and bronze not read)
    for l in open("data/raw/open/gymnastics_world_golds.txt", encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        g, n, a = l.strip().split("|")
        n = re.sub(r"\s*\[no article\]|\s*\([^)]*\)", "", n)
        e = wc.setdefault(("gymnastics", g, champ_key(n)), {"name": n, "wc_gold": 0, "wc_silver": 0, "wc_bronze": 0})
        e["wc_gold"] += int(a)
    for sp in ("athletics", "swimming", "gymnastics"):
        oly = {}
        for r in csv.DictReader(open(f"results/olympic_{sp}_v1.csv", encoding="utf-8")):
            k = (sp, r["gender"], champ_key(r["player"]))
            if k in oly:   # one athlete under two names (ALIAS_WC): add the medals, keep the longer name
                o = dict(oly[k])
                for m in ("gold", "silver", "bronze"):
                    o[m] = str(int(o[m]) + int(r[m]))
                r = o
            oly[k] = r
        keys = {k for k in set(oly) | set(wc) if k[0] == sp}
        rows = []
        for k in keys:
            o, w = oly.get(k), wc.get(k, {})
            og, osv, ob = (int(o["gold"]), int(o["silver"]), int(o["bronze"])) if o else (0, 0, 0)
            wg, ws, wb = w.get("wc_gold", 0), w.get("wc_silver", 0), w.get("wc_bronze", 0)
            rows.append({"player": (o["player"] if o and len(o["player"]) >= len(w.get("name", "")) else w.get("name") or o["player"]),
                         "noc": o["noc"] if o else "", "gender": k[1], "olympic_gold": og, "world_gold": wg,
                         "gold": og + wg, "silver": osv + ws, "bronze": ob + wb, "medals": og + osv + ob + wg + ws + wb})
        rows.sort(key=lambda r: (-r["gold"], -r["silver"], -r["bronze"], r["player"]))  # name breaks ties: same order on every run
        rows = rows[:300]
        for i, r in enumerate(rows):
            r["rank"] = i + 1
        rows = [{"rank": r["rank"], **{k: v for k, v in r.items() if k != "rank"}} for r in rows]
        rl.write(rows, f"results/championship_{sp}_v1.csv")
        print(sp)
        rl.show(rows, 12, ("rank", "player", "gender", "olympic_gold", "world_gold", "gold", "silver", "bronze"))


if __name__ == "__main__" and sys.argv[1] == "championships":
    championships()
