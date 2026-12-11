"""All-Time Peak team fields from honours (RULES v1.35): points per honour, only honours from the window start; a player with half
or more of his honours before the window goes to the legends. Usage: python3 scripts/honours_run.py"""
import csv

FIELDS = {"football_women": {"name": "Football, women", "first": 2001, "points": {"POY": 3, "BALL": 2, "BOOT": 1},
                             "why": "half or more of her honours before 2001 (no yearly FIFA women's award yet)"},
          "hockey_men": {"name": "Field hockey, men", "first": 1998, "points": {"POY": 3}, "why": ""},
          "hockey_women": {"name": "Field hockey, women", "first": 1998, "points": {"POY": 3}, "why": ""},
          "hockey_ice_women": {"name": "Ice hockey, women", "first": 1999, "points": {"G": 2, "D": 2, "F": 2}, "why": "half or more of her directorate awards before 1999 (not given at every tournament yet)"},
          "rugby_men": {"name": "Rugby union, men", "first": 2001, "points": {"POY": 3}, "why": ""},
          # RULES v1.53: MMA, world-title fights won; UFC 1, interim half, other promotions 0.75
          "mma_men": {"name": "MMA, men", "first": 2001, "points": {"U": 1, "UI": 0.5, "O": 0.75, "OI": 0.375}, "why": "half or more of his title-fight wins before 2001 (Unified Rules)"},
          "mma_women": {"name": "MMA, women", "first": 2001, "points": {"U": 1, "UI": 0.5, "O": 0.75, "OI": 0.375}, "why": "half or more of her title-fight wins before 2001 (Unified Rules)"},
          # RULES v1.62: golf, darts, squash, sumo, table tennis (data/raw/honours/<key>.txt from scripts/titles_more.py)
          "golf_men": {"name": "Golf, men", "first": 1934, "points": {"M": 1}, "why": "half or more of his majors before 1934 (not all four majors yet)"},
          "golf_women": {"name": "Golf, women", "first": 1950, "points": {"M": 1}, "why": "half or more of her majors before 1950 (before the LPGA)"},
          "darts_men": {"name": "Darts, men", "first": 1978, "points": {"P": 1, "B": 1, "S": 0.75}, "why": ""},
          "darts_women": {"name": "Darts, women", "first": 2001, "points": {"W": 1}, "why": ""},
          "squash_men": {"name": "Squash, men", "first": 1976, "points": {"W": 1, "B": 1}, "why": ""},
          "squash_women": {"name": "Squash, women", "first": 1976, "points": {"W": 1, "B": 1}, "why": ""},
          "sumo_men": {"name": "Sumo", "first": 1958, "points": {"Y": 1}, "why": "half or more of his championships before 1958 (fewer tournaments a year)"},
          "tt_men": {"name": "Table tennis, men", "first": 1957, "points": {"W": 1, "O": 1}, "why": "half or more of his titles before 1957 (World Championships every year)"},
          "karate_men": {"name": "Karate, men", "first": 1980, "points": {"W": 1, "O": 1}, "why": "half or more of his titles before 1980 (no women's events yet)"},   # RULES v1.69
          "karate_women": {"name": "Karate, women", "first": 1980, "points": {"W": 1, "O": 1}, "why": ""},
          # RULES v1.70: women's fields (data/raw/honours/<key>.txt from scripts/women_more.py)
          "handball_women": {"name": "Handball, women", "first": 2004, "points": {"WPOY": 3, "MVP": 2, "TOP": 1}, "why": "half or more of her honours before 2004 (as for the men)"},
          "basketball_women": {"name": "Basketball, women", "first": 1997, "points": {"MVP": 3, "FMVP": 2, "WCMVP": 2}, "why": "half or more of her honours before 1997 (before the WNBA)"},
          "cycling_women": {"name": "Road cycling, women", "first": 1988, "points": {"G": 1, "M": 1, "W": 1}, "why": "half or more of her big wins before 1988 (no women's Grand Tour yet)"},
          "tt_women": {"name": "Table tennis, women", "first": 1957, "points": {"W": 1, "O": 1}, "why": "half or more of her titles before 1957 (World Championships every year)"}}


def run(key, cfg):
    rows = [l.rstrip("\n").split("|") for l in open(f"data/raw/honours/{key}.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
    by = {}
    for y, h, p in rows:
        by.setdefault(p, []).append((int(y), h))
    early = {p for p, hs in by.items() if sum(y < cfg["first"] for y, _ in hs) * 2 >= len(hs)}
    out = []
    for p, hs in by.items():
        if p in early:
            continue
        inside = [(y, h) for y, h in hs if y >= cfg["first"]]
        cnt = {k: sum(1 for _, h in inside if h == k) for k in cfg["points"]}
        out.append({"player": p, "points": sum(cfg["points"][k] * n for k, n in cnt.items()), **{k.lower(): n for k, n in cnt.items()},
                    "first_year": min(y for y, _ in inside), "last_year": max(y for y, _ in inside)})
    out.sort(key=lambda r: (-r["points"], -r.get("poy", 0), r["player"]))  # ties: shared rank
    rk, last = 0, None
    for i, r in enumerate(out, 1):
        k = (r["points"], r.get("poy", 0))
        rk = rk if k == last else i
        last = k
        r["rank"] = rk
    cols = ["rank", "player", "points"] + [k.lower() for k in cfg["points"]] + ["first_year", "last_year"]
    with open(f"results/{key}_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
    leg = [{"player": p, "field": cfg["name"], "seasons_recorded": f"{min(y for y, _ in by[p])}–{max(y for y, _ in by[p])}",
            "seasons_in_window": sum(y >= cfg["first"] for y, _ in by[p]), "seasons_all": len(by[p]), "why": cfg["why"]} for p in sorted(early)]
    if leg:
        with open(f"results/window_out_{key}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(leg[0])); w.writeheader(); w.writerows(leg)
    print(key, [(r["rank"], r["player"], r["points"]) for r in out[:8]], "| legends", len(leg))


def main():
    for k, c in FIELDS.items():
        run(k, c)


if __name__ == "__main__":
    main()
