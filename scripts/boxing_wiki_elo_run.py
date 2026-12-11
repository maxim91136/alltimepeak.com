"""All-Time Peak boxing run 5: Elo over full Wikipedia professional records (METRICS v2.21, RULES v1.5).
Usage: python3 scripts/boxing_wiki_elo_run.py [main|close]
Inputs:
  RULES v1.80: everything from English Wikipedia (scripts/boxing_wiki_fetch.py, scripts/boxing_wiki_build.py), no open-boxing:
  data/raw/boxing/wiki_2026-12-08/pool_bouts.txt  one bout per line: date,id_a,id_b,result_for_a(1/0/D),type(S=split, M=majority, -=other)
  data/raw/boxing/wiki_2026-12-08/activity.txt    id:years with any professional bout
  data/raw/boxing/wiki_2026-12-08/titles.tsv, classes.tsv
Writes results/boxing_wiki_elo_main.csv or results/boxing_wiki_elo_close.csv.
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

WB = "data/raw/boxing/wiki_2026-12-08"   # RULES v1.80
LAST_FULL = 2025
BARRED_ID = None  # set from champions.csv (Muhammad Ali)
BARRED_YEARS = (1967, 1968, 1969)


def k_factor(n):
    return 250 / (n + 5) ** 0.4


def load_bouts(path):
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        d, a, b, r, t = line.split(",")
        out.append((d, a, b, r, t))
    out.sort()
    return out


def score_of(r, t, close):
    if r == "D":
        return 0.5
    if close and t in ("S", "M"):
        return 0.5
    return 1.0 if r == "1" else 0.0


def elo_run(bouts, close):
    elo, n, year_end = {}, {}, {}
    for d, a, b, r, t in bouts:
        y = int(d[:4])
        sa = score_of(r, t, close)
        ea, eb = elo.get(a, 1500.0), elo.get(b, 1500.0)
        pa = 1 / (1 + 10 ** ((eb - ea) / 400))
        elo[a] = ea + k_factor(n.get(a, 0)) * (sa - pa)
        elo[b] = eb + k_factor(n.get(b, 0)) * ((1 - sa) - (1 - pa))
        for p in (a, b):
            n[p] = n.get(p, 0) + 1
            year_end[(p, y)] = elo[p]
    return year_end


def classes():
    """id -> sorted [(begin_year, class)]: class of each world title won (RULES v1.80), else the category class."""
    out = {}
    for r in csv.DictReader(open(f"{WB}/classes.tsv", encoding="utf-8"), delimiter="\t"):
        out.setdefault(r["id"], []).append((int(r["from_date"][:4]) if r["from_date"] else 0, r["class"]))
    for v in out.values():
        v.sort()
    return out


def class_in(cls, y):
    if not cls:
        return None
    cur = cls[0][1]
    for by, wc in cls:
        if by <= y:
            cur = wc
    return cur


def titles():
    won, fought = {}, {}
    for r in csv.DictReader(open(f"{WB}/titles.tsv", encoding="utf-8"), delimiter="\t"):
        if int(r["title_bouts"]):
            fought[r["id"]] = int(r["title_bouts"]); won[r["id"]] = int(r["title_bouts_won"])
    return won, fought


def run(variant="main"):
    names = {r["id"]: re.sub(r" \(boxer.*\)$", "", r["article"]) for r in csv.DictReader(open(f"{WB}/titles.tsv", encoding="utf-8"), delimiter="\t")}
    ali = [k for k, v in names.items() if v == "Muhammad Ali"]
    bouts = load_bouts(f"{WB}/pool_bouts.txt")   # RULES v1.80: disagreeing records already left out in boxing_wiki_build.py
    active_years = {}
    for line in open(f"{WB}/activity.txt", encoding="utf-8"):
        if ":" in line:
            cid, ys = line.strip().split(":")
            yrs = set()
            for part in ys.split(","):
                a, _, b = part.partition("-")
                if a.isdigit() and (not b or b.isdigit()):
                    yrs.update(y for y in range(int(a), int(b or a) + 1) if 1880 <= y <= 2026)
            active_years[cid] = yrs
    year_end = elo_run(bouts, variant == "close")
    cls = classes()
    tw, tf = titles()
    current, by_year, seasons = {}, {}, {}
    for (p, y), v in year_end.items():
        by_year.setdefault(y, {})[p] = v
    first = min(by_year)
    for y in range(first, LAST_FULL + 1):
        current.update(by_year.get(y, {}))
        act = {p: v for p, v in current.items()
               if (y in active_years.get(p, ()) or (y - 1) in active_years.get(p, ()))
               and not (p in ali and y in BARRED_YEARS)}
        groups = {}
        for p in act:
            c = class_in(cls.get(p), y)
            if c:
                groups.setdefault(c, []).append(p)
        for c, mem in groups.items():
            if len(mem) < 3:
                continue
            vals = [act[p] for p in mem]
            ranked = sorted(mem, key=lambda q: -act[q])
            for p in mem:
                riv = [act[q] for q in ranked if q != p][:m.FIELD_N]
                seasons.setdefault(p, []).append((y, m.season_d(act[p], vals), act[p], sum(riv) / len(riv), c))
    pop, ds_by, tit, el_by, fi_by, key_of = {}, {}, {}, {}, {}, {}
    for p, ss in seasons.items():
        ss.sort()
        if len(ss) < m.D_BEST or not tf.get(p):
            continue
        key = names.get(p, p)
        if key in pop:
            key = f"{key} ({p})"
        key_of[key] = p
        ds_by[key] = [s[1] for s in ss]; el_by[key] = [s[2] for s in ss]; fi_by[key] = [s[3] for s in ss]
        tit[key] = (tw.get(p, 0), tf[p])
        pop[key] = m.blocks(ds_by[key], *tit[key], el_by[key], fi_by[key])
    ref = m.relevant(ds_by)
    W = m.WEIGHTS   # model 1.3a: no absolute Elo blocks E and S (not comparable across eras; external review 2026-12-08)
    sc = m.composite(pop, W, ref=ref); rk = m.ranks(sc)
    rk_old = m.ranks(m.composite(pop, m.WEIGHTS, ref=ref))
    _, rank_ci = m.bootstrap(ds_by, tit, ref=ref, weights=W, elos=el_by, fields=fi_by)
    wr = m.rank_range_over_weights(pop, W, ref=ref)
    tiers = m.tiers(rank_ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    out = []
    for key in sorted(sc, key=lambda x: rk[x]):
        ss = seasons[key_of[key]]; b = pop[key]; best = max(ss, key=lambda s: s[2])
        out.append({"rank": rk[key], "tier": tier_of[key], "boxer": key, "champion_id": key_of[key], "seasons": f"{ss[0][0]}–{ss[-1][0]}",
                    "active_seasons": len(ss), "classes": "; ".join(sorted({s[4] for s in ss})),
                    "title_bouts": tit[key][1], "title_bouts_won": tit[key][0], "peak_elo": round(best[2]), "peak_year": best[0],
                    "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3), "E": round(b["E"]), "S": round(b["S"]),
                    "score": round(sc[key], 3), "rank_p5": rank_ci[key][0], "rank_p95": rank_ci[key][1],
                    "rank_weights_best": wr[key][0], "rank_weights_worst": wr[key][1], "rank_without_elo_blocks": rk_old[key]})
    path = f"results/boxing_wiki_elo_{variant}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(variant, "pool bouts", len(bouts), "boxers scored", len(pop), "reference", len(ref))
    for r in out[:25]:
        print(r["rank"], r["tier"], r["boxer"], r["seasons"], r["classes"][:40], r["peak_elo"], r["peak_year"], r["D"], r["P"], r["L"], r["T"], r["E"], r["S"], (r["rank_p5"], r["rank_p95"]))
    return out


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "main")
