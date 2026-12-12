"""Legacy index (RULES v1.58a-v1.61): Aura (Wikipedia language editions) and Impact (English articles linking to the athlete),
each corrected for era by year of birth (one straight line over all ranked athletes) and scaled half inside the sport, half worldwide.
Input (RULES v1.80): data/raw/legacy/multi_2026-12-08.tsv (Wikidata sitelinks, birth, links in ten Wikipedias). Output: results/legacy_v1.csv. Usage: python3 scripts/legacy_run.py"""
import csv, glob, math
from statistics import mean, pstdev


def read(pat):
    src = sorted(glob.glob(pat))[-1]
    lines = [l.rstrip("\n").split("\t") for l in open(src, encoding="utf-8") if not l.startswith("#")]
    return src, [dict(zip(lines[0], l, strict=False)) for l in lines[1:]]


def line_fit(xs, ys):
    mx, my = mean(xs), mean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=False)) / sum((x - mx) ** 2 for x in xs)
    return b, my - b * mx


def z(vals):
    m, s = mean(vals), pstdev(vals)
    return [(v - m) / s for v in vals]


def scale(rows, key):
    """Half against the field's ranked athletes, half against all (v1.58, v1.59)."""
    world = dict(zip(range(len(rows)), z([r[key] for r in rows]), strict=False))
    sport = {}
    for f in {r["field"] for r in rows}:
        idx = [i for i, r in enumerate(rows) if r["field"] == f]
        for i, v in zip(idx, z([rows[i][key] for i in idx]), strict=False):
            sport[i] = v
    return sport, world


MULTI = "data/raw/legacy/multi_2026-12-08.tsv"   # RULES v1.80 point 6


def main():
    """RULES v1.80: Aura = Wikipedia language editions (Wikidata sitelinks); Impact = weighted log links over the ten Wikipedias with the
    most active editors; year of birth from Wikidata; the scale and the era line use the ranked athletes of admitted fields only."""
    lines = [l.rstrip("\n") for l in open(MULTI, encoding="utf-8")]
    wl = dict(x.split("=") for x in next(l for l in lines if l.startswith("# Active editors")).split(": ", 1)[1].split())
    hdr = next(l for l in lines if l.startswith("field\t")).split("\t")
    langs = [c[6:] for c in hdr if c.startswith("links_")]
    w = {l: math.sqrt(int(wl[l])) for l in langs}
    s1 = s2 = MULTI
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from legacy_multi_fetch import athletes   # RULES v1.80 point 3: the ranked athletes of admitted fields, nobody else
    keep = {(f, p) for f, p, _, _ in athletes()}
    rows = []
    for l in lines:
        if l.startswith("#") or l.startswith("field\t"):
            continue
        r = dict(zip(hdr, l.split("\t"), strict=False))
        if (r["field"], r["player"]) not in keep:
            continue
        if r["status"] != "ok" or not r["editions"] or not r["born"]:
            continue   # K6: no Wikidata item, no article or no year of birth = gap
        imp = sum(w[x] * math.log(1 + int(r["links_" + x] or 0)) for x in langs) / sum(w.values())
        rows.append({"player": r["player"], "field": r["field"], "born": int(r["born"]), "editions": int(r["editions"]),
                     "links": int(r["links_en"] or 0), "lnL": math.log(int(r["editions"])), "lnI": imp,
                     **{"links_" + x: int(r["links_" + x] or 0) for x in langs}})
    born = [r["born"] for r in rows]
    fit = {}
    for k in ("lnL", "lnI"):
        b, a = line_fit(born, [r[k] for r in rows])
        fit[k] = (b, a)
        for r in rows:
            r[k + "_c"] = r[k] - (a + b * r["born"])           # v1.60 era correction
    for var, sfx in (("", "_c"), ("_raw", "")):
        aS, aW = scale(rows, "lnL" + sfx)
        iS, iW = scale(rows, "lnI" + sfx)
        for i, r in enumerate(rows):
            aura = (aS[i] + aW[i]) / 2
            impact = (iS[i] + iW[i]) / 2
            r["legacy" + var] = round((aura + impact) / 2, 3)
            if not var:
                r.update(aura=round(aura, 3), impact=round(impact, 3), aura_sport=round(aS[i], 2), aura_world=round(aW[i], 2),
                         impact_sport=round(iS[i], 2), impact_world=round(iW[i], 2))
    rows.sort(key=lambda r: (-r["legacy"], r["player"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    cols = ["rank", "player", "field", "legacy", "aura", "impact", "aura_sport", "aura_world", "impact_sport", "impact_world",
            "legacy_raw", "born", "editions", "links"] + ["links_" + x for x in langs]
    with open("results/legacy_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print("sources", s1, s2, "| athletes", len(rows), "| era slope per decade: languages x%.2f, links x%.2f"
          % (math.exp(10 * fit["lnL"][0]), math.exp(10 * fit["lnI"][0])))
    for r in rows[:20]:
        print(r["rank"], r["player"], r["field"], r["legacy"], "aura", r["aura"], "impact", r["impact"], "raw", r["legacy_raw"])


if __name__ == "__main__":
    main()
