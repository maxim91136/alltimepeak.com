"""Compute Historical figures field lists, rules H1.1 and H1.3 (RULES.md), from data/raw/hist/ (hist_fetch.py).

Per person and pillar: the share of contemporaries (same field, born within 50 years before or after) the person
leaves behind, in percent; ties count half. Field score = 50 % breadth (mean of the two pillars, without the peak) + 50 % peak (biggest idea, H1.8). Windows under 30 persons:
unranked. No all-time order: the result is the strongest of each century (of the main work, H1.9).
Output: results/hist_<field>_v1.csv (draft, not on the page).
Usage: python3 scripts/hist_score.py [field ...]
"""
import bisect, csv, json, os, sys
from collections import Counter, defaultdict

ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "data", "raw", "hist")
sys.path.insert(0, os.path.dirname(__file__))
from hist_fetch import FIELD_TYPES

WIN, MIN_N, LEVEL = 50, 30, 0.1   # LEVEL: less than 0.1 percentage points apart counts as level
LIFE = (15, 110)   # H1.3: recorded life outside 15..110 years (or ending before it starts) = coarse dates, left out


def dates_ok(by, dy):
    return by is not None and dy is not None and LIFE[0] <= dy - by <= LIFE[1]


def load(name):
    with open(os.path.join(RAW, name + ".json")) as f:
        return json.load(f)


def pillars(field, pop, drop=None):
    """drop: person -> item counted as their biggest idea (H1.8), left out of pillars 1 and 2 so nothing counts twice."""
    ids = {p["id"] for p in pop}
    drop = drop or {}
    if field in ("physics", "mathematics"):
        from hist_breadth import EXCLUDE   # places, buildings, prizes ... never count as concepts
        ctypes, excl = load("concept_types"), load("concept_type_excluded")
        bad = {x for x, ts in ctypes.items() if any(set(excl.get(t, [])) & set(EXCLUDE) for t in ts)}
        con = Counter(p for p, x in {(r["p"], r["x"]) for r in load(f"{field}_concepts")
                                     if r["p"] in ids and r["root"] in FIELD_TYPES[field] and r["x"] not in bad
                                     and drop.get(r["p"]) != r["x"]})
        stu = defaultdict(set)   # H1.1: every doctoral student with the field's occupation counts, alive or dead
        for r in load(f"{field}_students"):
            if r["a"] in ids and r["a"] != r["s"]:
                stu[r["a"]].add(r["s"])
        return ("concepts", "students"), {i: (con[i], len(stu[i])) for i in ids}
    if field == "painting":   # H1.1: only paintings count, not prints or drawings
        pt = {r["w"] for r in load("painting_museum_paintings")}
        own = load("painting_museum_own")   # H1.3: Met and NGA from their own CC0 dumps (hist_museums.py)
        own_m = {r["m"] for r in own}
        works, mus = defaultdict(set), defaultdict(set)
        for r in load("painting_museum_works"):   # Wikidata's record only for the museums without own data here
            if r["c"] in ids and r["w"] in pt and r["m"] not in own_m and drop.get(r["c"]) != r["w"]:
                works[r["c"]].add(r["w"]); mus[r["c"]].add(r["m"])
        for r in own:
            if r["c"] in ids and drop.get(r["c"]) != r["w"]:
                works[r["c"]].add(r["w"]); mus[r["c"]].add(r["m"])
        return ("paintings", "museums"), {i: (len(works[i]), len(mus[i])) for i in ids}
    raise SystemExit("no pillars for " + field)


def share_behind(x, xs):
    """Percent of the others in the window with a lower value; equal values count half."""
    lo, hi = bisect.bisect_left(xs, x), bisect.bisect_right(xs, x)
    return 100 * (lo + 0.5 * (hi - lo - 1)) / (len(xs) - 1)


def entrants(field):
    """H1.6: persons without the field's occupation who have a counted concept of the field (fetched 2026-12-11).
    Rows already carry their counts: c = named concepts of the field (type filter and EXCLUDE applied), s = doctoral
    students with the field's occupation. Line format: id,born,died,sex(f/m/-),continents(dot-separated QIDs),c,s"""
    path = os.path.join(RAW, f"{field}_entrants.txt")
    if not os.path.exists(path):
        return []
    lp = os.path.join(RAW, f"{field}_entrants_labels.json")   # en/de/mul labels, fetched for the persons shown
    lab = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        i, by, dy, sx, ct, c, st = line.strip().split(",")
        out.append({"id": "Q" + i, "by": int(by), "dy": int(dy), "sex": {"f": "Q6581072", "m": "Q6581097"}.get(sx),
                    "en": (lab.get("Q" + i) or [None])[0] or (lab.get("Q" + i) or [None, None, None])[2],
                    "de": (lab.get("Q" + i) or [None, None])[1] or (lab.get("Q" + i) or [None, None, None])[2], "cont": ["Q" + x for x in ct.split(".") if x], "_cnt": (int(c), int(st))})
    return out


