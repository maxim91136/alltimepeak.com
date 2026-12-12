"""All-Time Peak baseball (RULES v1.16, METRICS v2.43): career OPS and ERA relative to the league.
Usage: python3 scripts/baseball_run.py"""
import csv, gzip, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collections import defaultdict

D = "data/raw/open/baseballdatabank/"


def rows(name):
    return list(csv.DictReader(gzip.open(D + name + ".csv.gz", "rt", encoding="utf-8")))


def n(x):
    return int(x) if x not in ("", None) else 0


def main():
    ppl = {r["playerID"]: r for r in rows("People")}
    name = lambda p: f'{ppl[p]["nameFirst"]} {ppl[p]["nameLast"]}'
    # --- batters
    ps = defaultdict(lambda: defaultdict(int))          # (player, lg, year) -> sums
    lg = defaultdict(lambda: defaultdict(int))
    for r in rows("Batting"):
        k = (r["playerID"], r["lgID"], int(r["yearID"]))
        for c in ("AB", "H", "2B", "3B", "HR", "BB", "HBP", "SF", "SH"):
            ps[k][c] += n(r[c]); lg[k[1:]][c] += n(r[c])
    def ops(s):
        den = s["AB"] + s["BB"] + s["HBP"] + s["SF"]
        if not den or not s["AB"]:
            return None
        tb = s["H"] + s["2B"] + 2 * s["3B"] + 3 * s["HR"]
        return (s["H"] + s["BB"] + s["HBP"]) / den + tb / s["AB"]
    lops = {k: ops(v) for k, v in lg.items()}
    car = defaultdict(lambda: {"pa": 0, "w": 0.0, "hr": 0, "years": []})
    for (p, l, y), s in ps.items():
        o, lo = ops(s), lops[(l, y)]
        pa = s["AB"] + s["BB"] + s["HBP"] + s["SF"] + s["SH"]
        c = car[p]; c["pa"] += pa; c["hr"] += s["HR"]; c["years"].append(y)
        if o is not None and lo:
            c["w"] += pa * 100 * o / lo
    bat = [{"_id": p, "player": name(p), "bats": ppl[p]["bats"], "career": f'{min(c["years"])}–{max(c["years"])}', "PA": c["pa"], "HR": c["hr"],
            "OPS_rel": round(c["w"] / c["pa"], 1)} for p, c in car.items() if c["pa"] >= 3000]
    # --- pitchers
    pp = defaultdict(lambda: [0, 0, 0]); lp = defaultdict(lambda: [0, 0])
    for r in rows("Pitching"):
        k = (r["playerID"], r["lgID"], int(r["yearID"]))
        pp[k][0] += n(r["ER"]); pp[k][1] += n(r["IPouts"]); pp[k][2] += n(r["W"])
        lp[k[1:]][0] += n(r["ER"]); lp[k[1:]][1] += n(r["IPouts"])
    pc = defaultdict(lambda: {"outs": 0, "w": 0.0, "wins": 0, "years": [], "er": 0})
    for (p, l, y), (er, outs, w) in pp.items():
        c = pc[p]; c["outs"] += outs; c["wins"] += w; c["years"].append(y); c["er"] += er
        ler, lo = lp[(l, y)]
        if outs and lo and ler:
            lera = 27 * ler / lo
            era = 27 * er / outs
            c["w"] += outs * 100 * lera / max(era, 27 / outs * 0.5)   # a season with 0 ER counts as half a run (no division by zero)
    pit = [{"_id": p, "player": name(p), "throws": ppl[p]["throws"], "career": f'{min(c["years"])}–{max(c["years"])}', "IP": round(c["outs"] / 3), "W": c["wins"],
            "ERA": round(27 * c["er"] / c["outs"], 2), "ERA_rel": round(c["w"] / c["outs"], 1)} for p, c in pc.items() if c["outs"] >= 3000]
    # RULES v1.20: season d for level (D) and length (L): league-season, ten best with 400+ PA / 100+ IP
    from alltimepeak import model as m
    def seasons_d(vals, minq):
        by = defaultdict(dict)
        for (p, l, y), (v, q) in vals.items():
            if q >= minq and v is not None:
                by[(l, y)][p] = v
        ds = defaultdict(list)
        for (_l, y), d in sorted(by.items(), key=lambda kv: kv[0][1]):
            for p, v in d.items():
                ds[p].append((y, m.season_d(v, list(d.values()))))
        return {p: [d for _, d in sorted(v)] for p, v in ds.items()}
    bvals = {}
    for (p, l, y), s_ in ps.items():
        o, lo = ops(s_), lops[(l, y)]
        bvals[(p, l, y)] = ((100 * o / lo) if (o is not None and lo) else None, s_["AB"] + s_["BB"] + s_["HBP"] + s_["SF"] + s_["SH"])
    pvals = {}
    for (p, l, y), (er, outs, _w) in pp.items():
        ler, lo = lp[(l, y)]
        pvals[(p, l, y)] = ((100 * (27 * ler / lo) / max(27 * er / outs, 27 / outs * 0.5)) if (outs and lo and ler) else None, outs / 3)
    bd, pd = seasons_d(bvals, 400), seasons_d(pvals, 100)
    for b in bat:
        ds = bd.get(b["_id"], [])
        b["D"] = None if m.block_D(ds) is None else round(m.block_D(ds), 3)
        b["L"] = m.block_L(ds)
    for b in pit:
        ds = pd.get(b["_id"], [])
        b["D"] = None if m.block_D(ds) is None else round(m.block_D(ds), 3)
        b["L"] = m.block_L(ds)
    for q, fn in ((5000, "baseball_batters_v1"), (3000, "baseball_batters_3000_v1"), (7000, "baseball_batters_7000_v1")):
        L = sorted((b for b in bat if b["PA"] >= q), key=lambda b: -b["OPS_rel"])
        write(L, fn); print(fn, len(L), [(b["player"], b["OPS_rel"]) for b in L[:6]])
    for q, fn in ((1500, "baseball_pitchers_v1"), (1000, "baseball_pitchers_1000_v1"), (2500, "baseball_pitchers_2500_v1")):
        L = sorted((b for b in pit if b["IP"] >= q), key=lambda b: -b["ERA_rel"])
        write(L, fn); print(fn, len(L), [(b["player"], b["ERA_rel"]) for b in L[:6]])
    # hypothesis 27: handedness
    for fn, col, val in (("baseball_batters_v1", "bats", "L"), ("baseball_pitchers_v1", "throws", "L")):
        L = list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))
        top = L[:20]
        print("H27", fn, f"{col}={val}: top 20 {sum(r[col] == val for r in top)}/20, all qualified {sum(r[col] == val for r in L)}/{len(L)}",
              "| switch (B) top 20", sum(r[col] == "B" for r in top), "all", sum(r[col] == "B" for r in L))


def write(L, fn):
    L = [{k: v for k, v in r.items() if k != "_id"} for r in L]
    with open(f"results/{fn}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["rank"] + list(L[0]))
        w.writeheader()
        for i, r in enumerate(L, 1):
            w.writerow({"rank": i, **r})


if __name__ == "__main__":
    main()
