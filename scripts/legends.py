"""All-Time Peak legends without a fair measure (RULES v1.31 §3n-2, v1.34): football part from football_full.py plus everyone a
window took out of a list. Usage: python3 scripts/legends.py -> results/legends_v1.csv"""
import csv, os

OUTS = ("basketball", "goalkeepers", "handball", "football_women", "hockey_ice_women", "handball_women", "basketball_women", "cycling_women")


def main():
    rows = list(csv.DictReader(open("results/legends_football_v1.csv", encoding="utf-8")))
    for k in OUTS:
        fn = f"results/window_out_{k}.csv"
        if not os.path.exists(fn):
            continue
        for r in list(csv.DictReader(open(fn, encoding="utf-8")))[:15]:
            rows.append({"player": r["player"], "field": r["field"], "why_not_ranked": r["why"],
                         "proven": f"recorded {r['seasons_recorded']}: {r['seasons_all']} seasons, {r['seasons_in_window']} inside the window" + (f"; best season {r['best_season_d']} SD above the season's ten best" if r.get("best_season_d") else ""), "claimed": ""})
    with open("results/legends_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["player", "field", "why_not_ranked", "proven", "claimed"])
        rows.sort(key=lambda r: (r["field"], r["player"]))  # not ranked: by field, then name
        w.writeheader(); w.writerows(rows)
    print("legends", len(rows))


if __name__ == "__main__":
    main()
