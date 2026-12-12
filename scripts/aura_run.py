"""Legacy, block Aura = reach (RULES v1.57, renamed v1.58a): aura = (ln L - mean ln L of the field's ranked athletes) / their spread, L = Wikipedia language editions.
Input: newest data/raw/legacy/reach_*.tsv. Output: results/aura_reach_v1.csv. Usage: python3 scripts/aura_run.py"""
import csv, glob, math
from statistics import mean, pstdev


def main():
    src = sorted(glob.glob("data/raw/legacy/reach_*.tsv"))[-1]
    rows = [r for r in csv.DictReader((l for l in open(src, encoding="utf-8") if not l.startswith("#")), delimiter="\t")]
    by = {}
    for r in rows:
        if r["editions"] and r["human"] == "yes":
            by.setdefault(r["field"], []).append(r)
    out = []
    for f, rs in by.items():
        ln = [math.log(int(r["editions"])) for r in rs]
        mu, sd = mean(ln), pstdev(ln) or 1.0
        for r, x in zip(rs, ln, strict=False):
            out.append({"player": r["player"], "field": f, "editions": int(r["editions"]), "aura": round((x - mu) / sd, 2),
                        "field_median_editions": sorted(int(q["editions"]) for q in rs)[len(rs) // 2], "article": r["article"]})
    out.sort(key=lambda r: (-r["aura"], -r["editions"], r["player"]))
    for i, r in enumerate(out, 1):
        r["rank"] = i
    cols = ["rank", "player", "field", "aura", "editions", "field_median_editions", "article"]
    with open("results/aura_reach_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(out)
    gaps = [(r["field"], r["player"]) for r in rows if not r["editions"] or r["human"] != "yes"]
    print("source", src, "| athletes with a value", len(out), "| gaps", len(gaps), gaps[:12])
    print("by aura:", [(r["player"], r["aura"], r["editions"]) for r in out[:15]])
    print("by editions:", [(r["player"], r["editions"]) for r in sorted(out, key=lambda r: -r["editions"])[:15]])


if __name__ == "__main__":
    main()
