"""All-Time Peak football: judgement of contemporaries (METRICS v2.11; v2.12 = South American award only 1971-1990).
Usage: python3 scripts/football_judgement_run.py [v1|v2]   (default v2)
Reads data/seasons/football_award_podiums_v1.csv (+ football_career_v1.csv for coverage), writes results/football_judgement_v1.csv.
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

SCHEMES = {"main 3/2/1": (3, 2, 1), "5/3/1": (5, 3, 1), "podiums 1/1/1": (1, 1, 1), "wins only": (1, 0, 0)}
# Coverage (METRICS v2.11): years in which no award in the list was open to the player.
# Europeans: Ballon d'Or from 1956. South Americans: El Mundo 1971-1985 (any club), El País from 1986 (clubs in the Americas only),
# FIFA World Player from 1991 (everyone). Di Stéfano counts as South American before 1956 (Spanish citizen from 1956),
# Sívori before 1957. Players not listed here are European.
SOUTH_AMERICAN = {"Pelé": None, "Diego Maradona": None, "Ronaldo Nazário": None, "Lionel Messi": None,
                  "Alfredo Di Stéfano": 1956, "Omar Sívori": 1957}
AMERICAS_CLUBS = {("Diego Maradona", y) for y in (1993, 1995, 1996, 1997)}


def podium_rows(path="data/seasons/football_award_podiums_v1.csv"):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def best_place_per_year(rows, sa_until=None):
    """{player: {year: best place 1..3}} over all awards; one place per player and year.
    sa_until: last year in which the South American award counts (v2.12: 1990; None = all years, v2.11)."""
    out = {}
    for r in rows:
        y = int(r["year"])
        if sa_until and r["award"] == "SA" and y > sa_until:
            continue
        for place, col in enumerate(("first", "second", "third"), start=1):
            for name in filter(None, r[col].split("+")):
                d = out.setdefault(name.strip(), {})
                d[y] = min(d.get(y, 9), place)
    return out


def points(places, scheme):
    return sum(scheme[p - 1] for p in places.values())


def covered(player, year):
    if year >= 1991:
        return True
    eu_from = SOUTH_AMERICAN.get(player, 0) if player in SOUTH_AMERICAN else 0
    if player not in SOUTH_AMERICAN or (eu_from and year >= eu_from):
        return year >= 1956
    if 1971 <= year <= 1985:
        return True
    return year >= 1986 and (player, year) in AMERICAS_CLUBS


def career_years(path="data/seasons/football_career_v1.csv"):
    span = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            a, _, b = r["years"].partition("–")
            a, b = int(a), int(b or a)
            lo, hi = span.get(r["player"], (a, b))
            span[r["player"]] = (min(lo, a), max(hi, b))
    return span


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "v2"
    places = best_place_per_year(podium_rows(), sa_until=1990 if run == "v2" else None)
    spans = career_years()
    ranks = {k: m.ranks({n: points(p, s) for n, p in places.items()}) for k, s in SCHEMES.items()}
    main_pts = {n: points(p, SCHEMES["main 3/2/1"]) for n, p in places.items()}
    rows = []
    for n in sorted(places, key=lambda x: (ranks["main 3/2/1"][x], x)):
        p = places[n]
        rr = [ranks[k][n] for k in SCHEMES]
        unc = ""
        if n in spans:
            lo, hi = spans[n]
            unc = sum(1 for y in range(lo, hi + 1) if not covered(n, y))
        rows.append({"rank": ranks["main 3/2/1"][n], "player": n, "points": main_pts[n],
                     "wins": sum(1 for v in p.values() if v == 1), "seconds": sum(1 for v in p.values() if v == 2),
                     "thirds": sum(1 for v in p.values() if v == 3), "podium_years": len(p),
                     "years": " ".join(f"{y}:{v}" for y, v in sorted(p.items())),
                     "rank_best": min(rr), "rank_worst": max(rr), "career_years_uncovered": unc})
    with open(f"results/football_judgement_{run}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "players with a podium place")
    for r in rows[:30]:
        print(r["rank"], r["player"], r["points"], r["wins"], r["seconds"], r["thirds"], (r["rank_best"], r["rank_worst"]), r["career_years_uncovered"])
    for n in ("Pelé", "Diego Maradona", "Ronaldo Nazário", "Johan Cruyff", "Zinedine Zidane", "Franck Ribéry", "Arjen Robben", "Dennis Bergkamp", "Harry Kane", "Robert Lewandowski"):
        r = next((x for x in rows if x["player"] == n), None)
        print("CHECK", n, (r["rank"], r["points"], (r["rank_best"], r["rank_worst"]), r["career_years_uncovered"]) if r else "no podium")


if __name__ == "__main__":
    main()
