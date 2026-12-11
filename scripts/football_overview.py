"""All-Time Peak football overview of the three lists (METRICS v2.13). No combined score.
Usage: python3 scripts/football_overview.py [career_file] [out_tag]  -> results/football_overview_<tag>.csv (v1: career_v1, v2: career_v2)
"""
import csv, sys

LISTS = [("season", "results/football_v3.csv", "Seasons 1995–2026 (goals)"),
         ("career", sys.argv[1] if len(sys.argv) > 1 else "results/football_career_v2.csv", "Career, all eras (goals)"),
         ("judgement", "results/football_judgement_v2.csv", "Judgement of contemporaries")]
ALIAS = {"Ronaldo": "Ronaldo Nazário"}
STEVE = ["Zinedine Zidane", "Franck Ribéry", "Arjen Robben"]


def load():
    out = {}
    for key, path, _ in LISTS:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        n = len(rows)
        out[key] = {"n": n, "rows": {ALIAS.get(r["player"], r["player"]): int(r["rank"]) for r in rows}}
    return out


def pct(rank, n):
    return 1 - (rank - 1) / n


def main():
    L = load()
    show = set(L["career"]["rows"]) | set(STEVE)
    for key in L:
        show |= {p for p, r in L[key]["rows"].items() if r <= 20}
    table = []
    for p in show:
        row = {"player": p}
        top10, best = 0, 0.0
        for key, _, _ in LISTS:
            r = L[key]["rows"].get(p)
            if r is None:
                row[key + "_rank"] = ""; row[key + "_pct"] = ""
                continue
            q = pct(r, L[key]["n"])
            row[key + "_rank"] = r; row[key + "_pct"] = round(q, 2)
            top10 += q >= 0.9; best = max(best, q)
        row["lists"] = sum(1 for k, _, _ in LISTS if row[k + "_rank"] != "")
        row["top10_lists"] = top10; row["best_pct"] = round(best, 2)
        table.append(row)
    table.sort(key=lambda r: (-r["top10_lists"], -r["best_pct"], r["player"]))
    with open(f"results/football_overview_{sys.argv[2] if len(sys.argv) > 2 else 'v2'}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0])); w.writeheader(); w.writerows(table)
    return L, table


if __name__ == "__main__":
    L, t = main()
    for r in t[:40]:
        print(r["top10_lists"], r["player"], r["season_rank"], r["career_rank"], r["judgement_rank"], r["best_pct"])
    print(len(t))
