"""Historical figures, universal minds (breadth list), RULES H1.2 field table.

Traces (hobby rule, H1.0 (d)): notable work (P800), discovery or invention (P61), concept named after the person
(P138, concept types only). Each trace goes to exactly one of 16 fields:
  1. by the type of the trace (instance of, with subclasses), first matching field in PRIORITY order;
  2. a written work without such a type: by its main subject (P921, the subject or what it is a subclass or part of);
  3. without a subject: fiction, poetry or drama genre (P136) -> literature; otherwise the trace is not assigned.
The occupation is never used (stricter than "last resort"). A field opens with one assigned trace.
Usage: python3 scripts/hist_breadth.py fetch | classify | score
"""
import bisect, csv, json, os, re, sys, time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from hist_fetch import q, v, save, OUT, OUT_P31

ROOT = os.path.join(os.path.dirname(__file__), "..")

# field: (pillar, type roots, subject roots)
FIELDS = {
    "mathematics": ("science", "Q65943 Q319141 Q976981 Q11345 Q186509 Q246672 Q748349 Q24034552 Q8366 Q9143 Q7397", "Q395 Q8078 Q21198"),
    "physics_astronomy": ("science", "Q408891 Q214070 Q47574 Q173227 Q1293220 Q7189598 Q6999", "Q413 Q333"),
    "chemistry": ("science", "Q11344 Q11173 Q36534 Q79529", "Q2329"),
    "biology": ("science", "Q16521 Q7187 Q2996394", "Q420"),
    "medicine": ("science", "Q12136 Q796194 Q134808 Q12140", "Q11190"),
    "earth_geography": ("science", "Q12089225 Q4006 Q618123", "Q1071 Q1069"),
    "engineering": ("technology", "Q11019 Q1183543 Q39546 Q42889 Q44167 Q11016", "Q11023"),
    "architecture": ("technology", "Q811979 Q41176", "Q12271"),
    "visual_arts": ("arts", "Q4502142 Q3305213 Q860861 Q93184 Q134194 Q11060274", ""),
    "music": ("arts", "Q105543609 Q2188189 Q1344 Q7366", ""),
    "literature": ("arts", "Q5185279 Q8261 Q25379 Q49084 Q37484", ""),
    "theatre_film": ("arts", "Q11424 Q7777570 Q5398426", ""),
    "philosophy_theology": ("mind", "", "Q5891 Q34178 Q9174 Q9465"),
    "history_languages": ("mind", "Q23622", "Q309 Q8162 Q34770"),
    "law_economy_society": ("mind", "", "Q7748 Q8134 Q21201 Q36442"),
    "statecraft_military": ("mind", "Q178561 Q831663 Q198 Q131569 Q49371 Q7755", ""),
}
# When a trace's types match several fields, the first in this order wins (the specific art forms before the
# general building and device classes they can also belong to).
PRIORITY = ["music", "theatre_film", "visual_arts", "literature", "mathematics", "physics_astronomy", "chemistry",
            "biology", "medicine", "architecture", "earth_geography", "engineering", "statecraft_military",
            "history_languages", "law_economy_society", "philosophy_theology"]
# Mathematical object, structure and concept: through Wikidata's class tree even streets reach them. They count
# only for named concepts, where places, buildings and prizes are filtered out (EXCLUDE), never for works.
BROAD = {"Q246672", "Q748349", "Q24034552"}
WRITTEN = "Q47461344 Q571 Q55915575 Q7725634"          # written work, book, scholarly work, literary work
LIT_GENRES = "Q8253 Q482 Q25372"                          # fiction, poetry, drama
# Named concepts (P138) count only when their type is a concept of a field, never places, schools, prizes:
CONCEPT_FIELDS = ["mathematics", "physics_astronomy", "chemistry", "biology", "medicine"]
SLICES = [-5000, 1400, 1550, 1650, 1750, 1800, 1850, 1880, 1910, 1940, 2001]