def score(field):
    raw = load(f"{field}_pop")
    known = {p["id"] for p in raw}
    raw += [p for p in entrants(field) if p["id"] not in known]
    pop = [p for p in raw if dates_ok(p["by"], p["dy"])]
    dropped = len(raw) - len(pop)
    mul = load("labels_mul")   # language-neutral labels ("mul"), fetched 2026-12-11 for ranked persons without English
    from hist_idea import ideas   # H1.8: the biggest idea is the third pillar
    best = ideas(field)
    names, cnt = pillars(field, [p for p in pop if "_cnt" not in p], {k: v[1] for k, v in best.items()})
    named = {(r[0], r[1]) for r in load(f"idea_{field}").get("p138", [])}
    for p in pop:
        if "_cnt" in p:   # H1.8: an entrant's idea named after them is already one of their counted concepts
            c, st = p["_cnt"]
            x = best.get(p["id"], (0, ""))[1]
            cnt[p["id"]] = (c - ((p["id"], x) in named and c > 0), st)
    names = tuple(names) + ("idea",)
    cnt = {i: tuple(v) + (best.get(i, (0,))[0],) for i, v in cnt.items()}
    pop.sort(key=lambda p: p["by"])
    years = [p["by"] for p in pop]
    out = []
    for p in pop:
        lo, hi = bisect.bisect_left(years, p["by"] - WIN), bisect.bisect_right(years, p["by"] + WIN)
        win = pop[lo:hi]
        row = {"id": p["id"], "name": p["en"] or mul.get(p["id"]) or p["de"] or p["id"],
               "name_de": p["de"] or mul.get(p["id"]) or p["en"] or p["id"], "cont": " ".join(p["cont"]), "born": p["by"], "died": p["dy"],
               "century": (p["by"] // 100) * 100, "sex": {"Q6581072": "f", "Q6581097": "m"}.get(p["sex"], ""),
               "window_n": len(win), "score": "", "note": ""}
        for k, nm in enumerate(names):
            row[nm] = cnt[p["id"]][k]
        if len(win) < MIN_N:
            row["note"] = "early period, too few recorded contemporaries"
        else:
            sh = [share_behind(cnt[p["id"]][k], sorted(cnt[w["id"]][k] for w in win)) for k in range(len(names))]
            for k, nm in enumerate(names):
                row["pct_" + nm] = round(sh[k], 2)
            row["score"] = round((sh[0] + sh[1]) / 4 + sh[2] / 2, 2)   # H1.8: 50 % breadth (two pillars) + 50 % peak
            if not any(cnt[p["id"]]):   # H1.3: no counted trace, never named the strongest; stays in the windows
                row["note"] = "no counted trace"
        out.append(row)
    by_c = defaultdict(list)
    for r in out:
        if r["score"] != "" and not r["note"]: by_c[r["century"]].append(r)
    rows = []
    for c in sorted(by_c):
        lst = sorted(by_c[c], key=lambda r: -r["score"])
        for i, r in enumerate(lst):
            r["rank_in_century"] = 1 + sum(1 for x in lst[:i] if x["score"] - r["score"] >= LEVEL)
        rows += lst
    cols = ["century", "rank_in_century", "id", "name", "name_de", "born", "died", "sex", "cont", "window_n"] + list(names) + \
           ["pct_" + n for n in names] + ["score", "note"]
    path = os.path.join(ROOT, "results", f"hist_{field}_v1.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows + [r for r in out if r["score"] == "" or r["note"]]:
            w.writerow(r)
    print(f"{field}: {len(pop)} persons ({dropped} left out, coarse dates), {len(rows)} ranked -> {os.path.relpath(path, ROOT)}")
    return by_c, names


if __name__ == "__main__":
    for f in sys.argv[1:] or ["physics", "mathematics", "painting"]:
        by_c, names = score(f)
        for c in sorted(by_c):
            top = sorted(by_c[c], key=lambda r: -r["score"])[:5]
            print(f"  {c}s (n={len(by_c[c])}): " + "; ".join(f"{r['name']} {r['score']:.1f} ({r[names[0]]}/{r[names[1]]})" for r in top))
