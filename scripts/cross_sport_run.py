"""All-Time Peak across sports, layer 5 (RULES v1.8 section 3a, METRICS v2.38).
X = (career value - mean of the field's ten best) / SD of those ten, pooled over fields; ranges over list variants and field sizes.
Usage: python3 scripts/cross_sport_run.py -> results/cross_sport_v1.csv"""
import csv, os, re, sys, unicodedata
from statistics import mean, pstdev
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

# RULES v1.27 §3j: team fields (the measured result depends substantially on teammates or a team-built car); all others are individual.
# RULES v1.31 §3n-1: fields whose data basis has been checked (same window and indicators for everyone).
BASIS_CHECKED = None  # set after FIELDS: every field checked (METRICS v2.56)
TEAM_FIELDS = {"Football", "Football, women", "Field hockey, men", "Field hockey, women", "Rugby union, men", "Ice hockey, women", "Basketball", "Handball", "Basketball, women", "Handball, women", "Ice hockey, forwards", "Ice hockey, defencemen", "Ice hockey, goalkeepers",
               "American football, quarterbacks", "Formula 1"}


FIELDS = [  # (field, German name, [(file, value column, filter)])
    ("Boxing", "Boxen", [("boxing_wiki_elo_main", "score", None)]),   # RULES v1.78 K5: Wikipedia records only; the hybrid and the Ring score rest on open-boxing data without a licence
    ("Tennis, men", "Tennis, Männer", [("tennis_atp_v1", "score", None)]),
    ("Tennis, women", "Tennis, Frauen", [("tennis_wta_v1", "score", None)]),
    ("Cricket, Test batting", "Cricket, Test-Schlagmänner", [("cricket_batting_v1", "average_era", None), ("cricket_batting_1000_v1", "average_era", None), ("cricket_batting_5000_v1", "average_era", None)]),
    ("Baseball, batters", "Baseball, Schlagmänner", [("baseball_batters_v1", "OPS_rel", None), ("baseball_batters_3000_v1", "OPS_rel", None), ("baseball_batters_7000_v1", "OPS_rel", None)]),
    ("Baseball, pitchers", "Baseball, Werfer", [("baseball_pitchers_v1", "ERA_rel", None), ("baseball_pitchers_1000_v1", "ERA_rel", None), ("baseball_pitchers_2500_v1", "ERA_rel", None)]),
    ("Wrestling, men", "Ringen, Männer", [("wrestling_men_v1", "titles", None), ("olympic_wrestling_men_v1", "gold", None), ("wrestling_runs_men_v1", "run", None)]),
    ("Wrestling, women", "Ringen, Frauen", [("wrestling_women_v1", "titles", None), ("olympic_wrestling_women_v1", "gold", None), ("wrestling_runs_women_v1", "run", None)]),
    ("Alpine skiing, men", "Ski alpin, Männer", [("alpine_men_adj_v1", "adj_wins", None), ("alpine_men_v1", "wins", None), ("olympic_alpine_men_v1", "gold", None)]),
    ("Alpine skiing, women", "Ski alpin, Frauen", [("alpine_women_adj_v1", "adj_wins", None), ("alpine_women_v1", "wins", None), ("olympic_alpine_women_v1", "gold", None)]),
    ("Cross-country skiing, men", "Langlauf, Männer", [("crosscountry_men_adj_v1", "adj_wins", None), ("crosscountry_men_v1", "wins", None), ("olympic_crosscountry_men_v1", "gold", None)]),
    ("Cross-country skiing, women", "Langlauf, Frauen", [("crosscountry_women_adj_v1", "adj_wins", None), ("crosscountry_women_v1", "wins", None), ("olympic_crosscountry_women_v1", "gold", None)]),
    ("Biathlon, men", "Biathlon, Männer", [("biathlon_men_adj_v1", "adj_wins", None), ("biathlon_men_v1", "wins", None), ("olympic_biathlon_men_v1", "gold", None)]),
    ("Biathlon, women", "Biathlon, Frauen", [("biathlon_women_adj_v1", "adj_wins", None), ("biathlon_women_v1", "wins", None), ("olympic_biathlon_women_v1", "gold", None)]),
    ("Road cycling, men", "Straßenradsport, Männer", [("cycling_road_v1", "big_wins", None), ("cycling_grand_tours_v1", "grand_tours", None)]),
    ("Chess", "Schach", [("chess_v4", "score", None)]),   # model 1.4c: Chessmetrics out (no licence for the original)   # model 1.4a: OlimpBase out (no licence)   # model 1.3a: runs with absolute Elo blocks E, S out
    ("Football", "Fußball", [("football_full_v1", "score", None)]),
    ("Handball", "Handball", [("handball_v1", "points", None)]),
    ("Football, women", "Fußball, Frauen", [("football_women_v1", "points", None)]),
    ("Field hockey, men", "Feldhockey, Männer", [("hockey_men_v1", "points", None)]),
    ("Field hockey, women", "Feldhockey, Frauen", [("hockey_women_v1", "points", None)]),
    ("Rugby union, men", "Rugby, Männer", [("rugby_men_v1", "points", None)]),
    ("Ice hockey, women", "Eishockey, Frauen", [("hockey_ice_women_v1", "points", None)]),
    ("Judo, men", "Judo, Männer", [("judo_men_v1", "titles", None), ("olympic_judo_men_v1", "gold", None)]),          # RULES v1.54
    ("Judo, women", "Judo, Frauen", [("judo_women_v1", "titles", None), ("olympic_judo_women_v1", "gold", None)]),
    ("Weightlifting, men", "Gewichtheben, Männer", [("weightlifting_men_v1", "titles", None)]),          # model 1.3
    ("Weightlifting, women", "Gewichtheben, Frauen", [("weightlifting_women_v1", "titles", None)]),
    ("MMA, men", "MMA, Männer", [("mma_men_v1", "points", None)]),          # RULES v1.53
    ("MMA, women", "MMA, Frauen", [("mma_women_v1", "points", None)]),
    ("Golf, men", "Golf, Männer", [("golf_men_v1", "points", None)]),                 # RULES v1.62
    ("Golf, women", "Golf, Frauen", [("golf_women_v1", "points", None)]),
    ("Darts, men", "Darts, Männer", [("darts_men_v1", "points", None)]),
    ("Darts, women", "Darts, Frauen", [("darts_women_v1", "points", None)]),
    ("Squash, men", "Squash, Männer", [("squash_men_v1", "points", None)]),
    ("Squash, women", "Squash, Frauen", [("squash_women_v1", "points", None)]),
    ("Sumo", "Sumo", [("sumo_men_v1", "points", None)]),
    ("Table tennis, men", "Tischtennis, Männer", [("tt_men_v1", "points", None)]),
    ("Table tennis, women", "Tischtennis, Frauen", [("tt_women_v1", "points", None)]),
    ("Karate, men", "Karate, Männer", [("karate_men_v1", "points", None)]),          # RULES v1.69
    ("Karate, women", "Karate, Frauen", [("karate_women_v1", "points", None)]),
    ("Handball, women", "Handball, Frauen", [("handball_women_v1", "points", None)]),          # RULES v1.70
    ("Basketball, women", "Basketball, Frauen", [("basketball_women_v1", "points", None)]),
    ("Road cycling, women", "Straßenradsport, Frauen", [("cycling_women_v1", "points", None)]),
    ("Ice hockey, forwards", "Eishockey, Stürmer", [("nhl_forwards_v1", "score", None)]),   # RULES v1.81: forwards only (defencemen have their own field)
    ("Ice hockey, defencemen", "Eishockey, Verteidiger", [("nhl_defence_v1", "score", None)]),
    ("Ice hockey, goalkeepers", "Eishockey, Torhüter", [("nhl_goalies_v1", "score", None)]),
    ("Basketball", "Basketball", [("nba_raptor_v2", "score", None)]),   # model 1.4a: RAPTOR (CC BY), NBA.com values out
    ("American football, quarterbacks", "American Football, Quarterbacks", [("nfl_qb_v3", "score", None), ("nfl_qb_v2", "score", None)]),
    ("Formula 1", "Formel 1", [("f1_v1_3", "score", None)]),
] + [(f"{sp}, {g_en}", f"{de}, {g_de}",
        [(f"championship_{f}_v1", "gold", g), (f"olympic_{f}_v1", "gold", g)])   # v2.39: Olympics + World Championships main (gymnastics too since RULES v1.80)
     for f, sp, de in (("athletics", "Athletics", "Leichtathletik"), ("swimming", "Swimming", "Schwimmen"), ("gymnastics", "Gymnastics", "Turnen"))
     for g, g_en, g_de in (("M", "men", "Männer"), ("W", "women", "Frauen"))]
