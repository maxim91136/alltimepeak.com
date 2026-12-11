"""All-Time Peak handball, men: honours list (METRICS v2.26). Usage: python3 scripts/handball_run.py -> results/handball_v1.csv
Data: data/seasons/handball_honours_v1.csv (competition, year, honour, player)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

SRC = "data/seasons/handball_honours_v1.csv"
FIRST = 2004
WEIGHTS = {"main": {"WPOY": 3, "MVP": 2, "TOP": 1}, "alt1": {"WPOY": 2, "MVP": 2, "TOP": 1}, "alt2": {"WPOY": 3, "MVP": 2, "TOP": 0}}


def points(rows, w):
    out = {}
    for r in rows:
        out[r["player"]] = out.get(r["player"], 0) + w[r["honour"]]
    return out


def main():
    allrows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    # RULES v1.34: only honours from 2004 (all four honours exist); half or more of a player's honours before 2004 -> legends
    by = {}
    for r in allrows:
        by.setdefault(r["player"], []).append(int(r["year"]))
    early = {n for n, ys in by.items() if sum(y < FIRST for y in ys) * 2 >= len(ys)}
    rows = [r for r in allrows if int(r["year"]) >= FIRST and r["player"] not in early]
    out_rows = [{"player": n, "field": "Handball", "seasons_recorded": f"{min(by[n])}–{max(by[n])}", "seasons_in_window": sum(y >= FIRST for y in by[n]),
                 "seasons_all": len(by[n]), "why": "half or more of his honours before 2004 (not every honour existed)"} for n in sorted(early, key=lambda n: (-len(by[n]), n))]
    if out_rows:
        with open("results/window_out_handball.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out_rows[0])); w.writeheader(); w.writerows(out_rows)
    pts = {k: points(rows, w) for k, w in WEIGHTS.items()}
    # ties: more top honours first, then name
    cnt = {}
    for r in rows:
        c = cnt.setdefault(r["player"], {"WPOY": 0, "MVP": 0, "TOP": 0, "years": []}); c[r["honour"]] += 1; c["years"].append(int(r["year"]))
    def rank(p):
        order = sorted(p, key=lambda n: (-p[n], -cnt[n]["WPOY"], -cnt[n]["MVP"], n))
        rk, last = {}, None
        for i, n in enumerate(order):
            key = (p[n], cnt[n]["WPOY"], cnt[n]["MVP"])
            rk[n] = rk[order[i - 1]] if key == last else i + 1
            last = key
        return rk
    rk = {k: rank(v) for k, v in pts.items()}
    out = []
    for n in sorted(pts["main"], key=lambda x: (rk["main"][x], x)):
        c = cnt[n]; rs = [rk[k][n] for k in rk]
        out.append({"rank": rk["main"][n], "player": n, "points": pts["main"][n], "world_player_of_the_year": c["WPOY"], "tournament_mvp": c["MVP"],
                    "tournament_top_scorer": c["TOP"], "first_year": min(c["years"]), "last_year": max(c["years"]), "rank_best": min(rs), "rank_worst": max(rs)})
    with open("results/handball_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("honours", len(rows), "players", len(out))
    for r in out[:20]:
        print(r["rank"], r["player"], r["points"], r["world_player_of_the_year"], r["tournament_mvp"], r["tournament_top_scorer"], f"{r['first_year']}–{r['last_year']}", (r["rank_best"], r["rank_worst"]))
    return out


if __name__ == "__main__":
    main()
