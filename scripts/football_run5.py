"""All-Time Peak football run 5 (METRICS v2.32, RULES v1.6): every league goal (schochastics goals_time),
league strength from a new club Elo over 1.3 million results to 2025.
Usage: python3 scripts/football_run5.py -> data/seasons/football_league_strength_v2.csv, results/football_v5.csv"""
import csv, gzip, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
import football_elo as fe
from alltimepeak import model as m

G = "data/raw/open/football_schochastics/"
FILES = {"GER": "bundesliga", "EPL": "eng-premier-league", "ESP": "esp-primera-division", "ITA": "ita-serie-a", "FRA": "fra-ligue-1"}
LAST_FULL = 2023                      # last complete season in the goals file (start year)
RUN3 = "data/raw/football/top5_scorers_1995_2025.txt"
ELO_LG = {"england": "ENG", "spain": "ESP", "italy": "ITA", "germany": "GER", "france": "FRA", "portugal": "POR", "netherlands": "NED"}
EURO = {"UEFA CL", "UEFA EL", "UEFA CONF L"}
NO_CHAMP = {("FRA", 1992)}


def key(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


# RULES v1.83: a league title counts only when the player's club IS the champion. The first letters of a name are not enough
# (Manchester City / United, Espanyol / FC Barcelona, Olympique Lyon / Marseille). One pattern per club that won one of the five leagues.
CHAMPIONS = [re.compile(x) for x in (
    "arsenal", "blackburn", "chelsea", "leedsunited", "leicester", "liverpool", "manchestercity", "manchesterunited",
    "atleticomadrid", r"^(fc)?barcelona$", "lacoruna", "realmadrid", "valencia",
    "auxerre", "bordeaux", "nantes", "lens$", "lille", "lyon", "marseille", "monaco", "montpellier", "parissaintgermain",
    "leverkusen", "bayernm", "monchengladbach", "dortmund", "eintrachtfrankfurt|frankfurtersgeintracht", "kaiserslautern", r"^fckoln$", "nurnberg",
    "hamburg", r"^tsvmunchen", "vfbstuttgart", "wolfsburg", "bremen",
    r"^inter", r"^(ac)?(milan|mailand)$", "juventus", "lazio", "napoli|neapel", r"^(as)?roma?$", "sampdoria")]


def same_club(champion, club):
    """Is the player's club (as spelled in its source) the champion (as spelled in its source)?"""
    a, b = key(champion), key(club)
    if a in ("", "none"):          # a season without a champion (Serie A 2004/05)
        return False
    for rx in CHAMPIONS:
        if rx.search(a):
            return bool(rx.search(b))
    raise ValueError(f"champion without a pattern in CHAMPIONS: {champion}")


def season_of(date):
    y, mo = int(date[:4]), int(date[5:7])
    return y if mo >= 7 else y - 1


def league_strength():
    import pandas as pd
    g = pd.read_parquet(G + "games.parquet")
    g = g[g.competition.isin(list(ELO_LG) + list(EURO))].copy()
    g["date"] = g.date.astype(str)
    rows = []
    for r in g.itertuples(index=False):
        if r.gh != r.gh or r.ga != r.ga:
            continue
        hg, vg = int(r.gh), int(r.ga)
        if r.full_time == "P":
            hg = vg = 0                               # decided on penalties: a draw
        comp = ELO_LG.get(r.competition, "EUR")
        rows.append({"date": r.date, "season": season_of(r.date), "competition": comp,
                     "home": r.home_ident, "visitor": r.away_ident, "hgoal": hg, "vgoal": vg})
    rows.sort(key=lambda x: x["date"])
    fe.LEAGUES = tuple(ELO_LG.values())
    strength, _ = fe.run(rows)
    with open("data/seasons/football_league_strength_v2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["league", "season", "mean_elo", "clubs", "best_club", "best_elo"])
        for (lg, s), (mu, n, b, be) in sorted(strength.items(), key=lambda x: (x[0][1], x[0][0])):
            w.writerow([lg, s, round(mu, 1), n, b, round(be)])
    print("matches rated", len(rows))
    return {(("EPL" if lg == "ENG" else lg), s): v[0] for (lg, s), v in strength.items()}


def load_goals():
    """{(league, season): {name_key: goals}}, display names, {(league, season, name_key): club}, {(league, season): table points}"""
    goals, names, club, games = {}, {}, {}, {}
    for lg, f in FILES.items():
        with gzip.open(G + f"goals_time/{f}.csv.gz", "rt", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                s = int(r["season"][:4])
                if s > LAST_FULL:
                    continue
                k = key(r["scoring_player"])
                names.setdefault(k, r["scoring_player"])
                goals.setdefault((lg, s), {}).setdefault(k, 0)
                goals[(lg, s)][k] += 1
                c = club.setdefault((lg, s, k), {})
                c[r["scoring_team"]] = c.get(r["scoring_team"], 0) + 1
                games.setdefault((lg, s), {})[(r["date"], r["game"])] = None
    return goals, names, {k: max(v, key=v.get) for k, v in club.items()}, games


def parse_game(g):
    m_ = re.match(r"(.+) vs\. (.+) (\d+):(\d+)$", g)
    return (m_.group(1), m_.group(2), int(m_.group(3)), int(m_.group(4))) if m_ else None


def rebuilt_champion(lg, s, games):
    pts, gd = {}, {}
    win = 3 if (lg == "EPL" or s >= 1995) else 2
    for (_, g) in games:
        p = parse_game(g)
        if not p:
            continue
        h, a, x, y = p
        for t in (h, a):
            pts.setdefault(t, 0); gd.setdefault(t, 0)
        pts[h] += win if x > y else 1 if x == y else 0
        pts[a] += win if y > x else 1 if x == y else 0
        gd[h] += x - y; gd[a] += y - x
    return max(pts, key=lambda t: (pts[t], gd[t])) if pts else None


def load_run3():
    """{(league, season): (champion, [(name, club, goals)])} from the Wikipedia file."""
    out = {}
    for line in open(RUN3, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        k, _, champ, g, _ = line.rstrip("\n").split("#")
        rows = []
        for row in filter(None, g.split(";")):
            b = row.split("/")
            if len(b) >= 3 and b[-1].isdigit():
                n = b[0]
                if "," in n:
                    n = re.sub(r"^.+?, .+?(?=[A-Z][a-zé]+ [A-Z])", "", n)
                rows.append((n.strip(), "/".join(b[1:-1]), int(b[-1])))
        out[(k[:3], int(k[3:]))] = (re.split(r"\d", champ)[0].strip(), rows)
    return out


def main():
    ls = league_strength()
    goals, names, club, games = load_goals()
    run3 = load_run3()
    # --- cross-checks
    n = same = 0
    for (lg, s), (_champ, rows) in run3.items():
        if s > LAST_FULL or (lg, s) not in goals or not rows:
            continue
        n += 1
        top = max(goals[(lg, s)].items(), key=lambda x: x[1])
        same += key(rows[0][0]) == top[0] and rows[0][2] == top[1]
    print("season top scorer, goals file vs Wikipedia 1995-2023:", same, "of", n, "same player and goals")
    champ = {}
    n = ok = 0
    for (lg, s) in goals:
        c = rebuilt_champion(lg, s, games[(lg, s)])
        champ[(lg, s)] = c
        if (lg, s) in run3 and run3[(lg, s)][0]:
            n += 1
            ok += same_club(run3[(lg, s)][0], c)
    print("rebuilt champion vs Wikipedia 1995-2023:", ok, "of", n)
    for (lg, s), (c, _) in run3.items():
        if (lg, s) in champ and c:
            champ[(lg, s)] = c                         # the Wikipedia value wins where it exists
    # --- name links: a Wikipedia spelling that differs from the goals file (e.g. "Mohamed Salah" / "Mo Salah"),
    # learnt where both list the same league-season with the same goals and the same surname ending
    alias = {}
    for (lg, s), (_, rows) in run3.items():
        if s > LAST_FULL or (lg, s) not in goals:
            continue
        for n_, _, g in rows:
            k = key(n_)
            if k in goals[(lg, s)]:
                continue
            c = [x for x, v in goals[(lg, s)].items() if v == g and (x[-4:] == k[-4:] or x in k or k in x)]
            if len(c) == 1:
                alias[k] = c[0]
    print("name links learnt:", len(alias), sorted(alias.items())[:10])
    key2 = lambda n_: alias.get(key(n_), key(n_))
    # --- seasons: goals file to 2023-24, Wikipedia tables from 2024-25 and where the goals file has no season
    vals, _team, lg_of = {}, {}, {}
    for (lg, s), d in goals.items():
        vals[(lg, s)] = d
    for (lg, s), (c, rows) in run3.items():
        if (s > LAST_FULL or (lg, s) not in goals) and rows:   # also La Liga 2016-17, which the goals file does not have (v1.84)
            vals[(lg, s)] = {key2(n_): g for n_, _, g in rows}
            champ[(lg, s)] = c
            for n_, cl, _ in rows:
                names.setdefault(key2(n_), n_); club[(lg, s, key2(n_))] = cl
    seasons = {}
    for (lg, s), d in vals.items():
        for p, dd in rl.season_ds({s: d}, field_n=10).items():
            for y, x in dd:
                seasons.setdefault(p, []).append((y, x))
                lg_of[(p, y)] = lg
    for p in seasons:                                  # two leagues in one season (winter transfer): keep the better
        best = {}
        for y, x in seasons[p]:
            best[y] = max(best.get(y, x), x)
        seasons[p] = sorted(best.items())
    bdo = {}
    for r in csv.reader(open("data/seasons/football_award_podiums_v1.csv", encoding="utf-8")):
        if r and r[0] == "BDO":
            bdo.setdefault(key(r[2]), set()).add(int(r[1]))
    tit, extra, fields = {}, {}, {}
    for p, ss in seasons.items():
        ys = [y for y, _ in ss]
        b = sum(1 for y in bdo.get(p, ()) if ys[0] <= y <= ys[-1] + 1)
        lt = 0
        for y in ys:
            lg = lg_of[(p, y)]
            c, ch = club.get((lg, y, p), ""), champ.get((lg, y))
            if ch and (lg, y) not in NO_CHAMP and same_club(ch, c):
                lt += 1
        tit[p] = (b + 0.5 * lt, len(ys))
        extra[p] = {"leagues": ",".join(sorted({lg_of[(p, y)] for y in ys})), "goals": sum(vals[(lg_of[(p, y)], y)].get(p, 0) for y in ys),
                    "ballon_dor": b, "league_titles": lt}
        fields[p] = []
        for y in ys:
            lg = "EPL" if lg_of[(p, y)] == "EPL" else lg_of[(p, y)]
            yy = max([s for (l2, s) in ls if l2 == lg and s <= y], default=None)
            fields[p].append(ls.get((lg, yy)))
    rows = rl.score(seasons, tit, names, weights=m.WEIGHTS_TEAM_S, extra=extra, fields=fields)
    for r in rows:
        r["S"] = round(r["S"])
    no_s = {r["player"]: r["rank"] for r in rl.score(seasons, tit, names, extra=extra, n_boot=1)}
    for r in rows:
        r["rank_without_S"] = no_s.get(r["player"])
    rl.write(rows, "results/football_v5.csv")
    print("players with 5+ seasons in a league top ten or below:", sum(1 for s in seasons.values() if len(s) >= 5), "scored:", len(rows))
    rl.show(rows, 25, ("rank", "tier", "player", "seasons", "eligible_seasons", "leagues", "goals", "ballon_dor", "league_titles", "D", "P", "L", "T", "S", "score", "rank_p5", "rank_p95", "rank_without_S"))


if __name__ == "__main__":
    main()