OUT = "results/cross_sport_v2.csv"   # run 2 (METRICS v2.39); run 1 kept as cross_sport_v1.csv
NAME_COLS = ("player", "boxer", "driver", "quarterback")

BASIS_CHECKED = {f for f, _, _ in FIELDS}  # METRICS v2.56: all fields checked; tennis named as partly measured before 1968


def ident(name):
    """Surname and first given name: 'Kasparov, Garry K' and 'Garry Kasparov' -> 'kasparov garry' (v2.67: the first initial alone joined Harmanpreet and Hardik Singh)."""
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().strip()
    if "," in n:
        last, first = [x.strip() for x in n.split(",", 1)]
    else:
        parts = re.sub(r"\b(jr|sr|iii|ii)\b\.?", "", n).split()
        first, last = (parts[0] if len(parts) > 1 else ""), parts[-1]
    return re.sub(r"[^a-z]", "", last) + " " + re.sub(r"[^a-z]", "", (first.split() or [""])[0])


def read(fn, col, flt):
    rows = list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))
    nc = next(c for c in NAME_COLS if c in rows[0])
    out = []
    for r in rows:
        if flt and r.get("gender") != flt:
            continue
        if r.get(col) not in (None, ""):
            out.append((r[nc], float(r[col])))
    return out


