"""All-Time Peak dominance list, depth-of-field variant (RULES v1.10 section 3c).
X_depth = X * w, w = sqrt(ln N / ln N_ref) (main) or ln N / ln N_ref (strong); N low/high per field.
Usage: python3 scripts/cross_sport_depth.py [participation.csv out.csv]; default: Ipsos survey (v1.11) -> results/cross_sport_depth_v2.csv;
federation counts (v1.10): data/seasons/participation_v1.csv results/cross_sport_depth_v1.csv"""
import csv, math, os, sys
from statistics import median
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alltimepeak import model as m
import cross_sport_run as cs


def main(src="data/seasons/participation_v2.csv", out="results/cross_sport_depth_v2.csv"):
    part = {r["sport_field"]: (float(r["low"]), float(r["high"])) for r in csv.DictReader(open(src, encoding="utf-8"))}
    fields = [f for f, _, _ in cs.FIELDS if f in part]
    data = {f: [cs.read(*v) for v in vs] for f, _, vs in cs.FIELDS if f in part}
    nv = max(len(v) for v in data.values())
    base = [(k, n) for k in range(nv) for n in (10, 20)]   # RULES v1.80: five rivals dropped
    nref = {lvl: median([part[f][lvl] for f in fields]) for lvl in (0, 1)}
    scen = [(k, n, lvl, form) for k, n in base for lvl in (0, 1) for form in ("sqrt", "lin")]
    listed = {(f, cs.ident(p)) for f in fields for p, _ in sorted(data[f][0], key=lambda x: -x[1])[:10]}
    pooled, display = [], {}
    for k, n, lvl, form in scen:
        xs = {}
        for f in fields:
            lst = data[f][k] if k < len(data[f]) else data[f][0]
            r = math.log(part[f][lvl]) / math.log(nref[lvl])
            w = math.sqrt(r) if form == "sqrt" else r
            for i, (p, x) in cs.field_x(lst, n).items():
                xs[(f, i)] = x * w
                display.setdefault((f, i), p)
        pooled.append(xs)
    ranks = []
    for xs in pooled:
        sc = {k: v for k, v in xs.items() if k in listed}
        for k in listed - set(sc):
            sc[k] = min(v for kk, v in xs.items() if kk[0] == k[0])
        ranks.append(m.ranks(sc))
    main_i = scen.index((0, 10, 1, "sqrt"))      # main list, field 10, high count, square-root weight
    rr = {k: (min(r[k] for r in ranks), max(r[k] for r in ranks)) for k in listed}
    tiers = m.tiers(rr); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    unweighted = {(r["field"], cs.ident(r["player"])): int(r["rank"]) for r in csv.DictReader(open("results/cross_sport_v2.csv", encoding="utf-8"))}
    rows = []
    for k in sorted(listed, key=lambda k: ranks[main_i][k]):
        lo, hi = part[k[0]]
        rows.append({"rank": ranks[main_i][k], "tier": tier_of[k], "player": display[k], "field": k[0],
                     "X_depth": round(pooled[main_i][k], 2), "weight": round(math.sqrt(math.log(hi) / math.log(nref[1])), 3),
                     "pool_low": int(lo), "pool_high": int(hi), "rank_best": rr[k][0], "rank_worst": rr[k][1],
                     "rank_unweighted_all_fields": unweighted.get(k)})
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("fields with a count:", len(fields), "N_ref low/high:", int(nref[0]), int(nref[1]), "scenarios:", len(scen))
    for f in fields:
        lo, hi = part[f]
        print(f"  {f}: weight {math.sqrt(math.log(hi)/math.log(nref[1])):.3f} (sqrt, high) {math.log(lo)/math.log(nref[0]):.3f} (lin, low)")
    for r in rows[:20]:
        print(r["rank"], r["tier"], r["player"], "|", r["field"], r["X_depth"], (r["rank_best"], r["rank_worst"]), "unweighted", r["rank_unweighted_all_fields"])


if __name__ == "__main__":
    main(*sys.argv[1:3]) if len(sys.argv) > 2 else main()
