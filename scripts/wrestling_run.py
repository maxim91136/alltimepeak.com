"""All-Time Peak wrestling (RULES v1.17): world-level golds (Olympics + World Championships), variant Olympic golds only.
Usage: python3 scripts/wrestling_run.py"""
import csv, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl

SRC = "data/raw/wrestling/wikipedia_world_level_champions_extract.txt"


def main():
    rows = {"M": [], "W": []}
    for line in open(SRC, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f, p, st, t, y = line.rstrip("\n").split("|")
        rows[f].append({"player": p, "style": st, "titles": int(t), "years": y})
    for f, fn in (("M", "wrestling_men_v1"), ("W", "wrestling_women_v1")):
        L = sorted(rows[f], key=lambda r: -r["titles"])
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, [(r["player"], r["titles"]) for r in L[:5]])
    runs = {"M": [], "W": []}
    for line in open("data/raw/wrestling/wikipedia_title_runs_extract.txt", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f, p, st, r, y = line.rstrip("\n").split("|")
        runs[f].append({"player": p, "style": st, "run": int(r), "years": y})
    for f, fn in (("M", "wrestling_runs_men_v1"), ("W", "wrestling_runs_women_v1")):
        L = sorted(runs[f], key=lambda r: -r["run"])
        rl.write([{"rank": i + 1, **r} for i, r in enumerate(L)], f"results/{fn}.csv")
        print(fn, [(r["player"], r["run"]) for r in L[:5]])
    R = rl.read_gz("data/raw/open/olympics_wikipedia/results.csv.gz")
    acc = {}
    for r in R:
        if r["discipline"] != "Wrestling" or r["type"] != "Summer" or not r["medal"] or not r["event"].endswith("(Olympic)"):
            continue
        e = acc.setdefault(r["athlete_id"], {"player": r["as"], "noc": r["noc"], "gender": "W" if "Women" in r["event"] else "M",
                                             "games": set(), "gold": 0, "silver": 0, "bronze": 0})
        e["games"].add(int(float(r["year"])))
        e[r["medal"].lower()] += 1
    for g, fn in (("M", "olympic_wrestling_men_v1"), ("W", "olympic_wrestling_women_v1")):
        L = sorted((e for e in acc.values() if e["gender"] == g), key=lambda e: (-e["gold"], -e["silver"], -e["bronze"]))
        rl.write([{"rank": i + 1, "player": e["player"], "noc": e["noc"], "games": f"{min(e['games'])}–{max(e['games'])}",
                   "gold": e["gold"], "silver": e["silver"], "bronze": e["bronze"]} for i, e in enumerate(L[:200])], f"results/{fn}.csv")
        print(fn, [(e["player"], e["gold"]) for e in L[:5]])


if __name__ == "__main__":
    main()
