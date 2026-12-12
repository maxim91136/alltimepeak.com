"""All-Time Peak basketball, model 1.4a (RULES "Model 1.4a"): the NBA field measured by FiveThirtyEight's RAPTOR wins above
replacement per season (CC BY 4.0, 1976-77 to 2021-22). Nothing from NBA.com.
Titles T: MVP awards (English Wikipedia list) + 0.5 per championship. The player's team per season comes from
databaseBasketball (to 2009-10, linked to FiveThirtyEight's team records) and from the Wikipedia roster file after;
champions from FiveThirtyEight's game file (to 2015) and the Wikipedia list of champions (2011–2026).
Usage: python3 scripts/nba_raptor_run.py -> results/nba_raptor_v2.csv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
import nba_run3 as r3
import nba_run4 as n4

OUT = "results/nba_raptor_v2.csv"


def main():
    db = n4.load_db()
    by_name = {}
    for (p, _y), e in db.items():
        by_name.setdefault(n4.norm(e["name"]), set()).add(p)
    team = {(p, y): e["team"] for (p, y), e in db.items()}
    E = n4.elo_file()
    _, champs, rec = n4.series_538(E)
    link, _ = n4.link_codes(db, rec)
    wiki_teams = r3.load_teams()
    finals = {}
    for l in open(f"{r3.RAW}/wikipedia_champions_2011_2026.txt", encoding="utf-8"):
        if not l.startswith("#"):
            finals[int(l.split(";")[0])] = l.strip().split(";")[1]
    mvp = {}
    for l in open("data/raw/nba/wikipedia_mvp.txt", encoding="utf-8"):
        if not l.startswith("#"):
            y, n = l.strip().split(";")
            mvp[int(y)] = n4.norm("Kareem Abdul-Jabbar" if n == "Lew Alcindor" else n)

    R = rl.read_gz("data/raw/open/fivethirtyeight/historical_RAPTOR_by_player.csv.gz")
    rv, rn = {}, {}
    for r in R:
        y = int(r["season"]) - 1                     # season 2022 = 2021-22, first year 2021
        rv.setdefault(y, {})[r["player_id"]] = float(r["war_total"])
        rn[r["player_id"]] = r["player_name"]
    rs = rl.season_ds(rv)
    rt, rx, unmatched = {}, {}, 0
    for pid, ss in rs.items():
        k = n4.norm(rn[pid])
        ids = by_name.get(k, set())
        n_mvp = n_ch = 0
        for y, _ in ss:
            n_mvp += mvp.get(y) == k
            if y <= n4.LAST_DB:
                c = [p for p in ids if (p, y) in db]
                t = link.get((team.get((c[0], y)), y)) if len(c) == 1 else None
                n_ch += bool(t) and champs.get(y + 1) == t
            else:
                t = wiki_teams.get(k, {}).get(y + 1)
                n_ch += bool(t) and finals.get(y + 1, "").startswith(t)
        unmatched += not ids and ss[0][0] <= n4.LAST_DB
        rt[pid] = (n_mvp + 0.5 * n_ch, len(ss))
        rx[pid] = {"mvp": n_mvp, "titles_career": n_ch}
    rows = rl.score(rs, rt, rn, extra=rx)
    rl.write(rows, OUT)
    print("RAPTOR seasons", min(rv), "-", max(rv), "players scored:", len(rows), "early players without databaseBasketball match:", unmatched)
    rl.show(rows, 15)


if __name__ == "__main__":
    main()
