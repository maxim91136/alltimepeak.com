"""All-Time Peak dominance list A (RULES v1.20): every field by level and length alike.
X_A = w · X(level) + (1 − w) · X(length), each X against the field's ten best on that part (§3a).
Scenarios: list variants with both parts × field sizes 5/10/20 × w in 0.5 (main), 0.7, 0.3.
Usage: python3 scripts/dominance_a.py"""
import csv, os, sys
from statistics import mean, pstdev
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_sport_run as cs

OUT = "results/cross_sport_A_v1.csv"
SIZES = (10, 5, 20)
WEIGHTS = (0.5, 0.7, 0.3)


def load(fn):
    rows = list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))
    if not rows or "D" not in rows[0] or "L" not in rows[0]:
        return None
    nc = next(c for c in cs.NAME_COLS if c in rows[0])
    out = {}
    for r in rows:
        if r["D"] in ("", "None") or r["L"] in ("", "None"):
            continue
        out.setdefault(r[nc], (float(r["D"]), float(r["L"])))
    return out


def x_part(vals, n):
    """§3a X for every athlete: (value − mean of the n best) / SD of the n best (athlete included)."""
    top = sorted(vals.values(), reverse=True)[:n]
    mu, sd = mean(top), pstdev(top)
    return {p: (0.0 if sd == 0 else (v - mu) / sd) for p, v in vals.items()}


def main():
    fields, left_out = [], []
    for en, de, variants in cs.FIELDS:
        lists = [(fn, load(fn)) for fn, _col, _flt in variants]
        lists = [(fn, d) for fn, d in lists if d]
        if lists:
            fields.append((en, de, lists))
        else:
            left_out.append(en)
    scen = {}                                    # (scenario) -> {(field, player): X_A}
    parts = {}
    for en, de, lists in fields:
        for vi, (fn, d) in enumerate(lists):
            for n in SIZES:
                xl = x_part({p: v[0] for p, v in d.items()}, n)
                xn = x_part({p: v[1] for p, v in d.items()}, n)
                for w in WEIGHTS:
                    key = (vi == 0, n, w, fn)
                    sc = scen.setdefault((vi, n, w), {})
                    for p in d:
                        sc[(en, p)] = w * xl[p] + (1 - w) * xn[p]
                        if vi == 0 and n == 10 and w == 0.5:
                            parts[(en, p)] = (d[p][0], d[p][1], xl[p], xn[p])
    main_sc = scen[(0, 10, 0.5)]
    listed = set()
    for en, _de, _l in fields:                   # top ten of each field on the main scenario
        best = sorted((k for k in main_sc if k[0] == en), key=lambda k: -main_sc[k])[:10]
        listed.update(best)
    ranks = []
    for sc in scen.values():
        floor = min(sc.values())
        vals = {k: sc.get(k, floor) for k in listed}
        order = sorted(vals, key=lambda k: -vals[k])
        ranks.append({k: i + 1 for i, k in enumerate(order)})
    order = sorted(listed, key=lambda k: -main_sc[k])
    rows = []
    for i, k in enumerate(order):
        lv, ln, xl, xn = parts[k]
        rows.append({"rank": i + 1, "player": k[1], "field": k[0], "X_A": round(main_sc[k], 2), "X_level": round(xl, 2),
                     "X_length": round(xn, 2), "level": round(lv, 3), "length": int(ln),
                     "rank_best": min(r[k] for r in ranks), "rank_worst": max(r[k] for r in ranks)})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("fields in A:", len(fields), "| left out (no level and length yet):", ", ".join(left_out))
    print("scenarios:", len(scen))
    for r in rows[:20]:
        print(r["rank"], r["player"], r["field"], r["X_A"], r["X_level"], r["X_length"], r["level"], r["length"], f'{r["rank_best"]}–{r["rank_worst"]}')


if __name__ == "__main__":
    main()
