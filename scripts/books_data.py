"""AllTimePeak.com books (rule B1.0, RULES.md section Books): writes results/books_b1.csv from the Wikidata snapshot
data/raw/books/books_wikidata_<date>.json (retrieved 2026-12-13 through the Wikidata API in a browser; the build container
cannot reach wikidata.org) and the two fixed tables data/raw/books/excluded.csv (candidates that are not books, with reason)
data/raw/books/years.csv (missing or wrong years, with source) and data/raw/books/volumes.csv (volumes of\neach series, with source).
Usage: python3 scripts/books_data.py"""
import csv, json, re

RAW = "data/raw/books/books_wikidata_2026-12-13.json"
NOT_LANG = re.compile(r"^(commons|species|wikidata|meta|mediawiki|sources|outreach|wikimania|incubator|simple|wikifunctions)wiki$")
SERIES = {"Q1667921", "Q277759", "Q13593966", "Q47068459", "Q614101", "Q17710986", "Q7725310"}   # B2 series classes
# B2: classes that are not books (Bible books and letters are parts, not wholes; laws, treaties, comics, fairy tales ...)
OUT_CLASS = {"Q1691434", "Q1414472", "Q79700418", "Q7755", "Q14406742", "Q2831984", "Q699", "Q1002697", "Q13418847", "Q3297186",
             "Q3331189", "Q21198342", "Q7397", "Q5185279", "Q49084", "Q49848"}
PART_CLASS = {"Q29154430", "Q215495"}   # biblical book, epistle: always parts of the Bible
EPOCHS = [(-99999, 499, "0"), (500, 1499, "500"), (1500, 1799, "1500"), (1800, 1899, "1800"), (1900, 1949, "1900"),
          (1950, 1999, "1950"), (2000, 9999, "2000")]


def wp(e):
    return sum(1 for s in e["s"] if s.endswith("wiki") and not NOT_LANG.match(s))


def year_of(e):
    for p in ("P577", "P571", "P1191"):
        ys = [int(t[:t.index("-", 1)]) for t in e.get(p, []) if t and t[0] in "+-"]
        if ys:
            return min(ys)


def epoch(y):
    return next(k for a, b, k in EPOCHS if a <= y <= b)


def main():
    d = json.load(open(RAW, encoding="utf-8"))
    E, A = d["ent"], {**d["ref"], **d["ent"]}
    excl = {r["id"]: r["reason"] for r in csv.DictReader(open("data/raw/books/excluded.csv", encoding="utf-8"))}
    fix = {r["id"]: r for r in csv.DictReader(open("data/raw/books/years.csv", encoding="utf-8"))}
    vol = {r["id"]: r for r in csv.DictReader(open("data/raw/books/volumes.csv", encoding="utf-8"))}
    lab = lambda i, l: (A.get(i) or {"l": {}})["l"].get(l) or (A.get(i) or {"l": {}})["l"].get("mul") or \
        (A.get(i) or {"l": {}})["l"].get("en") or i
    cand = {i: e for i, e in E.items() if i not in excl and not set(e["P31"]) & OUT_CLASS}
    is_series = lambda i: vol[i]["list"] == "series" if i in vol else bool(set(cand[i]["P31"]) & SERIES)

    def whole(i, seen=()):
        """B2: a part folds into the nearest whole that is a candidate single book (never into a series or an excluded group)."""
        for p in cand[i]["P361"]:
            if p in cand and p != i and p not in seen and not is_series(p):
                return whole(p, seen + (i,)) or p
        return None

    authors = lambda e: [a for a in e["P50"] if "Q5" in A.get(a, {}).get("P31", [])][:2]   # people only ("various authors" is not a name)

    rows = []
    for i, e in cand.items():
        w = whole(i)
        if set(e["P31"]) & PART_CLASS and not w:
            w = "Q1845"
        y, src = year_of(e), "wikidata"
        if i in fix:
            y, src = int(fix[i]["year"]), fix[i]["kind"]
        kind = "series" if is_series(i) else "single"
        vols = ""
        if kind == "series":   # B2: number of volumes from the fixed table (Wikidata's "has part" mixes in prologues and appendices)
            assert i in vol, ("series without volume count", i, lab(i, "en"))
            vols = int(vol[i]["volumes"])
            ys = [year_of(A[p]) for p in e["P527"] if p in A and year_of(A[p]) is not None]
            if ys and i not in fix:   # a series takes the year of its first volume
                y = min(ys + ([y] if y is not None else []))
        ser = next((s for s in e["P179"] if s in cand and is_series(s)), "")
        rows.append({"id": i, "list": kind, "title_de": lab(i, "de"), "title_en": lab(i, "en"), "year": "" if y is None else y,
                     "year_source": src if y is not None else "", "epoch": epoch(y) if y is not None else "", "wikipedias": wp(e),
                     "volumes": vols, "series": ser, "folded_into": w or "",
                     "author_de": "; ".join(lab(a, "de") for a in authors(e)), "author_en": "; ".join(lab(a, "en") for a in authors(e))})
    rows.sort(key=lambda r: (-r["wikipedias"], r["id"]))
    for kind in ("single", "series"):
        for ep in [k for _, _, k in EPOCHS]:
            r_ = [r for r in rows if r["list"] == kind and r["epoch"] == ep and not r["folded_into"]]
            for n, r in enumerate(r_, 1):
                r["rank"] = n
    for r in rows:
        r.setdefault("rank", "")
    with open("results/books_b1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    rows = main()
    for kind in ("single", "series"):
        for _, _, ep in EPOCHS:
            top = [r for r in rows if r["list"] == kind and r["epoch"] == ep and r["rank"] != "" and r["rank"] <= 6]
            print(kind, ep, " | ".join(f"{r['title_de']} {r['wikipedias']} ({r['year']}{', ' + str(r['volumes']) + ' Bd.' if r['volumes'] else ''})" for r in top))
    print("undated, not ranked:", [(r["title_de"], r["wikipedias"]) for r in rows if r["epoch"] == "" and not r["folded_into"]][:15])
    print("folded:", len([r for r in rows if r["folded_into"]]))
