"""Probe 2026-12-11: do reception signals in Wikidata (based on P144, inspired by P941, depicted in P180, derivative P4969, cited P2860, described by source P1343) set famous works apart from ordinary ones? Run from /tmp/h with q.py; output in docs/HIST_COVERAGE.md."""
from q import q
import time
famous="Q12418 Q128910 Q219831 Q379111 Q205921 Q500242 Q175036 Q45585 Q185372 Q151047 Q480 Q41567"
def sig(ids):
    vals=" ".join("wd:"+i for i in ids.split())
    s=f"""SELECT ?w ?wl
      (COUNT(DISTINCT ?a) AS ?based) (COUNT(DISTINCT ?b) AS ?insp) (COUNT(DISTINCT ?c) AS ?dep) (COUNT(DISTINCT ?d) AS ?deriv)
      (COUNT(DISTINCT ?e) AS ?cites) (COUNT(DISTINCT ?f) AS ?descr) (MIN(?fy) AS ?y0) (MAX(?fy) AS ?y1) WHERE {{
      VALUES ?w {{ {vals} }} OPTIONAL {{ ?w rdfs:label ?wl FILTER(lang(?wl)="en") }}
      OPTIONAL {{ ?a wdt:P144 ?w }} OPTIONAL {{ ?b wdt:P941 ?w }} OPTIONAL {{ ?c wdt:P180 ?w }}
      OPTIONAL {{ ?w wdt:P4969 ?d }} OPTIONAL {{ ?e wdt:P2860 ?w }}
      OPTIONAL {{ ?w wdt:P1343 ?f OPTIONAL {{ ?f wdt:P577 ?fd BIND(YEAR(?fd) AS ?fy) }} }} }} GROUP BY ?w ?wl"""
    for r in q(s):
        g=lambda k,r=r:r.get(k,{}).get("value","")
        print(f'{g("wl")[:38]:38} based {g("based"):>4} insp {g("insp"):>3} depicts {g("dep"):>3} deriv {g("deriv"):>3} cites {g("cites"):>4} descr {g("descr"):>3} {g("y0")}-{g("y1")}')
print("FAMOUS");sig(famous)
# comparison: other works by Leonardo and Rembrandt, and random paintings in Rijksmuseum/Met
cmp=q("""SELECT ?w WHERE { { SELECT ?w WHERE { ?w wdt:P170 wd:Q762; wdt:P31 wd:Q3305213 } LIMIT 8 } UNION
 { SELECT ?w WHERE { ?w wdt:P170 wd:Q5598; wdt:P31 wd:Q3305213 } LIMIT 8 } UNION
 { SELECT ?w WHERE { ?w wdt:P195 wd:Q190804; wdt:P31 wd:Q3305213 } LIMIT 8 } }""")
ids=" ".join(r["w"]["value"].split("/")[-1] for r in cmp)
time.sleep(3);print("COMPARISON (other Leonardo, other Rembrandt, random Rijksmuseum)");sig(ids)
