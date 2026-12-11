"""All-Time Peak football: club Elo algorithm (METRICS v2.28). RULES v1.82: the engsoccerdata input and its main() are removed; football_run5.py feeds run() with the schochastics results (ODC-By 1.0)."""
import csv, gzip
from statistics import mean

K, HFA, START = 20.0, 60.0, 1500.0
LEAGUES = ("ENG", "ESP", "ITA", "GER", "FRA", "POR", "NED")


def expected(ra, rb):
    return 1 / (1 + 10 ** ((rb - ra) / 400))


def run(rows):
    """rows: dicts sorted by date. Returns {(league, season): (mean, n, best club, best rating)} and final ratings."""
    members = {}                                   # (league, season) -> set of clubs
    for r in rows:
        if r["competition"] in LEAGUES:
            members.setdefault((r["competition"], int(r["season"])), set()).update((r["home"], r["visitor"]))
    elo, strength, last_open = {}, {}, {}

    def close(lg, s):
        vals = {c: elo[c] for c in members[(lg, s)] if c in elo}
        best = max(vals, key=vals.get)
        strength[(lg, s)] = (mean(vals.values()), len(vals), best.split(":", 1)[-1], vals[best])

    for r in rows:
        comp, s = r["competition"], int(r["season"])
        if comp in LEAGUES and last_open.get(comp) != s and (comp, s) not in strength:
            ps = last_open.get(comp)               # previous season of this league in the data (a missing season is skipped)
            if ps is not None:
                close(comp, ps)
            prev = members[(comp, ps)] if ps is not None else set()
            left = [elo[c] for c in prev - members[(comp, s)] if c in elo]
            base = mean(left) if left else START
            for c in members[(comp, s)]:
                if c not in prev:
                    elo[c] = base if prev else elo.get(c, START)
            last_open[comp] = s
        h, v = r["home"], r["visitor"]
        rh, rv = elo.setdefault(h, START), elo.setdefault(v, START)
        hg, vg = int(r["hgoal"]), int(r["vgoal"])
        sh = 1.0 if hg > vg else 0.5 if hg == vg else 0.0
        e = expected(rh + HFA, rv)
        elo[h] = rh + K * (sh - e); elo[v] = rv - K * (sh - e)
    for lg, s in last_open.items():
        close(lg, s)
    return strength, elo
