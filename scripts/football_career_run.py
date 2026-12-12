"""All-Time Peak football career method, run 1 (METRICS v2.10, RULES v1.4).
Usage: python3 scripts/football_career_run.py [v1|v2|v3]   (v2 = with margin, METRICS v2.14, margins_v1 data; v3 = same rule, margins_v2 data; default v3)
Reads data/seasons/football_career_v1.csv, football_career_titles_v1.csv (+ football_career_margins_v1.csv for v2), writes results/football_career_<run>.csv.
"""
import csv, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

OPEN_END = 2026
WEIGHTS = {"T": 0.5, "G": 0.5}  # v2.10: T 0.40 and G 0.40, margin (0.20) not collected -> pro rata
WEIGHTS_M = {"T": 0.4, "M": 0.2, "G": 0.4}  # v2.14
TOP5 = "data/raw/football/top5_scorers_1995_2025.txt"
# Title seasons 1995+ in the top-5 leagues (keys of the raw file), from football_career_titles_v1.csv
MODERN = {"Ronaldo Nazário": ["ESP1996", "ESP2003"],
          "Lionel Messi": ["ESP2009", "ESP2011", "ESP2012", "ESP2016", "ESP2017", "ESP2018", "ESP2019", "ESP2020"],
          "Cristiano Ronaldo": ["EPL2007", "ESP2010", "ESP2013", "ESP2014", "ITA2020"],
          "Robert Lewandowski": ["GER2013", "GER2015", "GER2017", "GER2018", "GER2019", "GER2020", "GER2021", "ESP2022"],
          "Harry Kane": ["EPL2015", "EPL2016", "EPL2020", "GER2023", "GER2024", "GER2025"],
          "Kylian Mbappé": ["FRA2018", "FRA2019", "FRA2020", "FRA2021", "FRA2022", "FRA2023", "ESP2024", "ESP2025"],
          "Zlatan Ibrahimović": ["ITA2008", "ITA2011", "FRA2012", "FRA2013", "FRA2015"],
          "Thierry Henry": ["EPL2001", "EPL2003", "EPL2004", "EPL2005"]}
RAW_NAME = {"Ronaldo Nazário": "Ronaldo"}
BRIDGE = {"Lionel Messi", "Cristiano Ronaldo", "Robert Lewandowski", "Harry Kane", "Kylian Mbappé", "Zlatan Ibrahimović", "Thierry Henry"}


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def keys(years, typ):
    a, _, b = years.partition("–")
    a = int(a); b = int(b) if b else a
    if typ == "S":
        return {("S", y) for y in range(a, max(b, a + 1))}
    if typ == "C":
        return {("C", y) for y in range(a, b + 1)}
    if typ == "A":
        return {("A", y, t) for y in range(a, b + 1) for t in "MN"}
    raise ValueError(typ)


