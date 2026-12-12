"""All-Time Peak tennis runs: singles Elo, Open Era.
Run 1 (METRICS v2.15, RULES v1.4) and run 2 with strength E and competition S (METRICS v2.19, RULES v1.5).
Usage:
  mkdir -p /tmp/tennis_raw && tar -xzf data/raw/tennis/sackmann_atp_wta_matches_1968_2026.tar.gz -C /tmp/tennis_raw
  python3 scripts/tennis_run.py /tmp/tennis_raw [v1|v2]
Writes results/tennis_{atp,wta}_v1.csv or _v2.csv.
Data: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0 (https://github.com/JeffSackmann), via the archival mirror.
"""
import csv, glob, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

LAST_FULL_SEASON = 2025
MIN_MATCHES = 20
ROUND = {"Q1": 0, "Q2": 1, "Q3": 2, "Q4": 3, "R128": 10, "R64": 11, "R32": 12, "R16": 13, "RR": 14, "ER": 9, "BR": 16,
         "QF": 15, "SF": 17, "F": 18}


def k_factor(n):
    return 250 / (n + 5) ** 0.4


def load(folder, tour):
    rows = []
    for f in sorted(glob.glob(os.path.join(folder, tour, f"{tour}_matches_[0-9][0-9][0-9][0-9].csv"))):
        with open(f, encoding="utf-8", errors="replace") as fh:
            for r in csv.DictReader(fh):
                if not r["winner_id"] or not r["loser_id"] or "W/O" in r["score"].upper() or "WALKOVER" in r["score"].upper():
                    continue
                rows.append(r)
    rows.sort(key=lambda r: (r["tourney_date"], r["tourney_id"], ROUND.get(r["round"], 14), int(r["match_num"] or 0)))
    return rows


