"""Historical figures H1.7 (RULES.md): the biggest idea as its own list. Display only; hist_score.py is not touched.

Per person the strongest own idea: a Wikidata item that names the person as discoverer or inventor (P61), author or
creator (P50, P170), or is a concept of the field named after the person (P138, H1.1 field types without units of
measurement, H1.2 exclusions). Items whose type reaches the H1.2 exclusion classes and P61 finds were removed when
fetching (data/raw/hist/idea_<field>.json, Wikidata CC0, fetched 2026-12-11 through Steve's browser).
Value: Wikimedia sitelinks of that item. Compared with contemporaries exactly as H1.1 (share behind, ties half,
window +-50 years, at least 30 persons, no idea = not ranked).
Output: results/hist_<field>_idea_v1.csv
Usage: python3 scripts/hist_idea.py [field ...]
"""
import bisect, csv, json, os, sys
from collections import defaultdict

ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "data", "raw", "hist")
sys.path.insert(0, os.path.dirname(__file__))
from hist_fetch import FIELD_TYPES
from hist_score import WIN, MIN_N, LEVEL, dates_ok, share_behind, load, entrants

UNIT = "Q47574"   # unit of measurement: an honour given by others, not the person's idea (H1.7 point 2)
NOT_IDEA = {"Q2133344", "Q40218", "Q26529"}   # space mission, spacecraft, space probe named after someone (H1.7 point 7)
SOFTWARE = "Q7397"   # software named after someone counts only through authorship (P170/P50), not its name (H1.7 point 7)


def concepts(field):
    """Concepts of the field named after someone, as in hist_score.pillars, without items that are only units."""
    if field not in FIELD_TYPES:
        return set()
    from hist_breadth import EXCLUDE
    ctypes, excl = load("concept_types"), load("concept_type_excluded")
    bad = {x for x, ts in ctypes.items() if any(set(excl.get(t, [])) & set(EXCLUDE) for t in ts)}
    roots = defaultdict(set)
    for r in load(f"{field}_concepts"):
        if r["root"] in FIELD_TYPES[field] and r["x"] not in bad:
            roots[(r["p"], r["x"])].add(r["root"])
    ct, anc = load("concept_types"), load("breadth_anc_types")
    soft = {x for x, ts in ct.items() if any(t == SOFTWARE or SOFTWARE in anc.get(t, []) for t in ts)}
    return {k for k, rs in roots.items() if rs != {UNIT} and not set(ct.get(k[1], [])) & NOT_IDEA and k[1] not in soft}


def ideas(field):
    """Person -> (sitelinks, item, how) of the strongest idea."""
    raw = load(f"idea_{field}")
    wrong = {(c["person"], c["idea"]) for c in load("idea_corrections")["pairs"]}   # H1.8 point 7
    best = {p: (v[1], v[0], v[2]) for p, v in raw["best"].items() if (p, v[0]) not in wrong}
    ok = concepts(field)
    for p, x, s in raw.get("p138", []):
        if (p, x) in ok and (p, x) not in wrong and s > best.get(p, (0,))[0]:
            best[p] = (s, x, "P138")
    return best


def score(field):
    raw = load(f"{field}_pop")
    known = {p["id"] for p in raw}
    raw += [p for p in entrants(field) if p["id"] not in known]   # H1.6: physics entrants without the occupation
    pop = sorted((p for p in raw if dates_ok(p["by"], p["dy"])), key=lambda p: p["by"])
    mul = load("labels_mul")
    lab = load("idea_labels")
    lab.update({k: v["labels"] for k, v in load("idea_label_fixes").items() if not k.startswith("_")})
    best = ideas(field)
    val = {p["id"]: best.get(p["id"], (0, "", ""))[0] for p in pop}
    years = [p["by"] for p in pop]
    out = []
    for p in pop:
        lo, hi = bisect.bisect_left(years, p["by"] - WIN), bisect.bisect_right(years, p["by"] + WIN)
        win = pop[lo:hi]
        s, x, how = best.get(p["id"], (0, "", ""))
        L = lab.get(x, ["", "", ""])
        row = {"id": p["id"], "name": p["en"] or mul.get(p["id"]) or p["de"] or p["id"],
               "name_de": p["de"] or mul.get(p["id"]) or p["en"] or p["id"], "born": p["by"], "died": p["dy"],
               "century": (p["by"] // 100) * 100, "window_n": len(win), "sitelinks": s, "idea": x, "how": how,
               "idea_en": L[0] or L[2] or L[1], "idea_de": L[1] or L[2] or L[0], "pct_idea": "", "note": ""}
        if len(win) < MIN_N:
            row["note"] = "early period, too few recorded contemporaries"
        else:
            row["pct_idea"] = round(share_behind(s, sorted(val[w["id"]] for w in win)), 2)
            if not s:
                row["note"] = "no counted idea"
        out.append(row)
    by_c = defaultdict(list)
    for r in out:
        if r["pct_idea"] != "" and not r["note"]:
            by_c[r["century"]].append(r)
    rows = []
    for c in sorted(by_c):
        lst = sorted(by_c[c], key=lambda r: (-r["pct_idea"], -r["sitelinks"]))
        for i, r in enumerate(lst):
            r["rank_in_century"] = 1 + sum(1 for y in lst[:i] if y["pct_idea"] - r["pct_idea"] >= LEVEL)
        rows += lst
    cols = ["century", "rank_in_century", "id", "name", "name_de", "born", "died", "window_n", "idea", "idea_en",
            "idea_de", "how", "sitelinks", "pct_idea", "note"]
    path = os.path.join(ROOT, "results", f"hist_{field}_idea_v1.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"{field}: {len(pop)} persons, {len(rows)} ranked by their biggest idea -> {os.path.relpath(path, ROOT)}")
    return by_c


if __name__ == "__main__":
    for f in sys.argv[1:] or ["physics", "mathematics", "painting"]:
        by_c = score(f)
        for c in sorted(by_c):
            top = sorted(by_c[c], key=lambda r: -r["pct_idea"])[:3]
            print(f"  {c}s: " + "; ".join(f"{r['name']} – {r['idea_en']} {r['sitelinks']}" for r in top))