def fetch(skip_works=False):
    # persons enter as in H1.0: human, not legendary or fictional, birth year known, died by 2000
    person = f"""?p wdt:P31 wd:Q5; wdt:P569 ?b; wdt:P570 ?d. FILTER(YEAR(?d) <= 2000)
      FILTER NOT EXISTS {{ ?p wdt:P31 ?bad. VALUES ?bad {{ {OUT_P31} }} }}"""
    for prop in () if skip_works else ("P800", "P61"):
        rows = []
        for lo, hi in zip(SLICES, SLICES[1:]):
            link = "?p wdt:P800 ?w." if prop == "P800" else "?w wdt:P61 ?p."
            s = f"""SELECT ?p ?w (MIN(YEAR(?b)) AS ?by) WHERE {{ {link} {person} FILTER(YEAR(?b) >= {lo} && YEAR(?b) < {hi}) }} GROUP BY ?p ?w"""
            part = [{"p": v(r, "p"), "w": v(r, "w"), "by": int(float(r["by"]["value"]))} for r in q(s)]
            print(" ", prop, lo, hi, len(part), file=sys.stderr); rows += part; time.sleep(4)
        save(f"breadth_{prop}", rows)
    # Named concepts: a universal mind needs two pillars, and concepts only reach science fields, so only persons
    # who already have a work or a discovery can qualify; their P138 items are fetched and typed like other traces.
    if os.path.exists(os.path.join(OUT, "breadth_P138.json")) and skip_works:
        ppl = []
    else:
        ppl = sorted({r["p"] for p in ("P800", "P61") for r in json.load(open(os.path.join(OUT, f"breadth_{p}.json")))})
    rows = load("breadth_P138") if not ppl else []
    for i in range(0, len(ppl), 300):
        vals = " ".join("wd:" + x for x in ppl[i:i + 300])
        rows += [{"p": v(r, "p"), "w": v(r, "w")} for r in q(f"SELECT DISTINCT ?p ?w WHERE {{ VALUES ?p {{ {vals} }} ?w wdt:P138 ?p }}")]
        time.sleep(1)
    if ppl: save("breadth_P138", rows)
    # facts about the traces: types, subjects, genres
    ws = sorted({r["w"] for p in ("P800", "P61", "P138") for r in json.load(open(os.path.join(OUT, f"breadth_{p}.json")))
                 if re.fullmatch(r"Q\d+", r["w"] or "")})
    facts = load("breadth_facts") if skip_works and os.path.exists(os.path.join(OUT, "breadth_facts.json")) else {}
    for i in range(0, len(ws) if not facts else 0, 400):
        vals = " ".join("wd:" + w for w in ws[i:i + 400])
        s = f"""SELECT ?w ?pr ?o WHERE {{ VALUES ?w {{ {vals} }} VALUES ?pr {{ wdt:P31 wdt:P921 wdt:P136 }} ?w ?pr ?o }}"""
        for r in q(s):
            facts.setdefault(v(r, "w"), {"P31": [], "P921": [], "P136": []})[r["pr"]["value"].rsplit("/", 1)[-1]].append(v(r, "o"))
        if i % 20000 == 0: print("  facts", i, "of", len(ws), file=sys.stderr)
        time.sleep(1)
    if not os.path.exists(os.path.join(OUT, "breadth_facts.json")): save("breadth_facts", facts)
    # ancestors of every type, subject and genre, restricted to the roots of the table
    roots = set(WRITTEN.split()) | set(LIT_GENRES.split())
    for f in FIELDS.values(): roots |= set(f[1].split()) | set(f[2].split())
    anc = defaultdict(set)
    rv = " ".join("wd:" + r for r in sorted(roots))
    subj = {o for fa in facts.values() for o in fa["P921"] if re.fullmatch(r"Q\d+", o or "")}
    other = {o for fa in facts.values() for k in ("P31", "P136") for o in fa[k] if re.fullmatch(r"Q\d+", o or "")}
    failed = []
    # types and genres: subclass of; subjects: one optional "part of" step, then subclass of (optics -> physics).
    # Each pass is saved; batches that time out are logged as failed.
    for name, items, path, n in (("types", sorted(other), "wdt:P279*", 100),
                                 ("subjects", sorted(subj), "wdt:P31?/wdt:P361?/wdt:P279*", 50)):
        fn = os.path.join(OUT, f"breadth_anc_{name}.json")
        if os.path.exists(fn):
            for k, x in json.load(open(fn)).items(): anc[k] |= set(x)
            continue
        part = defaultdict(set)
        for i in range(0, len(items), n):
            vals = " ".join("wd:" + t for t in items[i:i + n])
            try:
                # walk upwards from the item (all ancestors), keep only the roots of the table here
                for r in q(f"SELECT DISTINCT ?t ?r WHERE {{ VALUES ?t {{ {vals} }} ?t {path} ?r }}", tries=3):
                    if v(r, "r") in roots: part[v(r, "t")].add(v(r, "r"))
            except SystemExit:
                failed += items[i:i + n]
            if i % 2000 == 0: print("  ancestors", name, i, "of", len(items), file=sys.stderr)
            time.sleep(1)
        save(f"breadth_anc_{name}", {k: sorted(x) for k, x in part.items()})
        for k, x in part.items(): anc[k] |= x
    print("  ancestor lookups failed for", len(failed), "items", file=sys.stderr)
    save("breadth_ancestors_failed", failed)
    save("breadth_ancestors", {k: sorted(x) for k, x in anc.items()})


