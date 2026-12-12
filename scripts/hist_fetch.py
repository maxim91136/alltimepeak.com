"""Fetch the raw data for Historical figures H1.0 (RULES.md, approved 2026-12-10) from Wikidata (CC0).

Writes one JSON file per query to data/raw/hist/. Nothing is ranked here; hist_score.py computes.
Usage: python3 scripts/hist_fetch.py [physics|mathematics|painting ...]
"""
import json, os, sys, time, urllib.parse, urllib.request

EP = "https://query.wikidata.org/sparql"
UA = "AllTimePeak-hist/0.1 (https://alltimepeak.com; kontakt@dreierlabs.com)"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "hist")
OCC = {"physics": "Q169470", "mathematics": "Q170790", "composition": "Q36834", "painting": "Q1028181"}
# Concept types for "named concepts" (RULES H1.0, fixed before counting): an item counts if it is an instance of
# one of these classes or of a subclass of them.
CONCEPT_TYPES = {
    "Q408891": "scientific law", "Q214070": "physical law", "Q65943": "theorem", "Q319141": "conjecture",
    "Q11345": "equation", "Q976981": "formula", "Q47574": "unit of measurement", "Q173227": "physical constant",
    "Q186509": "mathematical constant", "Q1293220": "physical phenomenon", "Q7189598": "physical effect",
    "Q246672": "mathematical object", "Q748349": "mathematical structure", "Q24034552": "mathematical concept",
    "Q8366": "algorithm",
}
# A concept counts only in its own field ("a concept of the field", RULES H1.0). Equations sit in both.
FIELD_TYPES = {
    "physics": {"Q408891", "Q214070", "Q11345", "Q47574", "Q173227", "Q1293220", "Q7189598"},
    "mathematics": {"Q65943", "Q319141", "Q11345", "Q976981", "Q186509", "Q246672", "Q748349", "Q24034552", "Q8366"},
}
MUSEUMS = {"Q160236": "Metropolitan Museum of Art", "Q214867": "National Gallery of Art", "Q239303": "Art Institute of Chicago",
           "Q657415": "Cleveland Museum of Art", "Q190804": "Rijksmuseum"}
OUT_P31 = "wd:Q4271324 wd:Q13002315 wd:Q15632617 wd:Q95074"   # mythical character, legendary figure, fictional human, fictional character


