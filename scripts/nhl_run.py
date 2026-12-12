"""All-Time Peak NHL skaters: whole field over the season scoring leaders (METRICS v2.27, RULES v1.4).
Usage: python3 scripts/nhl_run.py   -> results/nhl_v1.csv
Data: data/raw/nhl/wikipedia_scoring_leaders_1917_2025.txt (season start year;player;team;GP;G;A),
      data/raw/nhl/wikipedia_awards.txt (HART and ROSS by season start year, CUP by final year)."""
import csv, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

LEAD = "data/raw/nhl/wikipedia_scoring_leaders_1917_2025.txt"
AWARDS = "data/raw/nhl/wikipedia_awards.txt"
A_MAIN = 0.75
ALIAS = {"aurele joliat": "aurel joliat", 'cecil "babe" dye': "babe dye", "cecil dye": "babe dye", "john bucyk": "johnny bucyk", "ken wharram": "kenny wharram",
         "syl apps, jr": "syl apps jr", "syl apps jr.": "syl apps jr", "pete mahovlich": "peter mahovlich", 'george "goldie" prodgers': "goldie prodgers"}
SHORT = {"NY Rangers": "New York Rangers", "NY Islanders": "New York Islanders"}


def key(name):
    k = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().strip(" ^~*")
    return ALIAS.get(k, k)


def load():
    rows = []
    for line in open(LEAD, encoding="utf-8"):
        y, p, t, gp, g, a = line.rstrip("\n").split(";")
        rows.append({"y": int(y), "name": p, "k": key(p), "team": t, "gp": int(gp), "g": int(g), "a": int(a)})
    aw, sec = {"HART": {}, "ROSS": {}, "CUP": {}}, None
    for line in open(AWARDS, encoding="utf-8"):
        line = line.rstrip("\n")
        if ";" not in line:
            sec = "CUP" if line.startswith("CUP") else line
            continue
        y, v = line.split(";", 1)
        if "cancelled" in v or v == "—":
            continue
        aw[sec][int(y)] = v.strip(" ^~") if sec == "CUP" else key(v)
    return rows, aw


def won_cup(team, champion):
    if not champion or "/" in team or "SenatorsToronto" in team:
        return False                                 # traded during the season: no credit (rule: the team the table lists)
    team = SHORT.get(team, team)
    return champion.replace("Black Hawks", "Blackhawks").startswith(team.replace("Black Hawks", "Blackhawks"))


def compute(rows, aw, a):
    by_y = {}
    for r in rows:
        by_y.setdefault(r["y"], []).append(r)
    seasons, names = {}, {}
    for y, rs in sorted(by_y.items()):
        vals = [(r["g"] + a * r["a"]) / r["gp"] for r in rs]
        for r, v in zip(rs, vals, strict=False):
            seasons.setdefault(r["k"], []).append((y, m.season_d(v, vals, field_n=len(vals)), r))
            names[r["k"]] = min(names.get(r["k"], r["name"]), r["name"], key=len)   # shortest spelling as display name
    pop, ds_by, tit, extra = {}, {}, {}, {}
    for k, ss in seasons.items():
        if len(ss) < m.D_BEST:
            continue
        ds = [d for _, d, _ in ss]
        hart = sum(1 for y, _, _ in ss if aw["HART"].get(y) == k)
        cups = sum(1 for y, _, r in ss if won_cup(r["team"], aw["CUP"].get(y + 1)))
        ds_by[k] = ds; tit[k] = (hart + 0.5 * cups, len(ss)); pop[k] = m.blocks(ds, *tit[k]); extra[k] = (hart, cups)
    return seasons, names, pop, ds_by, tit, extra


def cross_check(rows, aw):
    by_y, bad, n = {}, [], 0
    for r in rows:
        by_y.setdefault(r["y"], []).append(r)
    for y, k in sorted(aw["ROSS"].items()):
        if y not in by_y:
            continue
        top = max(by_y[y], key=lambda r: (r["g"] + r["a"], r["g"]))
        n += 1
        if top["k"] != k:
            bad.append((y, top["name"], k))
    return n, bad


def main():
    rows, aw = load()
    n, bad = cross_check(rows, aw)
    print("cross-check points leader vs Art Ross:", n, "seasons, mismatches", bad)
    seasons, names, pop, ds_by, tit, extra = compute(rows, aw, A_MAIN)
    ref = m.relevant(ds_by)
    sc = m.composite(pop, ref=ref); rk = m.ranks(sc)
    rk_e = m.ranks(m.composite(pop, m.WEIGHTS_EFFICIENCY, ref=ref))
    _, rank_ci = m.bootstrap(ds_by, tit, ref=ref)
    wr = m.rank_range_over_weights(pop, ref=ref)
    alt = []
    for a in (0.5, 1.0):
        _, _, p2, d2, _, _ = compute(rows, aw, a)
        alt.append(m.ranks(m.composite(p2, ref=m.relevant(d2))))
    tiers = m.tiers(rank_ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    out = []
    for k in sorted(sc, key=lambda x: rk[x]):
        ss = seasons[k]; b = pop[k]; best = max(ss, key=lambda s: s[1]); ra = [x[k] for x in alt] + [rk[k]]
        out.append({"rank": rk[k], "tier": tier_of[k], "player": names[k], "seasons": f"{ss[0][0]}–{ss[-1][0]}", "listed_seasons": len(ss),
                    "hart_trophies": extra[k][0], "stanley_cups_in_listed_seasons": extra[k][1], "best_d": round(best[1], 2), "best_d_season": best[0],
                    "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3), "score": round(sc[k], 3),
                    "rank_p5": rank_ci[k][0], "rank_p95": rank_ci[k][1], "rank_weights_best": wr[k][0], "rank_weights_worst": wr[k][1],
                    "rank_efficiency": rk_e[k], "rank_assist_weight_best": min(ra), "rank_assist_weight_worst": max(ra)})
    with open("results/nhl_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("rows", len(rows), "players listed", len(seasons), "with 5+ listed seasons", len(pop), "reference", len(ref))
    for r in out[:25]:
        print(r["rank"], r["tier"], r["player"], r["seasons"], r["listed_seasons"], r["hart_trophies"], r["stanley_cups_in_listed_seasons"], r["best_d"], r["best_d_season"],
              r["D"], r["P"], r["L"], r["T"], r["score"], (r["rank_p5"], r["rank_p95"]), "eff", r["rank_efficiency"], "a", (r["rank_assist_weight_best"], r["rank_assist_weight_worst"]))
    return out


if __name__ == "__main__":
    main()
