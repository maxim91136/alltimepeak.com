"""All-Time Peak alpine skiing and road cycling (RULES v1.24; adjusted wins v1.26). Usage: python3 scripts/ski_cycling_run.py"""
import os, re, sys
from statistics import median
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import runlib as rl
from alltimepeak import model as m


def lines(path):
    return [l.rstrip("\n").split("|") for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]


def adjusted(ski):
    """RULES v1.26 §3i-1: wins weighted by races per season; season d against the season's ten best (level D, length L)."""
    S = lines("data/raw/skiing/wikipedia_seasons_extract.txt")
    country = {(r[0], r[1]): r[2] for r in ski}
    # Steve 2026-12-05 ("streng"): §3i-1 applied to the letter; alpine men failed (Odermatt +3), only women are used.
    for g, fn in (("W", "alpine_women_adj_v1"),):
        races = {r[2]: int(r[4]) for r in S if r[0] == "S" and r[1] == g}
        top10 = {r[2]: [int(x) for x in r[5].split(",")] for r in S if r[0] == "S" and r[1] == g}
        ref = median(races.values())
        L = []
        for r in (r for r in S if r[0] == "A" and r[1] == g):
            ss = [(x.split(":")[0], int(x.split(":")[1])) for x in r[3].split(";")]
            ds = [m.season_d(w, top10[y]) for y, w in ss]
            D = m.block_D(ds)
            L.append({"player": r[2], "country": country.get((g, r[2]), ""), "seasons": f"{ss[0][0]}–{ss[-1][0]}",
                      "wins": sum(w for _, w in ss), "adj_wins": round(sum(w * ref / races[y] for y, w in ss), 1),
                      "D": None if D is None else round(D, 3), "L": m.block_L(ds)})
        L.sort(key=lambda r: (-r["adj_wins"], r["player"]))
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, "R_ref", ref, [(r["player"], r["wins"], r["adj_wins"], r["D"], r["L"]) for r in L[:6]])


# Fields whose season data passed the check of RULES v1.26 (top 20 within ±2 of the career list; METRICS v2.49).
NORDIC_PASSED = {("BI", "W"): "biathlon_women_adj_v1", ("XC", "M"): "crosscountry_men_adj_v1"}   # 1.1 step 1: XC men pass with tolerance max(2, 5 %)
# Seasons the pages list incompletely: left out of R_ref and of the adjusted wins (METRICS v2.49).
NORDIC_INCOMPLETE = {("BI", "W", s) for s in ("1982–83", "1983–84", "1984–85")}


def adjusted_nordic(nordic):
    S = lines("data/raw/nordic/wikipedia_seasons_extract.txt")
    for (sp, g), fn in NORDIC_PASSED.items():
        rows = [r for r in S if r[0] == "S" and r[1] == sp and r[2] == g and (sp, g, r[3]) not in NORDIC_INCOMPLETE]
        races = {r[3]: int(r[5]) for r in rows}
        top10 = {r[3]: [int(x) for x in r[6].split(",")] for r in rows}
        ref = median(races.values())
        L = []
        for r in (r for r in S if r[0] == "A" and r[1] == sp and r[2] == g):
            ss = [(x.split(":")[0], int(x.split(":")[1])) for x in r[4].split(";")]
            ss = [(y, w) for y, w in ss if y in races]
            ds = [m.season_d(w, top10[y]) for y, w in ss]
            D = m.block_D(ds)
            L.append({"player": r[3], "seasons": f"{ss[0][0]}–{ss[-1][0]}", "wins": sum(w for _, w in ss),
                      "adj_wins": round(sum(w * ref / races[y] for y, w in ss), 1), "D": None if D is None else round(D, 3), "L": m.block_L(ds)})
        L.sort(key=lambda r: (-r["adj_wins"], r["player"]))
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, "R_ref", ref, [(r["player"], r["wins"], r["adj_wins"], r["D"], r["L"]) for r in L[:6]])


