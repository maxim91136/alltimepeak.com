"""Boxing pool (RULES v1.80 point 5): Wikidata item (CC0) of every pool article, with sex (P21), country for sport (P1532) and citizenship (P27),
so that the men's field holds men only (women's boxing is a named gap, RULES v1.70) and breadth has countries (K3, v1.78: P1532, else P27 if exactly one).
Writes data/raw/boxing/wiki_2026-12-08/wikidata.tsv; resumes. Usage: python3 scripts/boxing_wikidata.py   (network)"""
import concurrent.futures as cf, json, os, re, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legacy_multi_fetch as lm
from legacy_multi_fetch import get, qid_of
lm.SPACING = 0.2

D = "data/raw/boxing/wiki_2026-12-08"
OUT = f"{D}/wikidata.tsv"
LAB = {}


def label(q):
    if q not in LAB:
        _, t = get(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")
        e = json.loads(t)["entities"]
        e = e[next(iter(e))]
        LAB[q] = e.get("labels", {}).get("en", {}).get("value", q)
    return LAB[q]


def one(a):
    q = qid_of(a)
    if not q:
        return [a, "", "", "", ""]
    _, t = get(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")
    e = json.loads(t)["entities"]
    e = e[next(iter(e))]
    cl = e.get("claims", {})
    ids = lambda p: [c["mainsnak"]["datavalue"]["value"]["id"] for c in cl.get(p, []) if c.get("mainsnak", {}).get("datavalue")]
    sex = ";".join(label(x) for x in ids("P21"))
    p1532 = ";".join(label(x) for x in ids("P1532"))
    p27 = ";".join(label(x) for x in ids("P27"))
    return [a, e["id"], sex, p1532, p27]


def main():
    pool = [l.split("\t")[0] for l in open(f"{D}/pool.tsv", encoding="utf-8") if not l.startswith("#") and not l.startswith("article\t")]
    have = set()
    if os.path.exists(OUT):
        have = {l.split("\t")[0] for l in open(OUT, encoding="utf-8") if not l.startswith("#")}
    else:
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write("# Wikidata (CC0), read 2026-12-08 via Special:ItemByTitle/enwiki and Special:EntityData: sex P21, country for sport P1532, citizenship P27.\n"
                     "article\tqid\tsex\tP1532\tP27\n")
    lock = threading.Lock()
    with cf.ThreadPoolExecutor(6) as ex, open(OUT, "a", encoding="utf-8") as fh:
        for row in ex.map(one, [a for a in pool if a not in have]):
            with lock:
                fh.write("\t".join(row) + "\n"); fh.flush()
    print("done", flush=True)


if __name__ == "__main__":
    main()