def margins(path="data/seasons/football_career_margins_v2.csv"):
    """{player: [margin per recorded title season]} (METRICS v2.14)."""
    out = {}
    for r in rows(path):
        if r["shared"] == "1":
            out.setdefault(r["player"], []).append(0.0)
        elif r["own"] and r["second"]:
            out.setdefault(r["player"], []).append(int(r["own"]) / int(r["second"]) - 1)
    raw = {}
    for line in open(TOP5, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        key, _, _, g, _ = line.rstrip("\n").split("#")
        raw[key] = [(b.split("/")[0], int(b.split("/")[-1])) for b in g.split(";") if b and b.split("/")[-1].isdigit()]
    for p, keys in MODERN.items():
        name = RAW_NAME.get(p, p)
        for k in keys:
            own = max(gl for n, gl in raw[k] if n == name)
            other = max(gl for n, gl in raw[k] if n != name)
            if other > own:
                raise ValueError(f"{p} not top scorer in {k}")
            out.setdefault(p, []).append(own / other - 1)
    return {p: sum(v) / len(v) for p, v in out.items()}, {p: len(v) for p, v in out.items()}


def era(mid):
    return "–1969" if mid < 1970 else ("1970–1989" if mid < 1990 else "1990–")


def load():
    car = {}
    for r in rows("data/seasons/football_career_v1.csv"):
        c = car.setdefault(r["player"], {"keys": set(), "apps": 0, "goals": 0})
        c["keys"] |= keys(r["years"], r["type"]); c["apps"] += int(r["apps"]); c["goals"] += int(r["goals"])
    for r in rows("data/seasons/football_career_titles_v1.csv"):
        car[r["player"]]["titles"] = int(r["titles"])
    for _n, c in car.items():
        ys = [k[1] for k in c["keys"]]
        c["seasons"] = len(c["keys"]); c["era"] = era((min(ys) + max(ys)) / 2); c["span"] = f"{min(ys)}–{max(ys)}"
    return car


def score(car, titles, goals, weights=WEIGHTS, marg=None):
    names = sorted(car)
    ts = {n: titles[n] / car[n]["seasons"] for n in names}
    gm = {n: goals[n] / car[n]["apps"] for n in names}
    zt = dict(zip(names, m.zscores([ts[n] for n in names]), strict=False))
    zg = {}
    for e in {car[n]["era"] for n in names}:
        grp = [n for n in names if car[n]["era"] == e]
        zg.update(zip(grp, m.zscores([gm[n] for n in grp]), strict=False))
    zm = {}
    if marg and "M" in weights:
        have = [n for n in names if n in marg]
        zm = dict(zip(have, m.zscores([marg[n] for n in have]), strict=False))
    sc = {}
    for n in names:
        if n in zm:
            sc[n] = weights["T"] * zt[n] + weights["M"] * zm[n] + weights["G"] * zg[n]
        else:
            wt = weights["T"] / (weights["T"] + weights["G"])
            sc[n] = wt * zt[n] + (1 - wt) * zg[n]
    return sc, ts, gm, zt, zg, zm


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "v3"
    car = load()
    W = WEIGHTS if run == "v1" else WEIGHTS_M
    mfile = {"v2": "data/seasons/football_career_margins_v1.csv", "v3": "data/seasons/football_career_margins_v2.csv"}.get(run)
    marg, nmarg = margins(mfile) if mfile else ({}, {})
    T0 = {n: c["titles"] for n, c in car.items()}; G0 = {n: c["goals"] for n, c in car.items()}
    sc, ts, gm, zt, zg, zm = score(car, T0, G0, W, marg)
    rk = m.ranks(sc)
    rng = random.Random(m.SEED); draws = {n: [] for n in car}
    for _ in range(1000):
        T = {n: sum(rng.random() < ts[n] for _ in range(car[n]["seasons"])) for n in car}
        G = {n: max(0, round(rng.gauss(G0[n], G0[n] ** 0.5))) for n in car}
        r = m.ranks(score(car, T, G, W, marg)[0])
        for n in car: draws[n].append(r[n])
    ci = {n: (sorted(v)[49], sorted(v)[949]) for n, v in draws.items()}
    wr = {n: [rk[n], rk[n]] for n in car}
    for _, w in m.weight_variants(W, 0.5):
        r = m.ranks(score(car, T0, G0, w, marg)[0])
        for n in car: wr[n][0] = min(wr[n][0], r[n]); wr[n][1] = max(wr[n][1], r[n])
    tiers = m.tiers(ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    out = []
    for n in sorted(car, key=lambda x: rk[x]):
        c = car[n]
        out.append({"rank": rk[n], "tier": tier_of[n], "player": n, "group": "bridge (depth A)" if n in BRIDGE else "career (depth C)",
                    "career": c["span"], "era": c["era"], "competitions": c["seasons"], "scorer_titles": c["titles"],
                    "title_rate": round(ts[n], 3), "league_apps": c["apps"], "league_goals": c["goals"], "goals_per_match": round(gm[n], 3),
                    "z_titles": round(zt[n], 2), "z_gpm_era": round(zg[n], 2),
                    "margin": round(marg[n], 3) if n in marg else "", "margin_seasons": nmarg.get(n, ""), "z_margin": round(zm[n], 2) if n in zm else "", "score": round(sc[n], 3),
                    "rank_p5": ci[n][0], "rank_p95": ci[n][1], "rank_weights_best": wr[n][0], "rank_weights_worst": wr[n][1]})
    os.makedirs("results", exist_ok=True)
    with open(f"results/football_career_{run}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for r in out:
        print(r["rank"], r["tier"], r["player"], r["scorer_titles"], r["title_rate"], r["goals_per_match"], r["margin"], r["margin_seasons"], r["score"], (r["rank_p5"], r["rank_p95"]), (r["rank_weights_best"], r["rank_weights_worst"]))


if __name__ == "__main__":
    main()