def field_x(vals, n, start=1):
    """§3a X. start 1: against places 1..n (the earlier measure). start > 1 (RULES v1.31a §3n-3): centre = mean of places
    start..start+n-1 (the top group left out), scale = SD of places 1..n. Small fields use what they have."""
    srt = sorted((v for _, v in vals), reverse=True)
    scale = srt[:n]
    centre = srt[start - 1:start - 1 + n] or scale
    mu, sd = mean(centre), pstdev(scale)
    return {ident(p): (p, 0.0 if sd == 0 else (v - mu) / sd) for p, v in sorted(vals, key=lambda x: -x[1])[:max(10, n)]}


def field_x_nocap(vals, n, start=1):
    """RULES v1.44: X with the athlete left out of his own reference group (no ceiling); capped X where the others are all equal."""
    capped = field_x(vals, n, start)
    srt = sorted(vals, key=lambda x: -x[1])
    out = {}
    for i, (p, v) in enumerate(srt[:max(10, n)]):
        others = [x for j, (_, x) in enumerate(srt) if j != i]
        scale = others[:n]
        c0 = 0 if start == 1 else start - 2
        centre = others[c0:c0 + n] or scale
        sd = pstdev(scale) if len(scale) > 1 else 0
        out[ident(p)] = (p, (v - mean(centre)) / sd) if sd > 0 else capped[ident(p)]
    return out


def field_x_rest(vals, n):
    """RULES v1.15: X against the n best others (no ceiling)."""
    srt = sorted(vals, key=lambda x: -x[1])
    out = {}
    for i, (p, v) in enumerate(srt[:max(10, n)]):
        others = [x for j, (_, x) in enumerate(srt) if j != i][:n]
        mu, sd = mean(others), pstdev(others)
        out[ident(p)] = (p, None if sd == 0 else (v - mu) / sd)   # all others equal: lead undefined, scenario left out
    return out


def main():
    rest = "--rest" in sys.argv
    fx = field_x_rest if rest else field_x
    out_file = "results/cross_sport_rest_v1.csv" if rest else OUT
    data = {f: [read(*v) for v in vs] for f, _, vs in FIELDS}
    de = {f: d for f, d, _ in FIELDS}
    nv = max(len(v) for v in data.values())
    scen = [(k, n) for k in range(nv) for n in (10, 20)]   # RULES v1.80: five rivals dropped
    main_k = scen.index((0, 10))
    pooled, display, field_of = [], {}, {}
    for k, n in scen:
        xs = {}
        for f, lists in data.items():
            lst = lists[k] if k < len(lists) else lists[0]
            for i, (p, x) in fx(lst, n).items():
                key = (f, i)
                display.setdefault(key, p)
                if x is None:
                    xs[("undefined",) + key] = None
                    continue
                xs[key] = x
                display.setdefault(key, p)
        pooled.append(xs)
    # listed = top ten of each field in the main list
    listed = set()
    for f, lists in data.items():
        for p, _ in sorted(lists[0], key=lambda x: -x[1])[:10]:
            listed.add((f, ident(p)))
    ranks = []
    for xs in pooled:
        sc = {k: v for k, v in xs.items() if k in listed}
        undef = {k[1:] for k in xs if k[0] == "undefined"}
        miss = listed - set(sc) - undef
        for k in miss:                                    # not in a variant's top list: below its field
            vals = [v for kk, v in xs.items() if kk[0] == k[0] and v is not None]
            if vals:                                      # a variant where every lead is undefined (all others equal) leaves the scenario
                sc[k] = min(vals)
        ranks.append(m.ranks(sc))
    rr = {k: (min(r[k] for r in ranks if k in r), max(r[k] for r in ranks if k in r)) for k in listed}
    tiers = m.tiers(rr); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    mainx = pooled[main_k]
    rows = []
    for k in sorted(listed, key=lambda k: ranks[main_k][k]):
        xv = [p[k] for p in pooled if p.get(k) is not None]
        rows.append({"rank": ranks[main_k][k], "tier": tier_of[k], "player": display[k], "field": k[0],
                     "X": round(mainx[k], 2), "X_low": round(min(xv), 2), "X_high": round(max(xv), 2),
                     "rank_best": rr[k][0], "rank_worst": rr[k][1], "scenarios": len(xv)})
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("fields", len(FIELDS), "listed", len(rows), "scenarios", len(scen))
    for r in rows[:30]:
        print(r["rank"], r["tier"], r["player"], "|", r["field"], r["X"], (r["X_low"], r["X_high"]), (r["rank_best"], r["rank_worst"]))
    # second of each field, for reading the lead
    for f in data:
        top = [r for r in rows if r["field"] == f][:2]
        print("FIELD", f, [(r["player"], r["X"]) for r in top])


if __name__ == "__main__":
    main()