# Model 1.1 step 1 (RULES): wins per race for all six World Cup fields, from the races read race by race
# (scripts/fetch/wc_races.py, data/raw/wintersport). Checked against the career lists: top 20 of each field within max(2, 5 %).
RACES = "data/raw/wintersport/races_2026-12-08.tsv"
ALIAS = {"annemarie proll": "annemarie moser proll", "lara gut": "lara gut behrami", "maria riesch": "maria hofl riesch",
         "anna fenninger": "anna veith", "lindsey kildow": "lindsey vonn", "justyna kowalczyk": "justyna kowalczyk tekieli",
         "virpi kuitunen": "virpi sarasvuo", "kristina smigun": "kristina smigun vahi", "bente martinsen": "bente skari",
         "liv grete poiree": "liv grete skjelbreid", "anastazia kuzminova": "anastasiya kuzmina", "gabriela koukalova": "gabriela soukalova",
         "tor arne": "tor arne hetland", "marja liisa hamalainen": "marja liisa kirvesniemi", "martina glagow": "martina beck",
         "anna carin olofsson": "anna carin zidek", "anna carin olofsson zidek": "anna carin zidek", "helena jonsson": "helena ekholm",
         "denise herrmann": "denise herrmann wick", "petra schaaf": "petra behle",
         "lucas braathen": "lucas pinheiro braathen", "ragnhild haga": "ragnhild gloersen haga", "grete i nykkelmo": "grete ingeborg nykkelmo"}   # found by the plausibility check
ADJ_OUT = {("AL", "M"): "alpine_men_adj_v1", ("AL", "W"): "alpine_women_adj_v1", ("XC", "M"): "crosscountry_men_adj_v1",
           ("XC", "W"): "crosscountry_women_adj_v1", ("BI", "M"): "biathlon_men_adj_v1", ("BI", "W"): "biathlon_women_adj_v1"}


def nkey(n):
    import unicodedata
    n = n.translate(str.maketrans({"ø": "o", "Ø": "O", "æ": "ae", "Æ": "Ae", "ß": "ss", "ł": "l", "Ł": "L", "đ": "d"}))
    k = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower().replace("-", " ")
    k = " ".join(k.replace(".", " ").split())
    return ALIAS.get(k, k)


def winners_of(w):
    """Winners of a race with the country of each, from the flag in the same cell (⟨Country⟩ Name)."""
    w = re.sub(r"\(.*?\)", "", w)
    if "⟨" in w:
        return [(n.strip(), c.strip()) for c, n in re.findall(r"⟨([^⟩]+)⟩([^⟨]+)", w) if n.strip()]
    return [(p.strip(), "") for p in re.split(r"\s{2,}| / |\s&\s", w) if p.strip()]


def counts_as_race(r):
    """RULES v1.83: the season pages also list the Nations Cup finals (team events, not official World Cup wins) and the
    colour legend of the medal table; neither is a World Cup race."""
    return not r[5].startswith(("Nations Cup", "Gold / 1st place", "Silver / 2nd place", "Bronze / 3rd place"))


def adjusted_all(ski, nordic):
    careers = {}
    for r in ski:
        careers[("AL", r[0], nkey(r[1]))] = (r[1], r[2])
    for r in nordic:
        sp, g = r[0].split("-")
        careers[(sp, g, nkey(r[1]))] = (r[1], r[2])
    rows = [l.rstrip("\n").split("\t") for l in open(RACES, encoding="utf-8") if not l.startswith("#")]
    rows = [r for r in rows if counts_as_race(r)]
    for (sp, g), fn in ADJ_OUT.items():
        rr = [r for r in rows if r[0] == sp and r[1] == g]
        races, wins = {}, {}
        flag = {}
        for _, _, se, _, w, _ in rr:
            races[se] = races.get(se, 0) + 1
            for p, c in winners_of(w):
                k = nkey(p)
                if c:
                    flag.setdefault(k, {}).setdefault(c, 0)
                    flag[k][c] += 1
                wins.setdefault(k, {}).setdefault(se, 0)
                wins[k][se] += 1
        ref = median(races.values())
        top10 = {se: sorted((v.get(se, 0) for v in wins.values()), reverse=True)[:10] for se in races}
        L = []
        for k, ss in wins.items():
            name, country = careers.get((sp, g, k), (None, ""))
            if name is None:
                name = next(p for _, _, _, _, w, _ in rr for p, _ in winners_of(w) if nkey(p) == k)
            if not country and k in flag:
                country = max(flag[k], key=flag[k].get)   # the flag shown most often beside his wins
            seas = sorted(ss)
            ds = [m.season_d(ss[se], top10[se]) for se in seas]
            D = m.block_D(ds)
            L.append({"player": name, "country": country, "seasons": f"{seas[0]}–{seas[-1]}", "wins": sum(ss.values()),
                      "adj_wins": round(sum(w * ref / races[se] for se, w in ss.items()), 1), "D": None if D is None else round(D, 3), "L": m.block_L(ds)})
        L.sort(key=lambda r: (-r["adj_wins"], r["player"]))
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, "races", len(rr), "R_ref", ref, [(r["player"], r["wins"], r["adj_wins"]) for r in L[:4]])


