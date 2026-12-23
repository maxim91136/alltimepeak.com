"""All-Time Peak football run 6 (METRICS v2.40): goals and assists, top five leagues 2009-10 to 2024-25 (the source has no penalties:
column goals_np = goals without penalties),
plus the creators list (assists only). Usage: python3 scripts/football_run6.py"""
import csv, gzip, os, re, sys, unicodedata
from collections import Counter
from statistics import mean, pstdev
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runlib as rl
import football_run5 as f5
from alltimepeak import model as m

SRC = "data/raw/open/football_schochastics/goals_assists_2000_2025.csv.gz"
LG = {"deutschland_bundesliga": "GER", "england_premier-league": "EPL", "spanien_la-liga": "ESP", "italien_serie-a": "ITA", "frankreich_ligue-1": "FRA"}
FIRST = 2009


def akey(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def ident(name):
    """'Messi L.' -> 'messi l'; 'Marcelo' -> 'marcelo'."""
    n = name.strip()
    m_ = re.match(r"^(.*\S)\s+([A-Z])[a-z]?\.$", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode())
    if m_:
        return akey(m_.group(1)) + " " + m_.group(2).lower()
    return akey(n)


def full_ident(name):
    """'Lionel Messi' -> 'messi l' (for joining run-5 names and award lists)."""
    t = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().split()
    return (akey(" ".join(t[1:])) + " " + t[0][0].lower()) if len(t) > 1 else akey(name)


# RULES v1.84: the source writes "Gomez M."; that can be more than one player. Who is meant follows from the club. These clubs are
# assigned by hand: both players have the same full name in the goals file, the club is new after 2023-24, or he only assisted there.
# Each entry was checked against the player's career (dates in the source overlap for two clubs, so it must be two players).
BY_CLUB = {                                           # club, or (club, season start year)
    "suarez l": {"fc-granada": "Luis Javier Suárez", "olympique-marseille": "Luis Javier Suárez", "ud-almeria": "Luis Javier Suárez"},
    "nene": {"cagliari-calcio": "Nenê (Cagliari)", "hellas-verona": "Nenê (Cagliari)"},
    "diaz m": {"olympique-lyon": "Mariano Díaz", "real-madrid": "Mariano Díaz", "hamburg": "Marcelo Díaz", "celta-vigo": "Marcelo Díaz"},
    "garcia a": {("bayer-leverkusen", 2024): "Aleix García", ("sd-eibar", 2020): "Aleix García"},
    "garcia r": {("ca-osasuna", 2024): "Rubén García"},
    "gomez m": {("sporting-gijon", 2016): "Moi Gómez"},
    "pellegrini l": {"cagliari-calcio": "Luca Pellegrini", ("cfc-genua", 2020): "Luca Pellegrini", ("juventus-turin", 2021): "Luca Pellegrini"},
    "rodriguez a": {"cd-teneriffa": "Ángel Rodríguez", "ud-levante": "Ángel Rodríguez", "sd-eibar": "Ángel Rodríguez", ("fc-getafe", 2024): "Álvaro Rodríguez",
                    "fc-getafe": "Ángel Rodríguez", "rcd-mallorca": "Ángel Rodríguez"},
    "simeone g": {("atletico-madrid", 2024): "Giuliano Simeone"},
    "sissoko m": {"juventus-turin": "Mohamed Sissoko"},
    "szalai a": {("hannover-96", 2015): "Ádám Szalai"},
    "vidal a": {("fc-barcelona", 2015): "Aleix Vidal", ("fc-barcelona", 2016): "Aleix Vidal"},
}


def persons():
    """{surname + initial: {full-name key: (full name, {(league, season, club key)})}} for names that mean two or more players."""
    goals, names, club, _ = f5.load_goals()
    out = {}
    for (lg, s), d in goals.items():
        for k in d if s >= FIRST else ():
            out.setdefault(full_ident(names[k]), {}).setdefault(k, (names[k], set()))[1].add((lg, s, f5.key(club[(lg, s, k)])))
    for i, clubs in BY_CLUB.items():
        for n in clubs.values():
            out.setdefault(i, {}).setdefault(f5.key(n), (n, set()))
    return {i: d for i, d in out.items() if len(d) > 1}


def club_names(raw):
    """{club in the goals-and-assists source: club key in the goals file}, learnt from the scorers both sources share."""
    goals, names, club, _ = f5.load_goals()
    where, votes = {}, {}
    for (lg, s), d in goals.items():
        for k in d:
            where.setdefault((lg, s, full_ident(names[k])), set()).add(f5.key(club[(lg, s, k)]))
    for (lg, s, i, c) in raw:
        w = where.get((lg, s, i), ())
        if len(w) == 1:
            votes.setdefault(c, Counter())[next(iter(w))] += 1
    return {c: v.most_common(1)[0][0] for c, v in votes.items()}


def who_is(i, lg, s, club, people, clubs):
    """Key of the player behind a surname + initial: the name itself when it is unique, else "<name>#<full-name key>"."""
    d = people.get(i)
    if not d:
        return i
    hand = BY_CLUB.get(i, {})
    name = hand.get((club, s)) or hand.get(club)
    if name:
        return i + "#" + f5.key(name)
    c = clubs.get(club)
    for hit in ([k for k, (_, sp) in d.items() if (lg, s, c) in sp], [k for k, (_, sp) in d.items() if any(x[2] == c for x in sp)]):
        if len(hit) == 1:
            return i + "#" + hit[0]
    return i + "#?" + club                            # not known who: his own line, never added to somebody else


def load():
    g, a, team = {}, {}, {}
    people, rows = persons(), []
    with gzip.open(SRC, "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            lg, s = LG.get(r["league"]), int(r["season"])
            if lg and s >= FIRST and r["type"] == "Goal":
                rows.append((lg, s, r["home"] if r["side"] == "home" else r["away"], r["scorer"], r["assist"]))
    clubs = club_names({(lg, s, ident(who), c) for lg, s, c, who, _ in rows if who})
    for lg, s, club, scorer, assist in rows:
        for who, d in ((scorer, g), (assist, a)):
            if not who:
                continue
            k = who_is(ident(who), lg, s, club, people, clubs)
            d.setdefault((lg, s), {}).setdefault(k, 0)
            d[(lg, s)][k] += 1
            c = team.setdefault((lg, s, k), {}); c[club] = c.get(club, 0) + 1
    return g, a, {k: max(v, key=v.get) for k, v in team.items()}


def season_values(g, a, wg, wa):
    vals = {}
    for key in set(g) | set(a):
        G, A = g.get(key, {}), a.get(key, {})
        ps = set(G) | set(A)
        gl = [G.get(p, 0) for p in ps]; al = [A.get(p, 0) for p in ps]
        mg, sg, ma, sa = mean(gl), pstdev(gl), mean(al), pstdev(al)
        vals[key] = {p: wg * ((G.get(p, 0) - mg) / sg if sg else 0) + wa * ((A.get(p, 0) - ma) / sa if sa else 0) for p in ps}
    return vals


def run(g, a, team, wg, wa, out, names, ls, champ, bdo):
    vals = season_values(g, a, wg, wa)
    seasons, lg_of = {}, {}
    for (lg, s), d in vals.items():
        for p, dd in rl.season_ds({s: d}, field_n=10).items():
            for y, x in dd:
                prev = dict(seasons.get(p, []))
                if y not in prev or x > prev[y]:
                    prev[y] = x; lg_of[(p, y)] = lg
                seasons[p] = sorted(prev.items())
    tit, extra, fields = {}, {}, {}
    for p, ss in seasons.items():
        ys = [y for y, _ in ss]
        b = sum(1 for y in bdo.get(p, ()) if ys[0] <= y <= ys[-1] + 1)
        lt = 0
        for y in ys:
            lg = lg_of[(p, y)]
            c, ch = team.get((lg, y, p), ""), champ.get((lg, y))
            if ch and (lg, y) not in f5.NO_CHAMP and f5.same_club(ch, c):
                lt += 1
        tit[p] = (b + 0.5 * lt, len(ys))
        extra[p] = {"leagues": ",".join(sorted({lg_of[(p, y)] for y in ys})),
                    "goals_np": sum(g.get((lg_of[(p, y)], y), {}).get(p, 0) for y in ys),
                    "assists": sum(a.get((lg_of[(p, y)], y), {}).get(p, 0) for y in ys), "ballon_dor": b, "league_titles": lt}
        fields[p] = []
        for y in ys:
            lg = lg_of[(p, y)]
            yy = max([s for (l2, s) in ls if l2 == lg and s <= y], default=None)
            fields[p].append(ls.get((lg, yy)))
    rows = rl.score(seasons, tit, names, weights=m.WEIGHTS_TEAM_S, extra=extra, fields=fields)
    for r in rows:
        r["S"] = round(r["S"])
    rl.write(rows, out)
    return rows


def main():
    g, a, team = load()
    print("league-seasons", len(set(g) | set(a)), "goals", sum(sum(d.values()) for d in g.values()), "assists", sum(sum(d.values()) for d in a.values()))
    # display names: a full name from run 5 only where exactly one run-5 name has this surname + initial
    cand = {}
    for r in csv.DictReader(open("results/football_v5.csv", encoding="utf-8")):
        cand.setdefault(full_ident(r["player"]), set()).add(r["player"])
    _, n5, _, _ = f5.load_goals()
    for n in n5.values():
        if " " in n.strip():
            cand.setdefault(full_ident(n), set()).add(n)
    names = {k: next(iter(v)) for k, v in cand.items() if len(v) == 1}
    names.update({i + "#" + k: n for i, d in persons().items() for k, (n, _) in d.items()})
    names.update({"suarez l": "Luis Suárez", "martinez l": "Lautaro Martínez", "aubameyang p": "Pierre-Emerick Aubameyang", "silva d": "David Silva"})  # checked by career years and totals
    spelled = {}
    with gzip.open(SRC, "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            for who in (r["scorer"], r["assist"]):
                if who:
                    spelled.setdefault(ident(who), who)
    ls = {}
    for r in csv.DictReader(open("data/seasons/football_league_strength_v2.csv", encoding="utf-8")):
        ls[("EPL" if r["league"] == "ENG" else r["league"], int(r["season"]))] = float(r["mean_elo"])
    champ = {(lg, s): c for (lg, s), (c, _) in f5.load_run3().items()}
    for (lg, s), gm in f5.load_goals()[3].items():
        champ.setdefault((lg, s), f5.rebuilt_champion(lg, s, gm))
    bdo = {}
    for r in csv.reader(open("data/seasons/football_award_podiums_v1.csv", encoding="utf-8")):
        if r and r[0] == "BDO":
            for k in (full_ident(r[2]), full_ident(r[2]) + "#" + f5.key(r[2])):
                bdo.setdefault(k, set()).add(int(r[1]))
    shown = {}
    for _key, d in g.items():
        for k in d:
            shown.setdefault(k, names.get(k, spelled.get(k.split("#")[0], k)))
    for _key, d in a.items():
        for k in d:
            shown.setdefault(k, names.get(k, spelled.get(k.split("#")[0], k)))
    rows = run(g, a, team, 0.62, 0.38, "results/football_v6.csv", shown, ls, champ, bdo)
    print("goals and assists: scored", len(rows))
    rl.show(rows, 20, ("rank", "tier", "player", "seasons", "eligible_seasons", "goals_np", "assists", "ballon_dor", "D", "P", "L", "T", "S", "score", "rank_p5", "rank_p95"))
    rows = run({}, a, team, 0.0, 1.0, "results/football_creators_v1.csv", shown, ls, champ, bdo)
    print("creators (assists): scored", len(rows))
    rl.show(rows, 20, ("rank", "tier", "player", "seasons", "eligible_seasons", "assists", "D", "P", "L", "T", "score", "rank_p5", "rank_p95"))
    for who in ("muller t", "messi l", "kroos t", "ronaldo c", "debruyne k"):
        r = [x for x in rows if full_ident(x["player"]) == who or ident(x["player"]) == who]
        print("CHECK creators", who, (r[0]["rank"], r[0]["tier"], r[0]["assists"], r[0]["rank_p5"], r[0]["rank_p95"]) if r else "not listed")


if __name__ == "__main__":
    main()
