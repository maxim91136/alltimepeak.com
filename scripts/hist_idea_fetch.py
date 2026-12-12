"""Fetch the raw data for H1.7, the biggest idea (RULES.md), from the Wikidata Query Service (CC0).

The workspace cannot reach the service; run this on a machine that can (python3 scripts/hist_idea_fetch.py).
Writes data/raw/hist/idea_<field>.json and data/raw/hist/idea_labels.json. hist_idea.py computes.

Per person of the field's population (data/raw/hist/<field>_pop.json): items naming the person as discoverer or inventor (P61), author (P50) or
creator (P170), with their sitelinks; the strongest item whose type does not reach the H1.2 exclusion classes and,
for P61, is not a physical find (material, collection or find spot) is kept as "best". Items named after the person
(P138) are kept with their sitelinks; hist_idea.py keeps only those that are concepts of the field.
"""
import json, os, sys, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hist_fetch import EP, UA, OUT
from hist_breadth import EXCLUDE, FIELDS as BFIELDS, PRIORITY, BROAD, WRITTEN, LIT_GENRES

FIELDS = ("physics", "mathematics", "painting")
TARGET = {"physics": "physics_astronomy", "mathematics": "mathematics", "painting": "visual_arts"}   # H1.7 point 7
ROOTS = set(WRITTEN.split()) | set(LIT_GENRES.split()) | {r for f in BFIELDS.values() for r in (f[1] + " " + f[2]).split()}
ANC = {}   # class or subject -> roots of the H1.2 field table it reaches
EXC = " ".join("wd:" + k for k in EXCLUDE)