def main():
    ski = lines("data/raw/skiing/wikipedia_world_cup_wins_extract.txt")
    for g, fn in (("M", "alpine_men_v1"), ("W", "alpine_women_v1")):
        L = sorted(({"player": r[1], "country": r[2], "seasons": r[3], "wins": int(r[4])} for r in ski if r[0] == g), key=lambda r: -r["wins"])
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, [(r["player"], r["wins"]) for r in L[:4]])
    R = lines("data/raw/cycling/wikipedia_big_wins_extract.txt")
    rows = [{"player": r[0], "country": r[1], "grand_tours": int(r[2]), "monuments": int(r[3]), "world_championships": int(r[4]), "big_wins": int(r[5])} for r in R]
    L = sorted(rows, key=lambda r: (-r["big_wins"], -r["grand_tours"]))
    rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], "results/cycling_road_v1.csv")
    G = sorted((r for r in rows if r["grand_tours"] >= 3), key=lambda r: (-r["grand_tours"], -r["big_wins"]))
    rl.write([{"rank": i + 1, **r} for i, r in enumerate(G)], "results/cycling_grand_tours_v1.csv")
    print("cycling", [(r["player"], r["big_wins"]) for r in L[:4]], "| GT list", len(G))
    nordic = lines("data/raw/nordic/wikipedia_world_cup_wins_extract.txt")
    for f, fn in (("XC-M", "crosscountry_men_v1"), ("XC-W", "crosscountry_women_v1"), ("BI-M", "biathlon_men_v1"), ("BI-W", "biathlon_women_v1")):
        L = sorted(({"player": r[1], "country": r[2], "career": r[3], "wins": int(r[4])} for r in nordic if r[0] == f), key=lambda r: -r["wins"])
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, [(r["player"], r["wins"]) for r in L[:3]])
    adjusted_all(ski, nordic)   # model 1.1: replaces adjusted() and adjusted_nordic() (browser extraction of 2026-12-05)
    R = rl.read_gz("data/raw/open/olympics_wikipedia/results.csv.gz")
    for disc, out in (("Cross Country Skiing (Skiing)", "crosscountry"), ("Biathlon", "biathlon")):
        acc = {}
        for r in R:
            if r["discipline"] != disc or r["type"] != "Winter" or not r["medal"] or r["team"] or "Relay" in r["event"]:
                continue
            e = acc.setdefault(r["athlete_id"], {"player": r["as"], "noc": r["noc"], "gender": "W" if "Women" in r["event"] else "M", "gold": 0, "silver": 0, "bronze": 0})
            e[r["medal"].lower()] += 1
        for g, ge in (("M", "men"), ("W", "women")):
            L = sorted((e for e in acc.values() if e["gender"] == g), key=lambda e: (-e["gold"], -e["silver"], -e["bronze"], e["player"]))
            rl.write([{"rank": i + 1, **{k: v for k, v in e.items() if k != "gender"}} for i, e in enumerate(L[:200])], f"results/olympic_{out}_{ge}_v1.csv")
            print(f"olympic_{out}_{ge}", [(e["player"], e["gold"]) for e in L[:3]])
    acc = {}
    for r in R:
        if r["discipline"] != "Alpine Skiing (Skiing)" or r["type"] != "Winter" or not r["medal"] or r["team"]:
            continue
        e = acc.setdefault(r["athlete_id"], {"player": r["as"], "noc": r["noc"], "gender": "W" if "Women" in r["event"] else "M", "gold": 0, "silver": 0, "bronze": 0})
        e[r["medal"].lower()] += 1
    for g, fn in (("M", "olympic_alpine_men_v1"), ("W", "olympic_alpine_women_v1")):
        L = sorted((e for e in acc.values() if e["gender"] == g), key=lambda e: (-e["gold"], -e["silver"], -e["bronze"], e["player"]))
        rl.write([{"rank": i + 1, **{k: v for k, v in e.items() if k != "gender"}} for i, e in enumerate(L[:200])], f"results/{fn}.csv")
        print(fn, [(e["player"], e["gold"]) for e in L[:4]])


if __name__ == "__main__":
    main()
