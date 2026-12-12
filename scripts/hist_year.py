"""H1.9 (RULES.md): each person is shown in the century of the main work, not of birth. Display grouping only.

Main work = the person's biggest idea or work in the field (H1.7, the peak of H1.8). Its year = the earliest year Wikidata records
for that item as discovery (P575), publication (P577) or inception (P571), precision year or finer, and only if it lies between
age 10 and the year of death. Without such a year: birth + 40, at most the year of death (the person's prime; Galois 1832).
Universal minds: the biggest idea of the person across the three field lists, the one with most sitelinks, else the same fallback.

Scores, shares and the window of contemporaries (born within 50 years) stay exactly as computed; only "century" changes and
"rank_in_century" is recomputed inside the new groups with the same level rule (less than 0.1 points apart counts as level).
Adds the columns "year" and "year_basis" (P575, P577, P571 or prime). Idempotent.
Usage: python3 scripts/hist_year.py (after hist_score.py, hist_idea.py, hist_breadth.py; before build_history.py)"""
import csv, json, os, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hist_score import LEVEL

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FIELDS = ("physics", "mathematics", "painting")
PRIME, MIN_AGE = 40, 10


def path(name):
    return os.path.join(ROOT, "results", name + ".csv")


def rd(name):
    return list(csv.DictReader(open(path(name), encoding="utf-8")))


def wr(name, rows):
    cols = [k for k in rows[0] if k not in ("year", "year_basis")]
    i = cols.index("died") + 1
    cols = cols[:i] + ["year", "year_basis"] + cols[i:]
    with open(path(name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)


def load_dates():
    return json.load(open(os.path.join(ROOT, "data", "raw", "hist", "idea_dates.json"), encoding="utf-8"))["dates"]


def main_year(born, died, item, dates):
    """(year, basis) by H1.9."""
    best = None
    for prop in ("P575", "P577", "P571"):
        for y, pr in dates.get(item, {}).get(prop, []) if item else []:
            if pr >= 9 and born + MIN_AGE <= y <= died and (best is None or y < best[0]):
                best = (y, prop)
    return best or (min(born + PRIME, died), "prime")


def century(y):
    # the lists hold deaths up to 2000; 2000 is the last year of the 20th century, so it joins 1900-1999
    return (min(y, 1999) // 100) * 100


def rerank(rows, ranked, value):
    by_c = defaultdict(list)
    for r in rows:
        if ranked(r):
            by_c[r["century"]].append(r)
    for L in by_c.values():
        L.sort(key=lambda r: -value(r))
        for i, r in enumerate(L):
            r["rank_in_century"] = 1 + sum(1 for x in L[:i] if value(x) - value(r) >= LEVEL)
    rows.sort(key=lambda r: (not ranked(r), int(r["century"]), int(r["rank_in_century"]) if ranked(r) else 0))


def main():
    dates = load_dates()
    peak = {}   # field -> person -> (item, sitelinks)
    stat = defaultdict(lambda: defaultdict(int))
    for f in FIELDS:
        rows = rd(f"hist_{f}_idea_v1")
        peak[f] = {r["id"]: (r["idea"], int(r["sitelinks"])) for r in rows if r["idea"]}
        for r in rows:
            y, b = main_year(int(r["born"]), int(r["died"]), r["idea"], dates)
            r.update(year=y, year_basis=b, century=century(y))
        rerank(rows, lambda r: True, lambda r: float(r["pct_idea"]))
        wr(f"hist_{f}_idea_v1", rows)
        rows = rd(f"hist_{f}_v1")
        for r in rows:
            y, b = main_year(int(r["born"]), int(r["died"]), peak[f].get(r["id"], ("", 0))[0], dates)
            r.update(year=y, year_basis=b, century=century(y))
            if r["rank_in_century"]:
                stat[f][b] += 1
        rerank(rows, lambda r: r["score"] != "" and not r["note"], lambda r: float(r["score"]))
        wr(f"hist_{f}_v1", rows)
    rows = rd("hist_breadth_v1")
    for r in rows:
        cand = [peak[f][r["id"]] for f in FIELDS if r["id"] in peak[f]]
        item = max(cand, key=lambda x: x[1])[0] if cand else ""
        y, b = main_year(int(r["born"]), int(r["died"]), item, dates)
        r.update(year=y, year_basis=b, century=century(y))
        stat["breadth"][b] += 1
    rows.sort(key=lambda r: (int(r["century"]), -int(r["fields"]), -int(r["pillars"]), int(r["born"])))
    wr("hist_breadth_v1", rows)
    for f, s in stat.items():
        n = sum(s.values())
        print(f"{f}: {n} ranked, main work dated {n - s['prime']} ({100 * (n - s['prime']) / n:.0f} %), prime {s['prime']}: {dict(s)}")


if __name__ == "__main__":
    main()
