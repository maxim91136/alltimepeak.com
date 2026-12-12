"""All-Time Peak NFL: quarterbacks 1999–2024 (METRICS v2.7; v2 = Super Bowl starters from a fixed list, METRICS v2.24).
Usage: nfl_run.py <player_stats_season.csv> [v1|v2]"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

# AP MVP (season) – English Wikipedia "AP NFL Most Valuable Player", rev. 1389068261; 2003 shared
MVP = {1999: ["Kurt Warner"], 2001: ["Kurt Warner"], 2002: ["Rich Gannon"], 2003: ["Peyton Manning", "Steve McNair"], 2004: ["Peyton Manning"],
       2007: ["Tom Brady"], 2008: ["Peyton Manning"], 2009: ["Peyton Manning"], 2010: ["Tom Brady"], 2011: ["Aaron Rodgers"], 2013: ["Peyton Manning"],
       2014: ["Aaron Rodgers"], 2015: ["Cam Newton"], 2016: ["Matt Ryan"], 2017: ["Tom Brady"], 2018: ["Patrick Mahomes"], 2019: ["Lamar Jackson"],
       2020: ["Aaron Rodgers"], 2021: ["Aaron Rodgers"], 2022: ["Patrick Mahomes"], 2023: ["Lamar Jackson"], 2024: ["Josh Allen"]}
# Super Bowl champion team by season – English Wikipedia "List of Super Bowl champions", rev. 1381077570
SB = {1999: "STL", 2000: "BAL", 2001: "NE", 2002: "TB", 2003: "NE", 2004: "NE", 2005: "PIT", 2006: "IND", 2007: "NYG", 2008: "PIT", 2009: "NO",
      2010: "GB", 2011: "NYG", 2012: "BAL", 2013: "SEA", 2014: "NE", 2015: "DEN", 2016: "NE", 2017: "PHI", 2018: "NE", 2019: "KC", 2020: "TB",
      2021: "LA", 2022: "KC", 2023: "KC", 2024: "PHI"}
W = {"epa": .35, "anya": .30, "td": .15, "int": .10, "ypg": .10}

R = [r for r in csv.DictReader(open(sys.argv[1])) if r["season_type"] == "REG" and r["position"] == "QB"]
f = lambda r, k: float(r[k] or 0)
by_season = {}
for r in R:
    by_season.setdefault(int(r["season"]), []).append(r)
starter = {}
for y, team in SB.items():
    qbs = [r for r in by_season.get(y, []) if r["recent_team"] == team]
    if qbs:
        starter[y] = max(qbs, key=lambda r: f(r, "attempts"))["player_display_name"]
VERSION = sys.argv[2] if len(sys.argv) > 2 else "v1"
# Winning Super Bowl starting quarterback by season – English Wikipedia "List of Super Bowl starting quarterbacks", rev. 1388420014
SB_STARTER = {1999: "Kurt Warner", 2000: "Trent Dilfer", 2001: "Tom Brady", 2002: "Brad Johnson", 2003: "Tom Brady", 2004: "Tom Brady",
              2005: "Ben Roethlisberger", 2006: "Peyton Manning", 2007: "Eli Manning", 2008: "Ben Roethlisberger", 2009: "Drew Brees",
              2010: "Aaron Rodgers", 2011: "Eli Manning", 2012: "Joe Flacco", 2013: "Russell Wilson", 2014: "Tom Brady", 2015: "Peyton Manning",
              2016: "Tom Brady", 2017: "Nick Foles", 2018: "Tom Brady", 2019: "Patrick Mahomes", 2020: "Tom Brady", 2021: "Matthew Stafford",
              2022: "Patrick Mahomes", 2023: "Patrick Mahomes", 2024: "Jalen Hurts"}
if VERSION == "v2":
    starter = dict(SB_STARTER)
seasons, names = {}, {}
for y, rows in sorted(by_season.items()):
    el = [r for r in rows if f(r, "attempts") >= 200]
    if len(el) < 10:
        continue
    comp = {}
    for r in el:
        att, sk = f(r, "attempts"), f(r, "sacks")
        comp[r["player_id"]] = {"epa": f(r, "passing_epa") / (att + sk), "anya": (f(r, "passing_yards") + 20 * f(r, "passing_tds") - 45 * f(r, "interceptions") - f(r, "sack_yards")) / (att + sk),
                                "td": f(r, "passing_tds") / att, "int": -f(r, "interceptions") / att, "ypg": f(r, "passing_yards") / max(1, f(r, "games"))}
        names[r["player_id"]] = r["player_display_name"]
    ids = list(comp)
    z = {k: dict(zip(ids, m.zscores([comp[i][k] for i in ids]), strict=False)) for k in W}
    mv = {i: sum(W[k] * z[k][i] for k in W) for i in ids}
    vals = list(mv.values())
    for i in ids:
        seasons.setdefault(i, []).append((y, m.season_d(mv[i], vals)))
titles, pop, ds_by = {}, {}, {}
for i, ss in seasons.items():
    if len(ss) < m.D_BEST:
        continue
    n = names[i]; yrs = [y for y, _ in ss]
    mvp = sum(1 for y in yrs if n in MVP.get(y, [])); sb = sum(1 for y in yrs if starter.get(y) == n)
    ds = [d for _, d in ss]
    titles[i] = (mvp + 0.5 * sb, len(ss)); ds_by[i] = ds
    pop[i] = m.blocks(ds, *titles[i]); pop[i]["_mvp"], pop[i]["_sb"] = mvp, sb
blk = {i: {k: v for k, v in b.items() if not k.startswith("_")} for i, b in pop.items()}
ref = m.relevant(ds_by)
sc = m.composite(blk, ref=ref); rk = m.ranks(sc)
rk_e = m.ranks(m.composite(blk, m.WEIGHTS_EFFICIENCY, ref=ref))
ci, rank_ci = m.bootstrap(ds_by, titles, ref=ref)
wr = m.rank_range_over_weights(blk, ref=ref)
tiers = m.tiers(rank_ci); tier_of = {n: k + 1 for k, t in enumerate(tiers) for n in t}
rows = []
for i in sorted(sc, key=lambda x: rk[x]):
    b = pop[i]; ss = seasons[i]
    rows.append({"rank": rk[i], "tier": tier_of[i], "quarterback": names[i], "seasons": f"{ss[0][0]}–{ss[-1][0]}", "eligible_seasons": len(ss),
                 "mvp": b["_mvp"], "super_bowls_as_starter": b["_sb"], "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3),
                 "score": round(sc[i], 3), "rank_p5": rank_ci[i][0], "rank_p95": rank_ci[i][1], "rank_weights_best": wr[i][0], "rank_weights_worst": wr[i][1],
                 "rank_efficiency": rk_e[i], "flags": "career began before 1999: cut off" if ss[0][0] <= 1999 else ""})
with open(f"results/nfl_qb_{VERSION}.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("QBs with 5+ eligible seasons:", len(pop), "reference:", len(ref), "SB starters:", starter)
for r in rows[:12]:
    print(r["rank"], r["tier"], r["quarterback"], r["seasons"], r["mvp"], r["super_bowls_as_starter"], r["D"], r["P"], r["L"], r["T"], r["score"], (r["rank_p5"], r["rank_p95"]), (r["rank_weights_best"], r["rank_weights_worst"]), "eff", r["rank_efficiency"], r["flags"])
