"""All-Time Peak boxing, model 1.3c (2026-12-08; Steve: "Mayweather hat nicht einen Titelkampf verloren"; checked in an external review
before computing; the window count of 1.3b was rejected because it measured how often, not how well).
Main measure: the record in world title bouts as the lower bound of the 95 % Wilson interval of the win share
(won / fought; draws count as not won), one value per boxer, for boxers with at least 10 world title bouts (external review: keeps
one-off champions with 3 of 3 out). Same Wikipedia pool, records and title rule as the Elo list (scripts/boxing_wiki_build.py:
WBA, WBC, IBF, WBO, NBA, NYSAC, The Ring, lineal or "world"; interim, silver and minor bodies do not count).
Named limits: opponent strength is not measured; a long career with late defeats lowers the share (Robinson after 40);
no-decision bouts before about 1920 are not results. The Elo list stays on the page as a variant, not in the index.
Output: results/boxing_titlerate_v1.csv. Usage: python3 scripts/boxing_titlerate_run.py"""
import csv, gzip, math, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boxing_wiki_build as bw

D = bw.D
MIN_BOUTS = 10
Z = 1.959964


def wilson_low(k, n, z=Z):
    if n == 0:
        return 0.0
    p = k / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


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


def main():
    arts = set(pool())
    won, fought, years, seen = defaultdict(int), defaultdict(int), defaultdict(list), set()
    for l in gzip.open(f"{D}/records.tsv.gz", "rt", encoding="utf-8"):
        c = l.rstrip("\n").split("\t")
        if len(c) < 10 or (c[0], c[1]) in seen or c[0] not in arts:
            continue
        seen.add((c[0], c[1]))
        _, _, result, _, _, _, _, dt, _, notes = c[:10]
        d = bw.date_of(dt); r = bw.res_of(result)
        if not d or r is None or not bw.world_title(notes) or not 1880 <= int(d[:4]) <= 2025:
            continue
        fought[c[0]] += 1; years[c[0]].append(int(d[:4]))
        if r == "W":
            won[c[0]] += 1
    rows = [{"boxer": re.sub(r" \(boxer.*\)$", "", a), "title_bouts": fought[a], "title_bouts_won": won[a],
             "share": round(won[a] / fought[a], 3), "wilson": round(wilson_low(won[a], fought[a]), 4),
             "seasons": f"{min(years[a])}–{max(years[a])}"} for a in fought if fought[a] >= MIN_BOUTS]
    rows.sort(key=lambda r: (-r["wilson"], -r["title_bouts"], r["boxer"]))
    rk, last = 0, None
    for i, r in enumerate(rows, 1):
        k = r["wilson"]; rk = rk if k == last else i; last = k
        r["rank"] = rk
    cols = ["rank", "boxer", "seasons", "title_bouts", "title_bouts_won", "share", "wilson"]
    with open("results/boxing_titlerate_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows([{c: r[c] for c in cols} for r in rows])
    return rows


if __name__ == "__main__":
    print(len(main()), "boxers with at least", MIN_BOUTS, "world title bouts")
