"""Historical figures H1.3: paintings from the museums' own open data (CC0), not Wikidata's copy of the collections.

Reads the open-access dumps of the two museums whose data link each artist to Wikidata, so a work is matched to a
person by that link and never by name:
  - Metropolitan Museum of Art: MetObjects.csv, https://github.com/metmuseum/openaccess (CC0)
  - National Gallery of Art: objects.csv, objects_constituents.csv, constituents.csv,
    https://github.com/NationalGalleryOfArt/opendata (CC0)
A work counts when the museum classifies it as a painting (Met: "Paintings"; NGA: "Painting") and names the person
as its artist without a qualifier that gives the work to someone else (after, copy, workshop, studio, circle,
follower, school, style, manner, formerly attributed). "Attributed to" counts: it is the museum's attribution.
The Art Institute of Chicago and the Cleveland Museum of Art publish their data without a Wikidata link for artists,
the Rijksmuseum's data service does not answer from the workspace; for these three Wikidata's record stays (RULES H1.3).

Usage: python3 -I scripts/hist_museums.py <dir with MetObjects.csv, objects.csv, objects_constituents.csv, constituents.csv>
Writes data/raw/hist/painting_museum_own.json: rows {"c": person QID, "m": museum QID, "w": museum object id}.
"""
import csv, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MET, NGA = "Q160236", "Q214867"
OTHER = re.compile(r"after|copy|workshop|studio|circle|follower|school|style|manner|formerly|imitator|pupil|inscri|"
                   r"calligraph|frame|underpaint|traditionally", re.I)


def qid(url):
    m = re.search(r"Q\d+$", (url or "").strip())
    return m.group(0) if m else ""


def met(path, pop):
    rows = set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            if x["Classification"] != "Paintings":
                continue
            ids, pre = x["Artist Wikidata URL"].split("|"), x["Artist Prefix"].split("|")
            for k, u in enumerate(ids):
                c = qid(u)
                if c in pop and not OTHER.search(pre[k] if k < len(pre) else ""):
                    rows.add((c, MET, "met:" + x["Object ID"]))
    return rows


def nga(d, pop):
    wd = {}
    with open(os.path.join(d, "constituents.csv"), newline="") as f:
        for x in csv.DictReader(f):
            c = qid(x.get("wikidataid"))
            if c in pop:
                wd[x["constituentid"]] = c
    paint = set()
    with open(os.path.join(d, "objects.csv"), newline="") as f:
        for x in csv.DictReader(f):
            if x["classification"] == "Painting":
                paint.add(x["objectid"])
    rows = set()
    with open(os.path.join(d, "objects_constituents.csv"), newline="") as f:
        for x in csv.DictReader(f):
            if (x["objectid"] in paint and x["constituentid"] in wd and x["roletype"] == "artist"
                    and x["role"] in ("artist", "painter") and not OTHER.search(x["prefix"])):
                rows.add((wd[x["constituentid"]], NGA, "nga:" + x["objectid"]))
    return rows


if __name__ == "__main__":
    d = sys.argv[1]
    pop = {p["id"] for p in json.load(open(os.path.join(ROOT, "data", "raw", "hist", "painting_pop.json")))}
    rows = met(os.path.join(d, "MetObjects.csv"), pop) | nga(d, pop)
    out = [{"c": c, "m": m, "w": w} for c, m, w in sorted(rows)]
    with open(os.path.join(ROOT, "data", "raw", "hist", "painting_museum_own.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, sort_keys=True, indent=0)
    for m in (MET, NGA):
        n = [r for r in out if r["m"] == m]
        print(m, len(n), "paintings,", len({r["c"] for r in n}), "painters")
