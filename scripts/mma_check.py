"""Check of scripts/mma_titles.py (RULES v1.53): our raw count of title-fight wins (interim counted as 1, all years) per promotion
against each list's own table "Most wins in title bouts". Usage: python3 scripts/mma_check.py"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mma_titles as mt


ALIAS = {"Cristiane Justino": "Cris Cyborg"}   # redirect name in one records table


def theirs(w):
    i = w.find("Most wins in title bouts")
    if i < 0:
        return {}
    seg = w[i:]; seg = seg[:seg.find("\n|}")]
    out, cur = {}, None
    for row in seg.split("\n|-")[1:]:
        h = re.match(r"\s*!\s*(?:rowspan=\"?\d+\"?\s*\|)?\s*(\d+)", row)
        if h:
            cur = int(h.group(1))
        nm = re.search(r"\{\{flagicon\|[^}]*\}\}\s*\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", row)
        if nm and cur is not None:
            n = re.sub(r"\s*\((?:fighter|MMA)\)", "", nm.group(1)).strip()
            out[ALIAS.get(n, n)] = cur
    return out


def main():
    bad_all = 0
    for page, prom in mt.PAGES.items():
        if not os.path.exists(f"data/raw/mma/{page}.json"):
            continue
        _, _, rows = mt.parse(page, prom)
        ours = {}
        for r in rows:
            ours[r[2]] = ours.get(r[2], 0) + 1
        th = theirs(json.load(open(f"data/raw/mma/{page}.json", encoding="utf-8"))["parse"]["wikitext"])
        if prom == "ONE":   # ONE's records table also counts kickboxing, Muay Thai and grappling titles; compare MMA champions only
            th = {n: v for n, v in th.items() if n in ours}
        bad = [(n, v, ours.get(n)) for n, v in th.items() if ours.get(n) != v]
        bad_all += len(bad)
        print(f"{prom:12s} fighters in their table {len(th):3d}  differences {len(bad)}", bad[:12])
    return bad_all


if __name__ == "__main__":
    main()
