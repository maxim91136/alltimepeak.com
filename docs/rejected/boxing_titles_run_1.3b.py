"""All-Time Peak boxing as a title field (model 1.3b, 2026-12-08; Steve: "Mayweather hat nicht einen Titelkampf verloren";
design checked in an external review before any computation).
Season unit: a rolling three-year window around each year (Y-1..Y+1), so that two to six title bouts stand in a window
instead of zero to two in a year (a single year collapses the spread of the top ten). Season value: world title bouts WON
in the window; the season pool: every men's world champion of the Wikipedia pool with a world title bout in that window.
d against that pool as everywhere (centre from place 4, spread of places 1-10). Losses count only in T (title bouts won /
title bouts fought), not in the season value, so that no loss counts twice. Opponent strength is not measured (named
limit; the Wikipedia Elo list stays as a variant). Blocks D P L T with the standard weights.
Inputs: data/raw/boxing/wiki_2026-12-08 (English Wikipedia, CC BY-SA 4.0), same pool, records and title rule as the
Elo list (scripts/boxing_wiki_build.py). Output: results/boxing_titles_v1.csv. Usage: python3 scripts/boxing_titles_run.py"""
import csv, gzip, os, re, sys
from collections import defaultdict
from statistics import pstdev
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m
import boxing_wiki_build as bw

D = bw.D
LAST_FULL = 2025


def pool():
    arts = []
    for l in open(f"{D}/pool.tsv", encoding="utf-8"):
        if l.startswith("#") or l.startswith("article\t"):
            continue
        a = l.rstrip("\n").split("\t")[0]
        if not a.startswith("Boxing career of "):
            arts.append(a)
    female = set()
    for l in open(f"{D}/wikidata.tsv", encoding="utf-8"):
        c = l.rstrip("\n").split("\t")
        if not l.startswith("#") and c[0] != "article" and len(c) > 2 and "female" in c[2].split(";"):
            female.add(c[0])
    return [a for a in arts if a not in female]


def main(write=True):
    arts = set(pool())
    won, fought = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    seen = set()
    for l in gzip.open(f"{D}/records.tsv.gz", "rt", encoding="utf-8"):
        c = l.rstrip("\n").split("\t")
        if len(c) < 10 or (c[0], c[1]) in seen or c[0] not in arts:
            continue
        seen.add((c[0], c[1]))
        _, _, result, _, _, _, _, dt, _, notes = c[:10]
        d = bw.date_of(dt); r = bw.res_of(result)
        if not d or r is None or not bw.world_title(notes):
            continue
        y = int(d[:4])
        if y > LAST_FULL or y < 1880:   # a date read wrong (e.g. '202') is no season
            continue
        fought[c[0]][y] += 1
        if r == "W":
            won[c[0]][y] += 1
    years = sorted({y for a in fought for y in fought[a]})
    def win3(a, y):
        return sum(won[a].get(t, 0) for t in (y - 1, y, y + 1))
    def active3(a, y):
        return any(fought[a].get(t, 0) for t in (y - 1, y, y + 1))
    allyears = range(min(years) - 1, max(years) + 2)
    season_pool = {y: [win3(a, y) for a in fought if active3(a, y)] for y in allyears}
    spreads = {}
    ds_by, tit = {}, {}
    for a in fought:
        ys = range(min(fought[a]), max(fought[a]) + 1)
        ds = []
        for y in ys:
            if not active3(a, y):
                ds.append(None); continue
            vals = season_pool[y]
            top = sorted(vals, reverse=True)[:m.FIELD_N]
            spreads[y] = pstdev(top) if len(top) > 1 else 0.0
            ds.append(m.season_d(win3(a, y), vals) if len(vals) >= m.FIELD_N else None)
        ds_by[a] = ds
        tit[a] = (sum(won[a].values()), sum(fought[a].values()))
    pop = {a: m.blocks(ds_by[a], *tit[a]) for a in ds_by}
    ref = m.relevant(ds_by)
    pop = {a: b for a, b in pop.items() if a in ref and None not in b.values()}
    sc = m.composite(pop, m.WEIGHTS, ref=ref); rk = m.ranks(sc)
    name = lambda a: re.sub(r" \(boxer.*\)$", "", a)
    rows = []
    for a in sorted(sc, key=lambda x: rk[x]):
        b = pop[a]; ys = sorted(fought[a])
        rows.append({"rank": rk[a], "boxer": name(a), "seasons": f"{ys[0]}–{ys[-1]}", "title_bouts": tit[a][1], "title_bouts_won": tit[a][0],
                     "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3), "score": round(sc[a], 3)})
    if write:
        with open("results/boxing_titles_v1.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows, spreads, fought


if __name__ == "__main__":
    rows, spreads, fought = main()
    low = {y: s for y, s in spreads.items() if s < 0.25}
    print(len(rows), "boxers ranked; windows with spread of the top ten < 0.25:", len(low), sorted(low)[:20])
