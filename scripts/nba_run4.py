"""All-Time Peak NBA helpers (databaseBasketball to 2009-10, FiveThirtyEight game file, series). RULES v1.81: the run 4 that took NBA.com season values from 2010-11 is removed; this file keeps only the open-data helpers used by nba_raptor_run.py."""
import os, sys, unicodedata
from statistics import mean, pstdev
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
import nba_run3 as r3
from alltimepeak import model as m

DB = "data/raw/open/databasebasketball/"
W = {"pts": .25, "ts": .15, "ast": .20, "reb": .15, "def": .25}
LAST_DB = 2009
MIN_SERIES = 3


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().replace(" III", "").replace(".", "").strip()


def z(vals):
    mu, sd = mean(vals), pstdev(vals)
    return [0.0 if sd == 0 else (v - mu) / sd for v in vals]


def load_db():
    pos = {r["ilkid"].strip().upper(): r["position"].strip() or "?" for r in rl.read_gz(DB + "players.csv.gz", "utf-8-sig")}
    rows = {}
    for r in rl.read_gz(DB + "player_regular_season.csv.gz", "utf-8-sig"):
        if r["leag"] != "N":
            continue
        k = (r["ilkid"].strip().upper(), int(r["year"]))
        e = rows.setdefault(k, {"teams": [], "tot": None, "name": r["firstname"].strip() + " " + r["lastname"].strip()})
        if r["team"] == "TOT":
            e["tot"] = r
        else:
            e["teams"].append(r)
    out = {}
    for k, e in rows.items():
        r = e["tot"] or (e["teams"][0] if len(e["teams"]) == 1 else None)
        if r is None:                                     # several team rows without a total: add them
            r = {c: sum(int(x[c] or 0) for x in e["teams"]) for c in ("gp", "pts", "reb", "asts", "stl", "blk", "fga", "fta")}
        out[k] = {"gp": int(r["gp"] or 0), "pts": int(r["pts"] or 0), "reb": int(r["reb"] or 0), "ast": int(r["asts"] or 0),
                  "stl": int(r["stl"] or 0), "blk": int(r["blk"] or 0), "fga": int(r["fga"] or 0), "fta": int(r["fta"] or 0),
                  "team": e["teams"][0]["team"] if len(e["teams"]) == 1 else None, "name": e["name"], "pos": pos.get(k[0], "?")}
    return out


def season_values(db):
    by_y = {}
    for (p, y), e in db.items():
        by_y.setdefault(y, {})[p] = e
    vals = {}
    for y, d in by_y.items():
        mx = max(e["gp"] for e in d.values())
        el = {p: e for p, e in d.items() if e["gp"] >= 0.6 * mx and e["fga"] + e["fta"] > 0}
        has = {"reb": sum(e["reb"] for e in el.values()) > 0, "def": sum(e["stl"] + e["blk"] for e in el.values()) > 0}
        comp = {p: {"pts": e["pts"] / e["gp"], "ts": e["pts"] / (2 * (e["fga"] + 0.44 * e["fta"])), "ast": e["ast"] / e["gp"],
                    "reb": e["reb"] / e["gp"], "def": (e["stl"] + e["blk"]) / e["gp"]} for p, e in el.items()}
        w = {k: v for k, v in W.items() if has.get(k, True)}
        tot = sum(w.values())
        vals[y] = {}
        for g in set(e["pos"] for e in el.values()):
            ps = [p for p in el if el[p]["pos"] == g]
            if len(ps) < 5:                               # tiny group: standardise against the whole season
                ps_ref = list(el)
            else:
                ps_ref = ps
            for k in w:
                mu, sd = mean(comp[p][k] for p in ps_ref), pstdev([comp[p][k] for p in ps_ref])
                for p in ps:
                    vals[y][p] = vals[y].get(p, 0) + (w[k] / tot) * (0 if sd == 0 else (comp[p][k] - mu) / sd)
    return vals


def elo_file():
    return [r for r in rl.read_gz("data/raw/open/fivethirtyeight/nbaallelo.csv.gz") if r["lg_id"] == "NBA"]


def series_538(E):
    """{year: [(winner_code, loser_code, loser regular-season win share)]}, champions {year: code}, records {year: {code: (w, l)}}."""
    rec, po, last = {}, {}, {}
    for r in E:
        y = int(r["year_id"])
        if r["is_playoffs"] == "0":
            w, l = rec.setdefault(y, {}).get(r["team_id"], (0, 0))
            rec[y][r["team_id"]] = (w + (r["game_result"] == "W"), l + (r["game_result"] == "L"))
        else:
            if r["game_result"] == "W":
                pair = tuple(sorted((r["team_id"], r["opp_id"])))
                po.setdefault(y, {}).setdefault(pair, {}).setdefault(r["team_id"], 0)
                po[y][pair][r["team_id"]] += 1
                last[y] = r["team_id"]
    ser = {}
    for y, pairs in po.items():
        for pair, wins in pairs.items():
            a, b = pair
            wa, wb = wins.get(a, 0), wins.get(b, 0)
            if wa == wb:
                continue
            w_, l_ = (a, b) if wa > wb else (b, a)
            rw, rl_ = rec[y].get(l_, (0, 0))
            if rw + rl_:
                ser.setdefault(y, []).append((w_, l_, rw / (rw + rl_)))
    return ser, last, rec


def link_codes(db, rec):
    """databaseBasketball team code -> FiveThirtyEight code per season, by the win-loss record."""
    ts = {}
    for r in rl.read_gz(DB + "team_season.csv.gz", "utf-8-sig"):
        if r["leag"] == "N":
            ts[(r["team"].strip(), int(r["year"]))] = (int(r["won"]), int(r["lost"]))
    link, open_ = {}, []
    for (t, y), wl in ts.items():
        c = [k for k, v in rec.get(y + 1, {}).items() if v == wl]
        if len(c) > 1:
            c = [k for k in c if k == t] or [k for k in c if k[0] == t[0]] or c
        if len(c) == 1:
            link[(t, y)] = c[0]
        else:
            open_.append((t, y, wl, c))
    return link, open_
