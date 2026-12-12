"""All-Time Peak model 1.4b (RULES "Model 1.4b"): the published field ranking.
Value of an athlete = mean of X over every list of the field x top 10 and top 20 x centre from place 2, 3 and 4,
each list counting the same. Ranked: the 10 best of the field's main list; missing in a list or setting = that
setting's lowest value in the field. Names merged with cross_sport_run.ident. The console in site/app.js runs the
same rule. Usage: python3 scripts/field_ranking.py -> results/field_ranking_v1.csv"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_sport_run as cs
import index_admission as ia

NS, STARTS, LEVEL = (10, 20), (2, 3, 4), 0.10
OUT = "results/field_ranking_v1.csv"


def field_value(lists, use=None, ns=NS, starts=STARTS):
    """lists: [[(name, value), ...], ...]; use: which lists count (default all). Returns [(ident, display, X)] best first."""
    use = use if use is not None else [True] * len(lists)
    main = sorted(lists[0], key=lambda r: -r[1])
    listed, display = [], {}
    for p, _ in main:
        i = cs.ident(p)
        if i not in display:
            display[i] = p; listed.append(i)
        if len(listed) == 10:
            break
    acc = {i: [] for i in listed}
    for k, lst in enumerate(lists):
        if not use[k]:
            continue
        for n in ns:
            for c in starts:
                o = cs.field_x(lst, n, c)
                vals = [x for _, x in o.values()]
                for i in listed:
                    acc[i].append(o[i][1] if i in o else min(vals))
    rows = [(i, display[i], sum(a) / len(a)) for i, a in acc.items()]
    return sorted(rows, key=lambda r: (-round(r[2], 9), r[0]))


def main():
    adm = ia.run(write=False) if "write" in ia.run.__code__.co_varnames else ia.run()
    out = []
    for f, _de, vs in cs.FIELDS:
        if not adm.get(f):
            continue
        lists = [cs.read(*v) for v in vs]
        rows = field_value(lists)
        for r, (i, p, x) in enumerate(rows, 1):
            out.append({"field": f, "rank": r, "player": p, "ident": i, "X_mean": round(x, 6), "lists": len(lists), "settings": len(lists) * len(NS) * len(STARTS),
                        "level_with_above": "yes" if r > 1 and rows[r - 2][2] - x < LEVEL else ""})
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("fields", len({r["field"] for r in out}), "rows", len(out))
    for r in out:
        if r["rank"] <= 2:
            print(f'  {r["field"]:32s} {r["rank"]} {r["player"]:28s} {r["X_mean"]:.2f} {r["level_with_above"]}')


if __name__ == "__main__":
    main()