def q(s, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(EP, data=urllib.parse.urlencode({"query": s, "format": "json"}).encode(),
                                         headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(req, timeout=150))["results"]["bindings"]  # nosec B310  -- fixed https addresses only
        except Exception as e:
            print("  retry", k + 1, type(e).__name__, str(e)[:90], file=sys.stderr); time.sleep(30 * (k + 1))
    raise SystemExit("query failed")


def v(r, k):
    x = r.get(k, {}).get("value")
    return x.rsplit("/", 1)[-1] if x and x.startswith("http://www.wikidata.org/entity/") else x


def save(name, rows):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        json.dump(rows, f, ensure_ascii=False, sort_keys=True, indent=0)
    print(name, len(rows))


def population(field, max_birth=None):
    if max_birth:   # large population: fetch in birth-year slices so each query stays under the service limit
        rows = []
        cuts = [-5000, 1400, 1500, 1550, 1600, 1650, 1700, 1750, max_birth]
        for lo, hi in zip(cuts, cuts[1:], strict=False):
            rows += _pop(field, f"FILTER(YEAR(?b) >= {lo} && YEAR(?b) < {hi})", hi); time.sleep(5)
        uniq = {}
        for r in rows:   # a person with two birth dates can fall into two slices: keep the earliest
            if r["id"] not in uniq or r["by"] < uniq[r["id"]]["by"]: uniq[r["id"]] = r
        save(f"{field}_pop", sorted(uniq.values(), key=lambda r: r["id"]))
    else:
        save(f"{field}_pop", _pop(field, "", None))


def _pop(field, lim, max_birth):
    occ = OCC[field]
    s = f"""SELECT ?p (MIN(YEAR(?b)) AS ?by) (MIN(YEAR(?d)) AS ?dy) (SAMPLE(?g) AS ?sex)
      (SAMPLE(?le) AS ?en) (SAMPLE(?ld) AS ?de) (GROUP_CONCAT(DISTINCT ?ct; separator=" ") AS ?cont) WHERE {{
      ?p wdt:P106 wd:{occ}; wdt:P31 wd:Q5; wdt:P569 ?b; wdt:P570 ?d. {lim}
      FILTER NOT EXISTS {{ ?p wdt:P31 ?bad. VALUES ?bad {{ {OUT_P31} }} }}
      OPTIONAL {{ ?p wdt:P21 ?g }}
      OPTIONAL {{ ?p rdfs:label ?le FILTER(lang(?le)="en") }}
      OPTIONAL {{ ?p rdfs:label ?ld FILTER(lang(?ld)="de") }}
      OPTIONAL {{ ?p wdt:P27/wdt:P30 ?ct }}
    }} GROUP BY ?p HAVING (MIN(YEAR(?d)) <= 2000)"""
    rows = []
    for r in q(s):
        by = r.get("by", {}).get("value")
        if by is None: continue
        by = int(float(by))
        if max_birth and by >= max_birth: continue
        rows.append({"id": v(r, "p"), "by": by, "dy": int(float(r["dy"]["value"])), "sex": v(r, "sex"),
                     "en": v(r, "en"), "de": v(r, "de"), "cont": sorted(set(c.rsplit("/", 1)[-1] for c in (r["cont"]["value"] or "").split()))})
    print("  slice", lim, len(rows), file=sys.stderr)
    return rows


def concepts(field):
    """Items named after a person of the field (P138) whose type is in CONCEPT_TYPES (with subclasses)."""
    roots = " ".join("wd:" + k for k in CONCEPT_TYPES)
    s = f"""SELECT DISTINCT ?p ?x ?root WHERE {{
      ?p wdt:P106 wd:{OCC[field]}; wdt:P570 ?d. FILTER(YEAR(?d) <= 2000)
      ?x wdt:P138 ?p; wdt:P31 ?t. ?t wdt:P279* ?root. VALUES ?root {{ {roots} }} }}"""
    save(f"{field}_concepts", [{"p": v(r, "p"), "x": v(r, "x"), "root": v(r, "root")} for r in q(s)])


def students(field):
    """Doctoral advisor -> student pairs (P185, or P184 pointing back), both with the field's occupation."""
    occ = OCC[field]
    s = f"""SELECT DISTINCT ?a ?s WHERE {{
      ?a wdt:P106 wd:{occ}. ?s wdt:P106 wd:{occ}.
      {{ ?a wdt:P185 ?s }} UNION {{ ?s wdt:P184 ?a }} }}"""
    save(f"{field}_students", [{"a": v(r, "a"), "s": v(r, "s")} for r in q(s)])


def museum_works():
    """Works with a creator (P170) held (P195) by one of the five open collections; one query per museum."""
    rows = []
    for m in MUSEUMS:
        s = f"""SELECT DISTINCT ?w ?c WHERE {{ ?w wdt:P195 wd:{m}; wdt:P170 ?c. ?c wdt:P106 wd:{OCC['painting']} }}"""
        rows += [{"w": v(r, "w"), "c": v(r, "c"), "m": m} for r in q(s)]
        time.sleep(5)
    save("painting_museum_works", rows)


def museum_paintings():
    """Which works in the five collections are paintings (instance of painting Q3305213); H1.1: only these count."""
    rows = []
    for m in MUSEUMS:
        s = f"SELECT DISTINCT ?w WHERE {{ ?w wdt:P195 wd:{m}; wdt:P31 wd:Q3305213 }}"
        rows += [{"w": v(r, "w"), "m": m} for r in q(s)]
        time.sleep(5)
    save("painting_museum_paintings", rows)


if __name__ == "__main__":
    todo = sys.argv[1:] or ["physics", "mathematics", "painting"]
    for f in todo:
        if f in ("physics", "mathematics"):
            population(f); time.sleep(5); concepts(f); time.sleep(5); students(f); time.sleep(5)
        elif f == "painting":
            population(f, max_birth=1800); time.sleep(5); museum_works(); museum_paintings()
        elif f == "composition":
            population(f)