def load(n):
    return json.load(open(os.path.join(OUT, n + ".json")))


def classify():
    facts, anc = load("breadth_facts"), load("breadth_ancestors")
    troot = {f: set(FIELDS[f][1].split()) for f in FIELDS}
    sroot = {f: set(FIELDS[f][2].split()) for f in FIELDS}
    written, lit = set(WRITTEN.split()), set(LIT_GENRES.split())
    excl = load("concept_type_excluded")

    def field_of(w, concept=False):
        fa = facts.get(w)
        if not fa: return None
        ta = set().union(*[set(anc.get(t, [])) for t in fa["P31"]]) if fa["P31"] else set()
        if concept:   # a named item counts only if its type is a concept and no type is a place, building, prize ...
            if any(set(excl.get(t, [])) & set(EXCLUDE) for t in fa["P31"]): return None
            for f in PRIORITY:
                if ta & troot[f]: return f
            return None
        for f in PRIORITY:   # works and discoveries: the three broad mathematical classes are not used (see BROAD)
            if ta & (troot[f] - BROAD): return f
        if ta & written:
            sa = set().union(*[set(anc.get(s, [])) for s in fa["P921"]]) if fa["P921"] else set()
            for f in PRIORITY:
                if sa & sroot[f]: return f   # H1.3: a subject opens a field only as a discipline, not via the concept types
            ga = set().union(*[set(anc.get(g, [])) for g in fa["P136"]]) if fa["P136"] else set()
            if ga & lit: return "literature"
        return None

    traces = defaultdict(lambda: defaultdict(set)); born = {}
    stat = Counter()
    finds = set(load("breadth_P61_finds"))
    for prop in ("P800", "P61"):
        for r in load(f"breadth_{prop}"):
            f = field_of(r["w"])
            if prop == "P61" and f and (FIELDS[f][0] == "arts" or f == "architecture" or r["w"] in finds):
                f = None   # finding a statue, a dolmen or a vessel is not making it (H1.2 addendum)
            stat[f is not None] += 1
            born[r["p"]] = min(born.get(r["p"], 9999), r["by"])
            if f: traces[r["p"]][f].add(r["w"])
    for r in load("breadth_P138"):
        f = field_of(r["w"], concept=True)
        if f in CONCEPT_FIELDS: traces[r["p"]][f].add(r["w"])
    print(f"P800/P61 traces assigned: {stat[True]}, not assigned: {stat[False]}")
    return traces, born


