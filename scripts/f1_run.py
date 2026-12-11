"""First All-Time Peak run: Formula 1 drivers 1950–2026 (Jolpica-F1 data, cached locally).

Usage: python3 scripts/f1_run.py <jolpica_cache_dir> <out_prefix>
Season metric per METRICS v2.1: points share 0.40, race head-to-head vs teammate 0.40, win share 0.20.
Qualifying head-to-head is left out in this run (no qualifying data before 1994); weights rescaled.
"""
import csv, json, os, sys
from statistics import mean
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

D = sys.argv[1]; OUT = sys.argv[2]
COMP = {"points_share": 0.40, "h2h": 0.40, "win_share": 0.20}

def races(year, kind):
    pre = f"{year}_{kind}.json?"
    out = []
    for fn in sorted(f for f in os.listdir(D) if f.startswith(pre)):
        out += json.load(open(os.path.join(D, fn)))["MRData"]["RaceTable"]["Races"]
    return out

names, seasons, champs = {}, {}, {}
for y in range(1950, 2027):
    st = json.load(open(os.path.join(D, f"{y}_driverStandings.json?limit=100.json")))["MRData"]["StandingsTable"]["StandingsLists"]
    if not st:
        continue
    S = st[0]["DriverStandings"]
    total = sum(float(s["points"]) for s in S) or 1.0
    pts = {s["Driver"]["driverId"]: float(s["points"]) for s in S}
    champ = [s["Driver"]["driverId"] for s in S if s.get("position") == "1"]
    res = races(y, "results")
    R = len(res)
    starts, wins, hw, hl = {}, {}, {}, {}
    for r in res:
        by_c = {}
        for x in r["Results"]:
            did = x["Driver"]["driverId"]
            names[did] = x["Driver"]["givenName"] + " " + x["Driver"]["familyName"]
            starts[did] = starts.get(did, 0) + 1
            if x["position"] == "1":
                wins[did] = wins.get(did, 0) + 1
            by_c.setdefault(x["Constructor"]["constructorId"], []).append((int(x["position"]), did))
        for team in by_c.values():
            for p, did in team:
                for q, other in team:
                    if other != did:
                        if p < q: hw[did] = hw.get(did, 0) + 1
                        else: hl[did] = hl.get(did, 0) + 1
    elig = [d for d in starts if starts[d] >= R / 2]
    if len(elig) < 2:
        continue
    raw = {d: {"points_share": pts.get(d, 0.0) / total,
               "h2h": hw.get(d, 0) / (hw.get(d, 0) + hl.get(d, 0)) if hw.get(d, 0) + hl.get(d, 0) else None,
               "win_share": wins.get(d, 0) / R} for d in elig}
    z = {d: {} for d in elig}
    for c in COMP:
        have = [d for d in elig if raw[d][c] is not None]
        for d, s in zip(have, m.zscores([raw[d][c] for d in have])):
            z[d][c] = s
    mval = {}
    for d in elig:
        ws = {c: w for c, w in COMP.items() if c in z[d]}
        mval[d] = sum(z[d][c] * w for c, w in ws.items()) / sum(ws.values())
    vals = list(mval.values())
    for d in elig:
        seasons.setdefault(d, []).append((y, m.season_d(mval[d], vals), raw[d]))
    for c in champ:
        champs[c] = champs.get(c, 0) + 1

pop, ds_by, titles = {}, {}, {}
for d, ss in seasons.items():
    ds = [x[1] for x in ss]
    if len([x for x in ds if x is not None]) < m.D_BEST:
        continue
    won = champs.get(d, 0)
    pop[d] = m.blocks(ds, won, len(ss))
    ds_by[d] = ds
    titles[d] = (won, len(ss))

ref = m.relevant(ds_by)
score = m.composite(pop, ref=ref)
pct = m.composite(pop, norm="pct", ref=ref)
rk, rk_pct = m.ranks(score), m.ranks(pct)
ci, rank_ci = m.bootstrap(ds_by, titles, ref=ref)
wr = m.rank_range_over_weights(pop, ref=ref)
print("reference population (v1.3):", len(ref))
tiers = m.tiers(rank_ci)
tier_of = {n: i + 1 for i, t in enumerate(tiers) for n in t}

rows = []
for d in sorted(score, key=lambda n: rk[n]):
    b = pop[d]; ss = seasons[d]
    rows.append({"rank": rk[d], "tier": tier_of[d], "driver": names[d], "seasons": f"{ss[0][0]}–{ss[-1][0]}",
                 "eligible_seasons": len(ss), "titles": champs.get(d, 0),
                 "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3),
                 "score": round(score[d], 3), "score_p5": round(ci[d][0], 3), "score_p95": round(ci[d][2], 3),
                 "rank_p5": rank_ci[d][0], "rank_p95": rank_ci[d][1],
                 "rank_weights_best": wr[d][0], "rank_weights_worst": wr[d][1], "rank_percentile_norm": rk_pct[d],
                 "flags": "pre-1958: no constructors' context; shared drives" if ss[0][0] < 1958 else ""})
with open(OUT + ".csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(pop), "drivers scored;", len(tiers), "tiers")
for r in rows[:15]:
    print(r["rank"], r["tier"], r["driver"], r["seasons"], r["titles"], r["D"], r["P"], r["L"], r["T"], r["score"], (r["rank_p5"], r["rank_p95"]), (r["rank_weights_best"], r["rank_weights_worst"]), r["rank_percentile_norm"])
for r in rows:
    if r["driver"] in ("Michael Schumacher", "Lewis Hamilton"):
        print("PILOT", r)
