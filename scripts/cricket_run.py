"""All-Time Peak cricket, men's Test batting (RULES v1.14, METRICS v2.42): career averages by qualification.
Usage: python3 scripts/cricket_run.py"""
import csv, re

SRC = "data/raw/cricket/wikipedia_test_batting_extract.txt"


def load():
    """RULES v1.71: every Test batsman of the twelve country pages (data/seasons/cricket_players_v1.csv from scripts/cricket_era.py);
    before, an extract of the rows with an average of 45 or more, which the era adjustment could no longer rely on."""
    tests = {}   # matches from the checked extract where it has the player (the country pages differ in column order)
    for line in open("data/raw/cricket/wikipedia_test_batting_extract.txt", encoding="utf-8"):
        if not line.startswith("#") and line.strip():
            c = line.rstrip("\n").split("|"); tests[c[1]] = int(c[3])
    out = []
    for r in csv.DictReader(open("data/seasons/cricket_players_v1.csv", encoding="utf-8")):
        if r["average"] and float(r["average"]) > 0:
            car = r["first"] if r["first"] == r["last"] else f'{r["first"]}–{r["last"]}'
            out.append({"player": re.sub(r"\s+", " ", r["player"]).strip(), "country": r["country"], "career": car, "tests": tests.get(re.sub(r"\s+", " ", r["player"]).strip(), ""),
                        "runs": int(r["runs"]), "average": float(r["average"])})
    return out


def era():
    """RULES v1.71: average x (runs per dismissal, all years) / (runs per dismissal of all other Test batsmen in his career years)."""
    R, O = {}, {}
    for r in csv.DictReader(l for l in open("data/seasons/cricket_rpd_v1.csv", encoding="utf-8") if not l.startswith("#")):
        R[int(r["year"])] = float(r["runs"]); O[int(r["year"])] = float(r["dismissals"])
    allr = sum(R.values()) / sum(O.values())

    def adj(row):
        y = [int(x) for x in re.findall(r"\d{4}", row["career"])]
        a, b = y[0], (y[-1] if len(y) > 1 else (2026 if "–" in row["career"] else y[0]))
        rr = sum(R.get(x, 0) for x in range(a, b + 1)) - row["runs"]
        oo = sum(O.get(x, 0) for x in range(a, b + 1)) - row["runs"] / row["average"]
        return round(row["average"] * allr / (rr / oo), 2), round(rr / oo, 2)
    return adj


def main():
    rows = load()
    adj = era()
    for r in rows:
        r["average_era"], r["era_runs_per_dismissal"] = adj(r)
    for q, fn in ((2000, "cricket_batting_v1"), (1000, "cricket_batting_1000_v1"), (5000, "cricket_batting_5000_v1")):
        lst = sorted((r for r in rows if r["runs"] >= q), key=lambda r: -r["average_era"])
        assert len(lst) >= 21, (q, len(lst))
        with open(f"results/{fn}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["rank", "player", "country", "career", "tests", "runs", "average_era", "average", "era_runs_per_dismissal"])
            w.writeheader()
            for i, r in enumerate(lst, 1):
                w.writerow({"rank": i, **r})
        print(q, len(lst), [(r["player"], r["average_era"], r["average"]) for r in lst[:5]])


if __name__ == "__main__":
    main()
