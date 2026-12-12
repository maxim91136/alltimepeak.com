"""Coverage test for the planned area "Historische Figuren" (Steve 10.12.2026: go).

Counts only, no names, no ranking: per field and century of birth, how many dead persons (death year <= 2000, birth
year known) Wikidata holds, and how many of them each planned pillar reaches at all. Decides which fields carry
before any rule is written. Source: Wikidata Query Service (CC0). Output: results/hist_coverage_v0.csv.
Usage: python3 scripts/hist_coverage.py
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

EP = "https://query.wikidata.org/sparql"
UA = "AllTimePeak-coverage-test/0.1 (https://alltimepeak.com; kontakt@dreierlabs.com)"
FIELDS = {"physics": "wd:Q169470", "mathematics": "wd:Q170790", "composition": "wd:Q36834", "painting": "wd:Q1028181"}
OPEN_MUSEUMS = "wd:Q160236 wd:Q214867 wd:Q239303 wd:Q657415 wd:Q190804"   # Met, NGA, Art Institute Chicago, Cleveland, Rijksmuseum
PILLARS = {
    "all": "",
    "eponym_P138": "FILTER EXISTS { ?x wdt:P138 ?p }",
    "students_P184": "FILTER EXISTS { ?x wdt:P184 ?p }",
    "influenced_P737": "FILTER EXISTS { ?x wdt:P737 ?p }",
    "teacher_of_P1066": "FILTER EXISTS { ?x wdt:P1066 ?p }",
    "openalex_id": "FILTER EXISTS { ?p wdt:P10283 ?o }",
    "musicbrainz_id": "FILTER EXISTS { ?p wdt:P434 ?o }",
    "rism_id": "FILTER EXISTS { ?p wdt:P5504 ?o }",
    "open_museum_work": f"FILTER EXISTS {{ ?w wdt:P170 ?p; wdt:P195 ?m. VALUES ?m {{ {OPEN_MUSEUMS} }} }}",
}
USE = {"physics": ["all", "eponym_P138", "students_P184", "influenced_P737", "teacher_of_P1066", "openalex_id"],
       "mathematics": ["all", "eponym_P138", "students_P184", "influenced_P737", "teacher_of_P1066", "openalex_id"],
       "composition": ["all", "musicbrainz_id", "rism_id", "influenced_P737", "teacher_of_P1066"],
       "painting": ["all", "open_museum_work", "influenced_P737", "teacher_of_P1066"]}


def q(sparql, tries=3):
    url = EP + "?" + urllib.parse.urlencode({"query": sparql, "format": "json"})
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(req, timeout=90))["results"]["bindings"]  # nosec B310  -- fixed https addresses only
        except Exception as e:
            print("  retry", k + 1, type(e).__name__, str(e)[:80], file=sys.stderr); time.sleep(65)
    return None


def main():
    """One query per field (the service allows about one request a minute from here): all pillars as flags per person."""
    rows = []
    for f, occ in FIELDS.items():
        pls = [p for p in USE[f] if p != "all"]
        binds = "\n".join(f"BIND(IF(EXISTS {{ {PILLARS[p].replace('FILTER EXISTS', '', 1).strip()} }},1,0) AS ?f{k})" for k, p in enumerate(pls))
        sums = " ".join(f"(SUM(?f{k}) AS ?s{k})" for k in range(len(pls)))
        s = f"""SELECT ?c (COUNT(?p) AS ?all) {sums} WHERE {{
          {{ SELECT ?p (MIN(YEAR(?b)) AS ?by) WHERE {{ ?p wdt:P106 {occ}; wdt:P569 ?b; wdt:P570 ?d. FILTER(YEAR(?d) <= 2000) }} GROUP BY ?p }}
          FILTER(BOUND(?by)) BIND(FLOOR(?by/100) AS ?c) {binds} }} GROUP BY ?c"""
        res = q(s)
        if res is None:
            print(f, "TIMEOUT"); rows.append([f, "all", "", "timeout"]); time.sleep(65); continue
        for r in res:
            if "c" not in r: continue
            c = int(float(r["c"]["value"]))
            rows.append([f, "all", c, int(r["all"]["value"])])
            for k, p in enumerate(pls):
                rows.append([f, p, c, int(float(r[f"s{k}"]["value"]))])
        print(f, "persons", sum(int(r["all"]["value"]) for r in res if "c" in r))
        time.sleep(65)
    os.makedirs("results", exist_ok=True)
    with open("results/hist_coverage_v0.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["field", "pillar", "birth_century", "persons"]); w.writerows(sorted(rows, key=lambda r: (r[0], r[1], str(r[2]))))


if __name__ == "__main__":
    main()