def score():
    traces, born = classify()
    pillar = {f: FIELDS[f][0] for f in FIELDS}
    people = [p for p in traces if traces[p]]
    nf = {p: len(traces[p]) for p in people}
    people.sort(key=lambda p: born[p]); years = [born[p] for p in people]
    quals = [p for p in people if nf[p] >= 3 and len({pillar[f] for f in traces[p]}) >= 2]
    # Names, dates, sex and continent of the qualified persons: Wikidata (CC0), fetched 2026-12-11 through Steve's
    # browser (the workspace cannot reach the service), data/raw/hist/breadth_persons.json. Labels: English, German
    # and the language-neutral label ("mul") Wikidata now keeps for many names.
    persons = load("breadth_persons")
    from hist_score import dates_ok
    coarse = [p for p in quals if not dates_ok(persons.get(p, {}).get("by"), persons.get(p, {}).get("dy"))]
    quals = [p for p in quals if p not in coarse]   # H1.3: coarse or impossible dates leave the list
    rows = []
    for p in quals:
        lo, hi = bisect.bisect_left(years, born[p] - 50), bisect.bisect_right(years, born[p] + 50)
        win = sorted(nf[x] for x in people[lo:hi])
        a, b = bisect.bisect_left(win, nf[p]), bisect.bisect_right(win, nf[p])
        sh = 100 * (a + 0.5 * (b - a - 1)) / max(1, len(win) - 1)
        x = persons[p]
        rows.append({"century": (born[p] // 100) * 100, "id": p, "name": x["en"] or x["mul"] or x["de"] or p,
                     "name_de": x["de"] or x["mul"] or x["en"] or p, "born": born[p], "died": x["dy"],
                     "sex": {"Q6581072": "f", "Q6581097": "m"}.get(x["sex"], ""), "cont": " ".join(x["cont"]),
                     "fields": nf[p], "pillars": len({pillar[f] for f in traces[p]}), "window_n": len(win),
                     "share_behind": round(sh, 2), "unranked": "yes" if len(win) < 30 else "",
                     "field_list": " ".join(f"{f}:{len(traces[p][f])}" for f in PRIORITY if f in traces[p])})
    rows.sort(key=lambda r: (r["century"], -r["fields"], -r["pillars"], r["born"]))
    path = os.path.join(ROOT, "results", "hist_breadth_v1.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"persons with a trace: {len(people)}, universal minds (>=3 fields, >=2 pillars): {len(quals)} "
          f"({len(coarse)} left out, coarse dates: {' '.join(coarse)}) -> results/hist_breadth_v1.csv")
    return rows




# Wikidata's class tree lets streets, schools and craters reach "mathematical object" through long chains.
# RULES H1.0/H1.2 already say places, schools, prizes, asteroids and craters do not count; an item whose type
# reaches any of these classes is therefore never a concept, whatever else it reaches.
EXCLUDE = {"Q2221906": "geographic location", "Q27096213": "geographic entity", "Q811979": "built structure",
           "Q43229": "organization", "Q618779": "award", "Q6999": "astronomical object", "Q16521": "taxon",
           "Q5": "human", "Q11446": "ship", "Q12089225": "mineral species"}
# ("work" and "occurrence" were tried and dropped: conjectures, algorithms and phenomena reach them too.)


def fetch_finds():
    """Discoveries that are physical objects (made of a material, held in a collection, or with a find spot) are
    archaeological or museum finds, not the discoverer's own work or invention."""
    ws = sorted({r["w"] for r in load("breadth_P61") if re.fullmatch(r"Q\d+", r["w"] or "")})
    finds = set()
    for i in range(0, len(ws), 400):
        vals = " ".join("wd:" + w for w in ws[i:i + 400])
        finds |= {v(r, "w") for r in q(f"SELECT DISTINCT ?w WHERE {{ VALUES ?w {{ {vals} }} VALUES ?pr {{ wdt:P186 wdt:P195 wdt:P189 }} ?w ?pr ?o }}")}
        time.sleep(1)
    save("breadth_P61_finds", sorted(finds))


def fetch_exclusions():
    """Types of every named item (field lists and breadth list), walked upwards; keeps the EXCLUDE classes hit."""
    xs = set()
    for f in ("physics", "mathematics"):
        xs |= {r["x"] for r in load(f"{f}_concepts")}
    facts = load("breadth_facts")
    p138 = {r["w"] for r in load("breadth_P138")}
    types = {t for w in p138 for t in facts.get(w, {}).get("P31", [])}
    xs = sorted(x for x in xs if re.fullmatch(r"Q\d+", x or ""))
    ctypes = {}
    for i in range(0, len(xs), 400):
        vals = " ".join("wd:" + x for x in xs[i:i + 400])
        for r in q(f"SELECT ?x ?t WHERE {{ VALUES ?x {{ {vals} }} ?x wdt:P31 ?t }}"):
            ctypes.setdefault(v(r, "x"), []).append(v(r, "t"))
        time.sleep(1)
    save("concept_types", ctypes)
    types = sorted({t for ts in ctypes.values() for t in ts} | types)
    hit = defaultdict(set)
    for i in range(0, len(types), 100):
        vals = " ".join("wd:" + t for t in types[i:i + 100] if re.fullmatch(r"Q\d+", t or ""))
        for r in q(f"SELECT DISTINCT ?t ?r WHERE {{ VALUES ?t {{ {vals} }} ?t wdt:P279* ?r }}"):
            if v(r, "r") in EXCLUDE: hit[v(r, "t")].add(v(r, "r"))
        if i % 2000 == 0: print("  exclusions", i, "of", len(types), file=sys.stderr)
        time.sleep(1)
    save("concept_type_excluded", {k: sorted(x) for k, x in hit.items()})


if __name__ == "__main__":
    {"fetch": fetch, "fetch-rest": lambda: fetch(True), "exclusions": fetch_exclusions, "finds": fetch_finds,
     "classify": classify, "score": score}[sys.argv[1]]()