def q(s, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(EP, data=urllib.parse.urlencode({"query": s, "format": "json"}).encode(),
                                         headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(req, timeout=180))["results"]["bindings"]  # nosec B310  -- fixed https addresses only
        except Exception as e:
            print("  retry", k + 1, type(e).__name__, str(e)[:80], file=sys.stderr); time.sleep(15 * (k + 1))
    raise SystemExit("query failed")


def qid(v):
    return v["value"].rsplit("/", 1)[-1]


def chunks(xs, n):
    xs = list(xs)
    return [xs[i:i + n] for i in range(0, len(xs), n)]


TYPE_BAD = {}


def excluded(items, p61):
    """Items whose type reaches an exclusion class; P61 items that are physical finds."""
    bad, types = set(), {}
    for ch in chunks(items, 400):
        for r in q(f"SELECT ?x ?t WHERE {{ VALUES ?x {{ {' '.join('wd:' + x for x in ch)} }} ?x wdt:P31 ?t }}"):
            types.setdefault(qid(r["x"]), set()).add(qid(r["t"]))
        f = [x for x in ch if x in p61]
        if f:
            bad |= {qid(r["x"]) for r in q(f"SELECT DISTINCT ?x WHERE {{ VALUES ?x {{ {' '.join('wd:' + x for x in f)} }} "
                                            "?x wdt:P186|wdt:P195|wdt:P189 ?z }")}
    new = sorted({t for ts in types.values() for t in ts} - set(TYPE_BAD))
    for ch in chunks(new, 150):
        hit = {qid(r["t"]) for r in q(f"SELECT DISTINCT ?t WHERE {{ VALUES ?t {{ {' '.join('wd:' + t for t in ch)} }} "
                                      f"?t wdt:P279* ?e. VALUES ?e {{ {EXC} }} }}")}
        for t in ch:
            TYPE_BAD[t] = t in hit
    return bad | {x for x, ts in types.items() if any(TYPE_BAD[t] for t in ts)}


def ancestors(items, path, n):
    new = sorted(set(items) - set(ANC))
    rv = " ".join("wd:" + r for r in sorted(ROOTS))
    for ch in chunks(new, n):
        for t in ch:
            ANC[t] = set()
        for r in q(f"SELECT DISTINCT ?t ?r WHERE {{ VALUES ?t {{ {' '.join('wd:' + t for t in ch)} }} VALUES ?r {{ {rv} }} ?t {path} ?r }}"):
            ANC[qid(r["t"])].add(qid(r["r"]))


def field_of(items, p61):
    """H1.2 field table (hist_breadth.classify, works and discoveries): first field by type, written works by
    subject, else literature by genre. Discoveries never open the arts or architecture (H1.2 addendum)."""
    facts = {x: {"P31": [], "P921": [], "P136": []} for x in items}
    for ch in chunks(items, 300):
        for r in q(f"SELECT ?w ?pr ?o WHERE {{ VALUES ?w {{ {' '.join('wd:' + x for x in ch)} }} "
                   "VALUES ?pr { wdt:P31 wdt:P921 wdt:P136 } ?w ?pr ?o. FILTER(isIRI(?o)) }"):
            facts[qid(r["w"])][r["pr"]["value"].rsplit("/", 1)[-1]].append(qid(r["o"]))
    ancestors({t for fa in facts.values() for k in ("P31", "P136") for t in fa[k]}, "wdt:P279*", 100)
    ancestors({t for fa in facts.values() for t in fa["P921"]}, "wdt:P31?/wdt:P361?/wdt:P279*", 50)
    troot = {f: set(BFIELDS[f][1].split()) - BROAD for f in BFIELDS}
    sroot = {f: set(BFIELDS[f][2].split()) for f in BFIELDS}
    out = {}
    for x, fa in facts.items():
        ta = set().union(*[ANC.get(t, set()) for t in fa["P31"]])
        f = next((f for f in PRIORITY if ta & troot[f]), None)
        if not f and ta & set(WRITTEN.split()):
            sa = set().union(*[ANC.get(t, set()) for t in fa["P921"]])
            f = next((f for f in PRIORITY if sa & sroot[f]), None)
            if not f and set().union(*[ANC.get(t, set()) for t in fa["P136"]]) & set(LIT_GENRES.split()):
                f = "literature"
        if x in p61 and f and (BFIELDS[f][0] == "arts" or f == "architecture"):
            f = None
        out[x] = f
    return out


def field(f):
    fn = os.path.join(OUT, f"idea_{f}.json")
    from hist_score import entrants
    ent = sorted(p["id"] for p in entrants(f))
    prev = None
    if os.path.exists(fn) and json.load(open(fn)).get("field_checked"):   # resume: field already done
        d = json.load(open(fn))
        if not ent or d.get("entrants"):
            print(f, "already done", file=sys.stderr)
            return {z[0] for z in d["best"].values()} | {r[1] for r in d["p138"]}
        prev = d   # done without the H1.6 entrants: fetch only those and add them
    ids = sorted({p["id"] for p in json.load(open(os.path.join(OUT, f"{f}_pop.json")))} | set(ent))   # population with H1.6 entrants
    if prev:
        ids = ent
    def per_person(prop):
        rows = []
        for ch in chunks(ids, 300):
            rows += q(f"SELECT ?p ?x ?s WHERE {{ VALUES ?p {{ {' '.join('wd:' + i for i in ch)} }} ?x wdt:{prop} ?p. "
                      "?x wikibase:sitelinks ?s. FILTER(?s > 0) }")
        return rows
    cand = {}
    for prop in ("P61", "P50", "P170"):
        rows = per_person(prop)
        for r in rows:
            p, x, s = qid(r["p"]), qid(r["x"]), int(r["s"]["value"])
            c = cand.setdefault(p, {})
            if x not in c or prop == "P61":
                c[x] = [x, s, prop]
        print(f, prop, len(rows), file=sys.stderr)
    cand = {p: sorted(c.values(), key=lambda z: -z[1]) for p, c in cand.items()}
    bad, checked = set(), set()
    while True:   # check each person's strongest remaining item until it passes
        todo, open_ = {}, []
        for L in cand.values():
            L = [z for z in L if z[0] not in bad]
            if L and L[0][0] not in checked:
                open_.append([z for z in L if z[0] not in checked])
        k = 5 if len(open_) > 20 else None   # each person's strongest remaining items, 5 per round; the last few at once
        for L in open_:
            for z in L[:k]:
                todo[z[0]] = todo.get(z[0], False) or z[2] == "P61"
        if not todo:
            break
        p61 = {x for x, is61 in todo.items() if is61}
        bad |= excluded(todo, p61)
        fo = field_of(sorted(set(todo) - bad), p61)
        bad |= {x for x, g in fo.items() if g != TARGET[f]}   # H1.7 point 7: only ideas of the field
        checked |= set(todo)
        print(f, "checked", len(todo), "excluded so far", len(bad), file=sys.stderr)
    best = {}
    for p, L in cand.items():
        L = [z for z in L if z[0] not in bad]
        if L:
            best[p] = L[0]
    p138 = []
    if f in ("physics", "mathematics"):
        p138 = [[qid(r["p"]), qid(r["x"]), int(r["s"]["value"])] for r in per_person("P138")]
    out = {"_source": "Wikidata (CC0), fetched " + time.strftime("%Y-%m-%d") + " by scripts/hist_idea_fetch.py (RULES H1.7).", "field_checked": True,
           "best": dict(sorted(best.items())), "p138": sorted(p138), "entrants": True}
    if prev:
        out["best"] = dict(sorted({**prev["best"], **best}.items())); out["p138"] = sorted(prev["p138"] + p138)
    with open(os.path.join(OUT, f"idea_{f}.json"), "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=0)
    print(f, "best", len(best), "p138", len(p138), file=sys.stderr)
    return {z[0] for z in best.values()} | {r[1] for r in p138}


def labels(items):
    fn = os.path.join(OUT, "idea_labels.json")
    lab = json.load(open(fn)) if os.path.exists(fn) else {}
    for ch in chunks(sorted(set(items) - set(lab)), 400):
        for r in q(f"""SELECT ?x ?en ?de ?mul WHERE {{ VALUES ?x {{ {' '.join('wd:' + x for x in ch)} }}
              OPTIONAL {{ ?x rdfs:label ?en FILTER(lang(?en)="en") }} OPTIONAL {{ ?x rdfs:label ?de FILTER(lang(?de)="de") }}
              OPTIONAL {{ ?x rdfs:label ?mul FILTER(lang(?mul)="mul") }} }}"""):
            lab[qid(r["x"])] = [r.get(k, {}).get("value", "") for k in ("en", "de", "mul")]
    with open(fn, "w") as fh:
        json.dump(dict(sorted(lab.items())), fh, ensure_ascii=False, indent=0)
    print("labels", len(lab), file=sys.stderr)


if __name__ == "__main__":
    items = set()
    for f in sys.argv[1:] or list(FIELDS):
        items |= field(f)
    labels(items)
