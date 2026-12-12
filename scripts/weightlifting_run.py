"""All-Time Peak weightlifting (model 1.3, 2026-12-08): individual world-level titles = gold in the total at the World
Championships and at the Olympic Games, all weight classes, men and women separately, as for wrestling and judo.
Medals taken away after disqualification are not counted: the English Wikipedia lists show the reallocated medallists;
struck-through entries (<s>…</s>) are dropped. An Olympic Games that was also the World Championship counts once (same
lifter, same year). Discontinued one- and two-hand lifts of 1896–1906 are not totals and do not count.
Sources: data/raw/weightlifting/ (English Wikipedia, CC BY-SA 4.0, fetched 2026-12-08).
Usage: python3 scripts/weightlifting_run.py"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl

RAW = "data/raw/weightlifting/"
WC = {"M": RAW + "List_of_World_Championships_medalists_in_weightlifting_men.wiki",
      "W": RAW + "List_of_World_Championships_medalists_in_weightlifting_women.wiki"}
OG = RAW + "List_of_Olympic_medalists_in_weightlifting.wiki"
LINK = r"\[\[([^\]|]+)(?:\|([^\]]*))?\]\]"


def clean(w):
    w = re.sub(r"<!--.*?-->", "", w, flags=re.S)
    w = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", w, flags=re.S)
    return re.sub(r"<s>.*?</s>|<del>.*?</del>", "", w, flags=re.S)


def person(target, shown):
    """The link target is the identity (two Chinese lifters are both called Shi Zhiyong); the name is the target without its
    disambiguation, or 'Name (born 1980)' when two targets share a name."""
    name = re.sub(r"\s*\([^)]*\)", "", target).strip()
    born = re.search(r"born (\d{4})", target)
    return target.strip(), name, (f"{name} (born {born.group(1)})" if born else name)


def sections(w):
    heads = {}
    for sec in re.split(r"^(==+[^=\n].*?==+)\s*$", w, flags=re.M):
        h = re.match(r"^(==+)\s*(.*?)\s*==+$", sec)
        if h:
            lvl = len(h.group(1)); heads = {k: v for k, v in heads.items() if k < lvl}; heads[lvl] = h.group(2); continue
        yield [heads[k] for k in sorted(heads)], sec


def golds(sec, year_pat, tmpl):
    out = []
    for blk in re.split(r"\n\|-", sec):
        y = re.search(year_pat, blk)
        cells = re.findall(r"\{\{" + tmpl + r"\|" + LINK + r"\|([A-Z]{3})", blk)
        if y and cells:
            t, shown, noc = cells[0]
            out.append((person(t, shown), noc, int(y.group(1))))
    return out


def main():
    titles = []
    for g, fn in WC.items():
        w = clean(open(fn, encoding="utf-8").read())
        for chain, sec in sections(w):
            if not chain or re.search(r"Medal table|See also|Notes|References|External", chain[0]):
                continue
            for p, noc, y in golds(sec, r"\[\[(\d{4}) World Weightlifting Championships", "flagathlete"):
                titles.append((g, p, noc, y, "World"))
    w = clean(open(OG, encoding="utf-8").read())
    for chain, sec in sections(w):
        txt = " ".join(chain)
        if re.search(r"hand|Medal table|See also|Notes|References|External|Multiple", txt, re.I):
            continue
        g = "W" if "Women" in txt else "M" if "Men" in txt else None
        if not g:
            continue
        for p, noc, y in golds(sec, r"\[\[Weightlifting at the (\d{4}) Summer Olympics", "flagIOCmedalist"):
            titles.append((g, p, noc, y, "Olympic"))
    print("golds read:", sum(1 for t in titles if t[4] == "World"), "World,", sum(1 for t in titles if t[4] == "Olympic"), "Olympic")
    names = {}
    for g, (key, name, _long_name), *_ in titles:
        names.setdefault((g, name), set()).add(key)
    titles = [(g, long_name if len(names[(g, name)]) > 1 else name, noc, y, ev) for g, (key, name, long_name), noc, y, ev in titles]
    acc, seen = {}, set()
    for g, p, noc, y, ev in sorted(titles, key=lambda t: t[4] != "Olympic"):   # Olympic first: a Games that was also the Worlds counts once
        if (g, p, y) in seen:
            continue
        seen.add((g, p, y))
        e = acc.setdefault((g, p), {"player": p, "noc": noc, "titles": 0, "world": 0, "olympic": 0, "years": []})
        e["titles"] += 1; e["world" if ev == "World" else "olympic"] += 1; e["years"].append(y)
    for g, fn in (("M", "weightlifting_men_v1"), ("W", "weightlifting_women_v1")):
        L = sorted((e for (gg, _), e in acc.items() if gg == g), key=lambda e: (-e["titles"], -e["olympic"], e["player"]))
        rows, rk, last = [], 0, None
        for i, e in enumerate(L, 1):
            k = (e["titles"], e["olympic"]); rk = rk if k == last else i; last = k
            rows.append({"rank": rk, "player": e["player"], "noc": e["noc"], "titles": e["titles"], "world": e["world"],
                         "olympic": e["olympic"], "years": f"{min(e['years'])}–{max(e['years'])}"})
        rl.write(rows, f"results/{fn}.csv")
        print(fn, len(rows), "lifters;", [(r["player"], r["titles"], r["olympic"]) for r in rows[:8]])


if __name__ == "__main__":
    main()
