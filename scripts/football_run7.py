"""All-Time Peak football run 7 (METRICS v2.41, RULES v1.12): every league-season with the best measure the open data hold,
goals and assists from 2009-10 (run 6 values), goals alone before (run 5 values). Usage: python3 scripts/football_run7.py"""
import csv, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
import football_run5 as f5
import football_run6 as f6
from alltimepeak import model as m


def goal_seasons():
    """Run-5 season values (league goals), display names, clubs and champions, built as in football_run5.main."""
    goals, names, club, games = f5.load_goals()
    run3 = f5.load_run3()
    champ = {(lg, s): f5.rebuilt_champion(lg, s, games[(lg, s)]) for (lg, s) in goals}
    for (lg, s), (c, _) in run3.items():
        if (lg, s) in champ and c:
            champ[(lg, s)] = c
    alias = {}
    for (lg, s), (_, rows) in run3.items():
        if s > f5.LAST_FULL or (lg, s) not in goals:
            continue
        for n_, _, g in rows:
            k = f5.key(n_)
            if k in goals[(lg, s)]:
                continue
            c = [x for x, v in goals[(lg, s)].items() if v == g and (x[-4:] == k[-4:] or x in k or k in x)]
            if len(c) == 1:
                alias[k] = c[0]
    key2 = lambda n_: alias.get(f5.key(n_), f5.key(n_))
    vals = dict(goals)
    for (lg, s), (c, rows) in run3.items():
        if (s > f5.LAST_FULL or (lg, s) not in goals) and rows:   # also La Liga 2016-17, which the goals file does not have (v1.84)
            vals[(lg, s)] = {key2(n_): g for n_, _, g in rows}
            champ[(lg, s)] = c
            for n_, cl, _ in rows:
                names.setdefault(key2(n_), n_); club[(lg, s, key2(n_))] = cl
    return vals, names, club, champ