def run(folder, tour, version="v1"):
    rows = load(folder, tour)
    elo, n, name = {}, {}, {}
    played = {}                      # (pid, year) -> matches
    year_end = {}                    # (pid, year) -> elo after last match of the year
    slams = {}                       # pid -> [years of Grand Slam titles]
    for r in rows:
        y = int(r["tourney_date"][:4])
        w, l = r["winner_id"], r["loser_id"]
        name[w] = r["winner_name"]; name[l] = r["loser_name"]
        ew, el = elo.get(w, 1500.0), elo.get(l, 1500.0)
        pw = 1 / (1 + 10 ** ((el - ew) / 400))
        elo[w] = ew + k_factor(n.get(w, 0)) * (1 - pw)
        elo[l] = el - k_factor(n.get(l, 0)) * (1 - pw)
        n[w] = n.get(w, 0) + 1; n[l] = n.get(l, 0) + 1
        for p in (w, l):
            played[(p, y)] = played.get((p, y), 0) + 1
            year_end[(p, y)] = elo[p]
        if r["tourney_level"] == "G" and r["round"] == "F":
            slams.setdefault(w, []).append(y)
    years = sorted({y for _, y in played if y <= LAST_FULL_SEASON})
    seasons = {}                     # pid -> [(year, d, elo, rivals)]
    for y in years:
        elig = {p: year_end[(p, yy)] for (p, yy) in played if yy == y and played[(p, yy)] >= MIN_MATCHES}
        vals = list(elig.values())
        ranked = sorted(elig, key=lambda q: -elig[q])
        for p, v in elig.items():
            rivals = [elig[q] for q in ranked if q != p][:m.FIELD_N]   # v2.19: top 10 without the athlete
            seasons.setdefault(p, []).append((y, m.season_d(v, vals), v, sum(rivals) / len(rivals)))
    v2 = version == "v2"
    W = m.WEIGHTS_ELO if v2 else m.WEIGHTS
    pop, ds_by, tit, el_by, fi_by = {}, {}, {}, {}, {}
    for p, ss in seasons.items():
        ss.sort()
        if len(ss) < m.D_BEST:
            continue
        ds = [s_[1] for s_ in ss]
        won = sum(1 for y in slams.get(p, []) if y <= LAST_FULL_SEASON)
        key = name[p]
        ds_by[key] = ds; tit[key] = (won, 4 * len(ss))
        el_by[key] = [s_[2] for s_ in ss]; fi_by[key] = [s_[3] for s_ in ss]
        pop[key] = m.blocks(ds, *tit[key], el_by[key] if v2 else None, fi_by[key] if v2 else None)
    ref = m.relevant(ds_by)
    sc = m.composite(pop, W, ref=ref); rk = m.ranks(sc)
    rk_e = m.ranks(m.composite(pop, m.WEIGHTS_EFFICIENCY, ref=ref))
    rk_old = m.ranks(m.composite(pop, m.WEIGHTS, ref=ref))
    ci, rank_ci = m.bootstrap(ds_by, tit, ref=ref, weights=W, elos=el_by if v2 else None, fields=fi_by if v2 else None)
    wr = m.rank_range_over_weights(pop, W, ref=ref)
    tiers = m.tiers(rank_ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    pid_of = {name[p]: p for p in seasons}
    out = []
    for key in sorted(sc, key=lambda x: rk[x]):
        b = pop[key]; ss = seasons[pid_of[key]]
        best = max(ss, key=lambda s_: s_[2])
        out.append({"rank": rk[key], "tier": tier_of[key], "player": key, "seasons": f"{ss[0][0]}–{ss[-1][0]}", "eligible_seasons": len(ss),
                    "slams": tit[key][0], "peak_elo": round(best[2]), "peak_year": best[0],
                    "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3), "score": round(sc[key], 3),
                    "rank_p5": rank_ci[key][0], "rank_p95": rank_ci[key][1], "rank_weights_best": wr[key][0], "rank_weights_worst": wr[key][1],
                    "rank_efficiency": rk_e[key]})
        if v2:
            out[-1].update({"E": round(b["E"]), "S": round(b["S"]), "rank_without_elo": rk_old[key]})
    path = f"results/tennis_{tour}_{version}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        wri = csv.DictWriter(f, fieldnames=list(out[0])); wri.writeheader(); wri.writerows(out)
    print(tour, "matches", len(rows), "players with 5+ seasons", len(pop), "reference", len(ref))
    for r in out[:15]:
        print(r["rank"], r["tier"], r["player"], r["seasons"], r["eligible_seasons"], r["slams"], r["peak_elo"], r["peak_year"], r["D"], r["P"], r["L"], r["T"],
              r.get("E"), r.get("S"), r["score"], (r["rank_p5"], r["rank_p95"]), "w", (r["rank_weights_best"], r["rank_weights_worst"]), "old", r.get("rank_without_elo"))
    field = {}
    for ss in seasons.values():
        for y, _d, v, _f in ss:
            field.setdefault(y, []).append(v)
    print("top-10 mean Elo by year:", " ".join(f"{y}:{round(sum(sorted(v)[-10:]) / 10)}" for y, v in sorted(field.items()) if y % 3 == 0))
    return out


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "tennis_raw")
    version = sys.argv[2] if len(sys.argv) > 2 else "v1"
    for tour in ("atp", "wta"):
        res = run(folder, tour, version)
        for who in ("Rod Laver", "Bjorn Borg", "Pete Sampras", "Roger Federer", "Rafael Nadal", "Novak Djokovic", "Carlos Alcaraz", "Jannik Sinner",
                    "Steffi Graf", "Martina Navratilova", "Chris Evert", "Serena Williams", "Margaret Court", "Aryna Sabalenka", "Iga Swiatek"):
            r = next((x for x in res if x["player"] == who), None)
            if r:
                print("CHECK", who, r["rank"], r["tier"], (r["rank_p5"], r["rank_p95"]), "eff", r["rank_efficiency"], r["slams"], r["eligible_seasons"])
