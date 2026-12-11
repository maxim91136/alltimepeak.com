"""RULES v1.80 point 8: breadth is measured on each field's main list (v1.21). Countries still missing among the 50 best of those lists are looked up
in Wikidata (CC0) as in v1.78 K3: the athlete's English Wikipedia article (plain name, then the sport's disambiguation), a human item whose
occupation (P106) names the sport; country = P1532 where set, else P27 if exactly one. Appends to data/raw/wikidata/countries_v180_2026-12-08.txt.
Input: lines "field<TAB>name". Usage: python3 scripts/countries_v180.py names.tsv   (network)"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legacy_multi_fetch as lm
lm.SPACING = 0.25
from legacy_multi_fetch import get, qid_of

OUT = "data/raw/wikidata/countries_v180_2026-12-08.txt"
SFX = {"Football": (["footballer"], "football"), "Chess": (["chess player"], "chess"), "Wrestling": (["wrestler", "sport wrestler"], "wrestl"),
       "Biathlon": (["biathlete"], "biathl"), "Boxing": (["boxer"], "box")}
LAB = {}


def ent(q):
    _, t = get(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")
    e = json.loads(t)["entities"]
    return e[next(iter(e))]


def label(q):
    if q not in LAB:
        LAB[q] = ent(q).get("labels", {}).get("en", {}).get("value", q)
    return LAB[q]


def ids(e, p):
    return [c["mainsnak"]["datavalue"]["value"]["id"] for c in e.get("claims", {}).get(p, []) if c.get("mainsnak", {}).get("datavalue")]


def lookup(field, name):
    sp = field.split(",")[0]
    sfx, occ = SFX[sp]
    n = name
    if "," in n:   # "Carlsen, Magnus" -> "Magnus Carlsen"
        last, first = [x.strip() for x in n.split(",", 1)]
        n = f"{first} {last}"
    cands = [n] + [f"{n} ({s})" for s in sfx]
    if len(n.split()) > 2:   # "Kasparov Garry K" style middle initials
        cands.append(" ".join(w for w in n.split() if len(w.rstrip(".")) > 1))
    for t in cands:
        q = qid_of(t)
        if not q:
            continue
        e = ent(q)
        if "Q5" not in ids(e, "P31") or not any(occ in label(x).lower() for x in ids(e, "P106")):
            continue
        c1, c2 = ids(e, "P1532"), ids(e, "P27")
        if c1:
            return label(c1[0]), f"P1532 ({q})"
        if len(c2) == 1:
            return label(c2[0]), f"P27 ({q})"
        return "", f"no single country ({q})"
    return "", "no match"


def main():
    todo = [l.rstrip("\n").split("\t") for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    with open(OUT, "a", encoding="utf-8") as fh:
        fh.write("# RULES v1.80 point 8 (main lists for breadth), Wikidata 2026-12-08: P1532, else P27 if exactly one; human item with the sport as occupation.\n")
        for f, n in todo:
            c, via = lookup(f, n)
            fh.write(f"{f}|{n}|{c}|{via}\n"); fh.flush()
            print(f, n, c, via, flush=True)


if __name__ == "__main__":
    main()
