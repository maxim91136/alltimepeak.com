"""All-Time Peak judo (RULES v1.54): individual world-level titles (Olympic + World Championships golds, all weight classes and open),
as for wrestling; variant Olympic golds from the open Olympic dataset (to 2020). Usage: python3 scripts/judo_run.py"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl

WC = "data/raw/judo/List_of_World_Judo_Championships_medalists.json"
OG = "data/raw/judo/List_of_Olympic_medalists_in_judo.json"
LINK = r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]"


def person(target):
    return re.sub(r"\s*\((?:judoka|sportsperson|athlete)[^)]*\)", "", target).strip()


def sections(w):
    w = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", w, flags=re.S)
    heads = {}
    for sec in re.split(r"^(==+[^=\n].*?==+)\s*$", w, flags=re.M):
        h = re.match(r"^(==+)\s*(.*?)\s*==+$", sec)
        if h:
            lvl = len(h.group(1)); heads = {k: v for k, v in heads.items() if k < lvl}; heads[lvl] = h.group(2); continue
        yield [heads[k] for k in sorted(heads)], sec


def grid(tab):
    """Rows of a wikitable as lists of cell texts, with rowspan cells carried down (the same winner over several years)."""
    rows, carry = [], {}
    for raw in re.split(r"\n\|-[^\n]*", tab)[1:]:
        cells = []
        for line in raw.strip("\n").split("\n"):
            if not line or line[0] not in "|!" or line.startswith("|}"):
                if cells:
                    cells[-1] += "\n" + line
                continue
            for c in re.split(r"\|\||!!", line[1:]):
                cells.append(c)
        out, k = [], 0
        for c in cells:
            while k in carry:
                txt, n = carry[k]; out.append(txt); carry[k] = (txt, n - 1)
                if n - 1 == 0: del carry[k]
                k += 1
            m = re.match(r"\s*(?:[a-z-]+=\S+\s*)*?rowspan=\"?(\d+)\"?[^|\[{]*\|(.*)", c, re.S)
            if m:
                txt = m.group(2)
                if int(m.group(1)) > 1: carry[k] = (txt, int(m.group(1)) - 1)
            else:
                txt = re.sub(r"^\s*(?:(?:style|align|colspan|width|bgcolor)=[^|\[{]*\|)", "", c, flags=re.S)
            out.append(txt); k += 1
        while k in carry:
            txt, n = carry[k]; out.append(txt); carry[k] = (txt, n - 1)
            if n - 1 == 0: del carry[k]
            k += 1
        rows.append(out)
    return rows


def worlds():
    d = json.load(open(WC, encoding="utf-8"))["parse"]; out = []
    for chain, sec in sections(d["wikitext"]):
        if not chain or chain[0] not in ("Men", "Women") or any(re.search(r"Team|Mixed", c) for c in chain):
            continue
        g = "M" if chain[0] == "Men" else "W"
        for tab in re.findall(r"\{\|.*?\n\|\}", sec, flags=re.S):
            for r in grid(tab):
                if len(r) < 2:
                    continue
                y = re.search(r"\[\[(\d{4}) World Judo Championships", r[0])
                if not y:
                    continue
                gold = re.sub(r"\{\{efn\|.*?\}\}", "", r[1], flags=re.S)
                for m in re.finditer(r"\{\{flag(?:icon)?\|([A-Z]{3})[^}]*\}\}\s*" + LINK, gold):   # joint winners: two in one cell
                    out.append((g, person(m.group(2)), m.group(1), int(y.group(1)), "World"))
    return d["revid"], out


def olympics():
    d = json.load(open(OG, encoding="utf-8"))["parse"]; out = []
    for chain, sec in sections(d["wikitext"]):
        if not chain or re.search(r"Mixed|Team|Multiple|See also|References", " ".join(chain)):
            continue
        for blk in re.split(r"\n\|-", sec):
            y = re.search(r"\[\[Judo at the (\d{4}) Summer Olympics", blk)
            m = re.search(r"\{\{flagIOCmedalist\|" + LINK + r"\|([A-Z]{3})", blk)
            if not (y and m):
                continue
            dl = re.search(r"DetailsLink\|[^}]*?(Men|Women)'s", blk)
            g = ("M" if dl.group(1) == "Men" else "W") if dl else ("M" if chain[0] == "Men" else "W" if chain[0] == "Women" else None)
            if g:
                out.append((g, person(m.group(1)), m.group(2), int(y.group(1)), "Olympic"))
    return d["revid"], out


def main():
    rw, W = worlds(); ro, O = olympics()
    print("World Championships golds", len(W), "rev", rw, "| Olympic golds", len(O), "rev", ro)
    acc = {}
    for g, p, noc, y, ev in W + O:
        e = acc.setdefault((g, p), {"player": p, "noc": noc, "titles": 0, "world": 0, "olympic": 0, "years": []})
        e["titles"] += 1; e["world" if ev == "World" else "olympic"] += 1; e["years"].append(y)
    for g, fn in (("M", "judo_men_v1"), ("W", "judo_women_v1")):
        L = sorted((e for (gg, _), e in acc.items() if gg == g), key=lambda e: (-e["titles"], -e["olympic"], e["player"]))
        rows, rk, last = [], 0, None
        for i, e in enumerate(L, 1):
            k = (e["titles"], e["olympic"]); rk = rk if k == last else i; last = k
            rows.append({"rank": rk, "player": e["player"], "noc": e["noc"], "titles": e["titles"], "world": e["world"], "olympic": e["olympic"],
                         "years": f"{min(e['years'])}–{max(e['years'])}"})
        rl.write(rows, f"results/{fn}.csv")
        print(fn, [(r["player"], r["titles"], r["olympic"]) for r in rows[:8]])
    R = rl.read_gz("data/raw/open/olympics_wikipedia/results.csv.gz")
    acc = {}
    for r in R:
        if r["discipline"] != "Judo" or r["type"] != "Summer" or not r["medal"] or not r["event"].endswith("(Olympic)") or "Team" in r["event"]:
            continue
        e = acc.setdefault(r["athlete_id"], {"player": r["as"], "noc": r["noc"], "gender": "W" if "Women" in r["event"] else "M",
                                             "games": set(), "gold": 0, "silver": 0, "bronze": 0})
        e["games"].add(int(float(r["year"]))); e[r["medal"].lower()] += 1
    for g, fn in (("M", "olympic_judo_men_v1"), ("W", "olympic_judo_women_v1")):
        L = sorted((e for e in acc.values() if e["gender"] == g), key=lambda e: (-e["gold"], -e["silver"], -e["bronze"]))
        rl.write([{"rank": i + 1, "player": e["player"], "noc": e["noc"], "games": f"{min(e['games'])}–{max(e['games'])}",
                   "gold": e["gold"], "silver": e["silver"], "bronze": e["bronze"]} for i, e in enumerate(L[:200])], f"results/{fn}.csv")
        print(fn, [(e["player"], e["gold"]) for e in L[:5]])


if __name__ == "__main__":
    main()
