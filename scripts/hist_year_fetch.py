"""Fetch the raw data for H1.9, the century of the main work (RULES.md), and notable works (H1.5) for every ranked person,
from the Wikidata Query Service (CC0).

The workspace cannot reach the service; run this on a machine that can (python3 scripts/hist_year_fetch.py).
Reads results/hist_<field>_v1.csv and results/hist_<field>_idea_v1.csv. Writes
- data/raw/hist/idea_dates.json: per biggest-idea item (H1.7) the dates of discovery (P575), publication (P577)
  and inception (P571) with their precision;
- data/raw/hist/notable_works_more.json: notable works (P800) for ranked persons not yet in notable_works.json,
  same row format [work id, en, de, mul, sitelinks], top 3 by sitelinks.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hist_fetch import EP, UA, OUT

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATE_PROPS = ("P575", "P577", "P571")


def q(s, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(EP, data=urllib.parse.urlencode({"query": s, "format": "json"}).encode(),
                                         headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(req, timeout=180))["results"]["bindings"]  # nosec B310  -- fixed https address only
        except Exception as e:
            print("  retry", k + 1, type(e).__name__, str(e)[:80], file=sys.stderr); time.sleep(15 * (k + 1))
    raise SystemExit("query failed")


def qid(v):
    return v["value"].rsplit("/", 1)[-1]


def chunks(xs, n):
    xs = sorted(xs)
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def rd(name):
    return list(csv.DictReader(open(os.path.join(ROOT, "results", name + ".csv"), encoding="utf-8")))


def year(t):
    """Wikidata time literal ('1905-01-01T00:00:00Z', '-0300-...') -> year as int."""
    s = t["value"]
    neg = s.startswith("-")
    return -int(s.lstrip("+-").split("-")[0]) if neg else int(s.lstrip("+-").split("-")[0])


def main():
    items = {r["idea"] for f in ("physics", "mathematics", "painting") for r in rd(f"hist_{f}_idea_v1") if r["idea"]}
    dates = {}
    for i, ch in enumerate(chunks(items, 250)):
        vals = " ".join("wd:" + x for x in ch)
        for p in DATE_PROPS:
            for r in q(f"SELECT ?x ?t ?pr WHERE {{ VALUES ?x {{ {vals} }} ?x p:{p}/psv:{p} ?v. "
                       f"?v wikibase:timeValue ?t; wikibase:timePrecision ?pr. }}"):
                dates.setdefault(qid(r["x"]), {}).setdefault(p, []).append([year(r["t"]), int(r["pr"]["value"])])
        print("dates", i + 1, len(dates), file=sys.stderr)
    json.dump({"_source": f"Wikidata (CC0), fetched {time.strftime('%Y-%m-%d')} by scripts/hist_year_fetch.py (RULES H1.9). "
                          "Item -> property -> [year, precision]; precision 9 = year, 10 = month, 11 = day.",
               "dates": dates}, open(os.path.join(OUT, "idea_dates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    have = set(json.load(open(os.path.join(OUT, "notable_works.json"), encoding="utf-8"))["works"])
    persons = {r["id"] for f in ("physics", "mathematics", "painting") for r in rd(f"hist_{f}_v1") if r["rank_in_century"]}
    persons |= {r["id"] for r in rd("hist_breadth_v1")}
    works = {}
    for i, ch in enumerate(chunks(persons - have, 200)):
        vals = " ".join("wd:" + x for x in ch)
        for r in q(f"SELECT ?p ?w ?sl ?en ?de ?mul WHERE {{ VALUES ?p {{ {vals} }} ?p wdt:P800 ?w. ?w wikibase:sitelinks ?sl. "
                   'OPTIONAL { ?w rdfs:label ?en FILTER(lang(?en)="en") } OPTIONAL { ?w rdfs:label ?de FILTER(lang(?de)="de") } '
                   'OPTIONAL { ?w rdfs:label ?mul FILTER(lang(?mul)="mul") } }'):
            g = lambda k, r=r: r[k]["value"] if k in r else ""
            if g("en") or g("de") or g("mul"):
                works.setdefault(qid(r["p"]), {})[qid(r["w"])] = [qid(r["w"]), g("en"), g("de"), g("mul"), int(g("sl"))]
        print("works", i + 1, len(works), file=sys.stderr)
    out = {p: sorted(W.values(), key=lambda w: -w[4])[:5] for p, W in works.items()}
    json.dump({"_source": f"Wikidata P800 (notable work), CC0. Fetched {time.strftime('%Y-%m-%d')} by scripts/hist_year_fetch.py "
                          "for ranked persons not in notable_works.json. Row: [work id, en, de, mul, sitelinks].",
               "queried": sorted(persons - have), "works": out},
              open(os.path.join(OUT, "notable_works_more.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
