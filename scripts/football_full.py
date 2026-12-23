"""All-Time Peak football on the full data basis (RULES v1.31 §3n-1): run 6 (goals and assists, top five leagues 2009-10 to 2024-25),
only players with at least 5 seasons in the window and at least half of their recorded top-five-league seasons inside it
(recorded seasons from run 7, which covers goals before 2009-10). Writes results/football_full_v1.csv and the football part of
results/legends_v1.csv. Usage: python3 scripts/football_full.py"""
import csv

MIN_SEASONS, MIN_SHARE = 5, 0.5
# Claimed figures are kept apart from what the open data prove (RULES v1.31 §3n-2); each with its source.
CLAIMED = {"Pelé": "1,279 career goals including friendlies (Guinness World Records); 757 in official matches (RSSSF count as reported by the press)."}


def rows(fn):
    return list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))


def main():
    v6, v7 = rows("football_v6"), rows("football_v7")
    total = {r["player"]: int(r["eligible_seasons"]) for r in v7}
    keep, out = [], set()
    for r in v6:
        n_in = int(r["eligible_seasons"])
        n_all = max(total.get(r["player"], n_in), n_in)
        share = n_in / n_all
        r = {**r, "seasons_in_window": n_in, "seasons_recorded": n_all, "share_in_window": round(share, 2)}
        if n_in >= MIN_SEASONS and share >= MIN_SHARE:
            keep.append(r)
        else:
            out.add(r["player"])
    keep.sort(key=lambda r: -float(r["score"]))
    cols = ["rank", "player", "seasons", "seasons_in_window", "seasons_recorded", "share_in_window", "leagues", "goals_np", "assists", "ballon_dor", "league_titles", "D", "P", "L", "T", "score"]
    with open("results/football_full_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for i, r in enumerate(keep, 1):
            w.writerow({**r, "rank": i})
    inside = {r["player"] for r in keep}
    legends = []
    seen = set()
    car = {r["player"]: r for r in rows("football_career_v3")}
    jud = {r["player"]: r for r in rows("football_judgement_v2")}
    v7by = {r["player"]: r for r in v7}
    cands = [r["player"] for r in v7[:20]] + [r["player"] for r in rows("football_judgement_v2")[:20]] + [r["player"] for r in rows("football_career_v3")[:20]]
    for p in cands:
        if p in inside or p in seen:
            continue
        seen.add(p)
        proven = []
        if p in v7by:
            r = v7by[p]
            proven.append(f"top-five-league seasons {r['seasons']}: {r['goals']} league goals in the open data")
        if p in car:
            r = car[p]
            proven.append(f"career {r['career']}: {r['league_goals']} league goals in {r['league_apps']} league matches, {r['scorer_titles']} scorer titles")
        if p in jud:
            r = jud[p]
            proven.append(f"awards: {r['wins']} wins, {r['seconds']} second places, {r['thirds']} third places ({r['podium_years']} podium years)")
        why = ("too few seasons from 2009-10 on" if p in out else "career before 2009-10: assists not recorded in the open data, or outside the top five leagues")
        legends.append({"player": p, "field": "Football", "why_not_ranked": why, "proven": "; ".join(proven), "claimed": CLAIMED.get(p, "")})
    with open("results/legends_football_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(legends[0]))
        w.writeheader(); w.writerows(legends)
    print("football_full_v1", len(keep), [(r["player"], r["score"]) for r in keep[:6]], "| legends", len(legends), [l["player"] for l in legends[:12]])


if __name__ == "__main__":
    main()