def main():
    vals5, names, club, champ = goal_seasons()
    g6, a6, team6 = f6.load()
    v6 = f6.season_values(g6, a6, 0.62, 0.38)
    # --- join run-6 names (surname + initial) to run-5 players: same surname and initial, same goals, same league-season
    by_ident = {}
    for (lg, s), d in vals5.items():
        for k5 in d:
            nm = names.get(k5, k5).replace("ß", "ss")
            for i in {f6.full_ident(nm), f6.akey(nm)}:          # "Messi L." and one-word names ("Neymar", "Son Heung-min")
                by_ident.setdefault((lg, s, i), []).append(k5)
    votes = {}
    for (lg, s), d in g6.items():
        for k, n in d.items():
            cand = sorted(set(by_ident.get((lg, s, k), [])))
            same = [k5 for k5 in cand if vals5[(lg, s)].get(k5) == n]
            c = same if len(same) == 1 else cand          # the two goal files differ by a goal now and then
            if len(c) == 1:
                votes.setdefault((lg, k), Counter())[c[0]] += 1
    join = {}
    for k, v in votes.items():
        top, n = v.most_common(1)[0]
        if n >= 0.75 * sum(v.values()):
            join[k] = top                             # k = (league, run-6 name): the same initial can be two players in two leagues
    for d in list(g6.values()) + list(a6.values()):    # names run 6 already told apart carry the run-5 key (RULES v1.84)
        for k in d:
            if "#" in k:
                for lg in f5.FILES:
                    join.pop((lg, k), None)
                    if k.split("#")[1] in names:
                        join[(lg, k)] = k.split("#")[1]
    print("run-6 names:", len({k for d in list(g6.values()) + list(a6.values()) for k in d}), "joined to run 5:", len(join),
          "ambiguous (two run-5 players):", sum(1 for v in votes.values() if len(v) > 1))
    spelled = {}
    for _key, d in list(g6.items()) + list(a6.items()):
        for k in d:
            spelled.setdefault(k, k)
    disp = dict(names)
    six = {}
    for r in csv.DictReader(open("results/football_v6.csv", encoding="utf-8")):
        six[r["player"]] = r
    # --- season values: run 6 where it exists, run 5 elsewhere
    vals, measured, gcount, acount = {}, set(), {}, {}
    for (lg, s), d in vals5.items():
        if (lg, s) in v6:
            continue
        vals[(lg, s)] = d
        for k, n in d.items():
            gcount[(lg, s, k)] = n
    for (lg, s), d in v6.items():
        out = {}
        for k, x in d.items():
            p = join.get((lg, k), "r6:" + k)
            out[p] = max(out.get(p, x), x)
            measured.add((lg, s))
            gcount[(lg, s, p)] = g6.get((lg, s), {}).get(k, 0)
            acount[(lg, s, p)] = a6.get((lg, s), {}).get(k, 0)
            if (lg, s, k) in team6:
                club[(lg, s, p)] = team6[(lg, s, k)]
            if p.startswith("r6:"):
                disp.setdefault(p, None)
        vals[(lg, s)] = out
    # display names for unjoined run-6 players: the run-6 list's full name where it has one
    from_six = {f6.full_ident(n): n for n in six if " " in n}
    from_six.update({f6.akey(n): n for n in six})
    def plain(k):                                      # "sorloth a" -> "Sorloth A." (spelling of the source, initial only)
        t = k.split()
        return t[0].capitalize() + " " + t[1].upper() + "." if len(t) == 2 else k
    for p in [p for p in disp if p.startswith("r6:")]:
        disp[p] = from_six.get(p[3:], plain(p[3:]))
    print("league-seasons with assists:", len(measured), "goals only:", len(vals) - len(measured))
    seasons, lg_of = {}, {}
    for (lg, s), d in vals.items():
        for p, dd in rl.season_ds({s: d}, field_n=10).items():
            for y, x in dd:
                seasons.setdefault(p, []).append((y, x)); lg_of.setdefault((p, y), []).append((x, lg))
    for p in seasons:                                  # two leagues in one season (winter transfer): keep the better
        best = {}
        for y, x in seasons[p]:
            best[y] = max(best.get(y, x), x)
        seasons[p] = sorted(best.items())
    lg1 = {(p, y): max(v)[1] for (p, y), v in lg_of.items()}
    ls = {}
    for r in csv.DictReader(open("data/seasons/football_league_strength_v2.csv", encoding="utf-8")):
        ls[("EPL" if r["league"] == "ENG" else r["league"], int(r["season"]))] = float(r["mean_elo"])
    bdo = {}
    for r in csv.reader(open("data/seasons/football_award_podiums_v1.csv", encoding="utf-8")):
        if r and r[0] == "BDO":
            bdo.setdefault(f5.key(r[2]), set()).add(int(r[1]))
            bdo.setdefault("r6:" + f6.full_ident(r[2]), set()).add(int(r[1]))
    tit, extra, fields = {}, {}, {}
    for p, ss in seasons.items():
        ys = [y for y, _ in ss]
        b = sum(1 for y in bdo.get(p, ()) if ys[0] <= y <= ys[-1] + 1)
        lt = 0
        for y in ys:
            lg = lg1[(p, y)]
            c, ch = club.get((lg, y, p), ""), champ.get((lg, y))
            if ch and (lg, y) not in f5.NO_CHAMP and c and f5.same_club(ch, c):
                lt += 1
        tit[p] = (b + 0.5 * lt, len(ys))
        extra[p] = {"leagues": ",".join(sorted({lg1[(p, y)] for y in ys})),
                    "goals": sum(gcount.get((lg1[(p, y)], y, p), 0) for y in ys),
                    "assists": sum(acount.get((lg1[(p, y)], y, p), 0) for y in ys),
                    "seasons_with_assists": sum(1 for y in ys if (lg1[(p, y)], y) in measured),
                    "ballon_dor": b, "league_titles": lt}
        fields[p] = []
        for y in ys:
            lg = lg1[(p, y)]
            yy = max([s for (l2, s) in ls if l2 == lg and s <= y], default=None)
            fields[p].append(ls.get((lg, yy)))
    rows = rl.score(seasons, tit, disp, weights=m.WEIGHTS_TEAM_S, extra=extra, fields=fields)
    for r in rows:
        r["S"] = round(r["S"])
    rl.write(rows, "results/football_v7.csv")
    print("scored:", len(rows))
    rl.show(rows, 25, ("rank", "tier", "player", "seasons", "eligible_seasons", "seasons_with_assists", "goals", "assists", "ballon_dor",
                       "league_titles", "D", "P", "L", "T", "S", "score", "rank_p5", "rank_p95"))
    for who in ("Thomas Müller", "Gerd Müller", "Kevin De Bruyne", "Toni Kroos", "Andrés Iniesta", "Xavi", "Zinedine Zidane"):
        r = [x for x in rows if x["player"] == who]
        print("CHECK", who, (r[0]["rank"], r[0]["tier"], r[0]["seasons_with_assists"], r[0]["rank_p5"], r[0]["rank_p95"]) if r else "not listed")


if __name__ == "__main__":
    main()
