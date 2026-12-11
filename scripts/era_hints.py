"""All-Time Peak, model 1.5 (RULES): era strength shown as a hint, not discounted.
For every athlete in a field's top 10 (results/field_ranking_v1.csv): era breadth = effective number of countries (B2 as in
breadth_b2.py: unbiased lambda, capped at the window size) among the 20 athletes of the field's 50 best closest to him in time,
him included; the field's broadest window = the highest B2 over all sliding windows of 20 neighbours in time.
Narrow era: his era breadth below half the broadest window. Fields under 10 athletes with country and time: no hint;
10 to 19: one window, so no hint. Second part only for Cricket, Test batting: no player with 1000+ runs and a later career
middle reached his batting average (data/seasons/cricket_players_v1.csv). Writes results/era_hints_v1.csv.
Usage: python3 scripts/era_hints.py"""
import csv, io, os, sys, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breadth_b2 as bb
from cross_sport_run import ident

K, SHARE = 20, 0.5
SAME_UNIT = {"Cricket, Test batting"}   # point 5: measure in the same unit over time (list fixed before computing)


def b(window):
    cs = [c for _, c, _ in window]
    return 1 / max(bb.lam(cs), 1 / len(cs))


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        bb.main()
    top = {}
    for r in csv.DictReader(open("results/field_ranking_v1.csv", encoding="utf-8")):
        top.setdefault(r["field"], []).append(r)
    cricket = [r for r in csv.DictReader(open("data/seasons/cricket_players_v1.csv", encoding="utf-8")) if int(r["runs"]) >= 1000]
    out = []
    for f, rs in top.items():
        P = sorted(((t, nm, c) for nm, c, t in bb.DETAIL.get(f, []) if c and t is not None), key=lambda x: (x[0], x[1]))
        P = [(nm, c, t) for t, nm, c in P]
        if len(P) < K:
            continue
        broad = max(b(P[i:i + K]) for i in range(len(P) - K + 1))
        by_id = {ident(nm): (nm, c, t) for nm, c, t in P}
        for r in rs:
            me = by_id.get(r["ident"])
            if not me:
                out.append({"field": f, "rank": r["rank"], "player": r["player"], "era_breadth": "", "broadest": round(broad, 2), "narrow": "", "unreached": "", "note": "not among the 50 with country and time"})
                continue
            near = sorted(P, key=lambda x: (abs(x[2] - me[2]), x[2], x[0]))[:K]
            e = b(near)
            narrow = e < SHARE * broad
            unreached = ""
            if narrow and f in SAME_UNIT:
                mine = next((x for x in cricket if ident(x["player"]) == r["ident"]), None)
                if mine:
                    mid = (int(mine["first"]) + int(mine["last"])) / 2
                    later = [x for x in cricket if (int(x["first"]) + int(x["last"])) / 2 > mid]
                    unreached = "yes" if all(float(x["average"]) < float(mine["average"]) for x in later) else "no"
            out.append({"field": f, "rank": r["rank"], "player": r["player"], "era_breadth": round(e, 1), "broadest": round(broad, 1),
                        "narrow": "yes" if narrow else "", "unreached": unreached, "note": ""})
    with open("results/era_hints_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    n = sum(1 for r in out if r["narrow"])
    print(f"era hints: {len(out)} athletes, narrow {n}")
    for r in out:
        if r["narrow"] or r["note"]:
            print(r["field"], r["rank"], r["player"], r["era_breadth"], "/", r["broadest"], r["unreached"], r["note"])


if __name__ == "__main__":
    main()
