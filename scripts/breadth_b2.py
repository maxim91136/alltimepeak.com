"""All-Time Peak, breadth by era (RULES v1.77, B2): results/breadth_v2.csv is the breadth the pool weight uses; breadth_v1 stays beside it.
Breadth of a field = effective number of countries among its 50 best (breadth_run.py, RULES v1.21), but measured in sliding windows
of k = 20 athletes neighbouring in time, so that countries of different eras (USSR and Russia, Yugoslavia and Croatia, ...) never meet
in one count. Per window the unbiased estimate of sum p_i^2 (lambda = sum c(c-1) / (k(k-1))) is taken; lambda is averaged over all
windows (step 1) and B2 = 1 / mean lambda. Fields with 10 to 19 athletes with a country: one window over all of them; under 10: gap.
Time of an athlete = the best available point of his peak in the field's own data, one kind per field: peak season (best_d_season,
peak_year), else the middle of his years in the field (span or first/last year), else the median of his Olympic years (Wikipedia medallist lists
results). Usage: python3 scripts/breadth_b2.py"""
import csv, gzip, re, statistics, sys, os
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import breadth_run as br

K, NOW = 20, 2026
PLAIN = None
DETAIL = {}


def rows(fn):
    return list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))


def span_mid(s):
    if not s:
        return None
    y = [int(x) for x in re.findall(r"(1[89]\d\d|20\d\d)", s)]
    if not y:
        return None
    if len(y) == 1:
        return (y[0] + NOW) / 2 if re.search(r"[–-]\s*(active)?\s*$", s) else y[0]
    return (min(y) + max(y)) / 2


def first_last(r):
    try:
        return (int(r["first_year"]) + int(r["last_year"])) / 2
    except (KeyError, ValueError, TypeError):
        return None


def peak(r):
    for c in ("best_d_season", "peak_year"):
        if r.get(c):
            m = re.match(r"(\d{4})", str(r[c]))
            if m:
                return int(m.group(1))
    return None


def times(fn, name_col="player"):
    """Time per athlete of one results file, in the field's order: the one best kind of time the file holds."""
    R = rows(fn)
    out = []
    for r in R:
        t = peak(r)
        if t is None:
            for c in ("seasons", "career", "games", "years", "ranked_years"):
                if r.get(c) and re.search(r"\d{4}", r[c]):
                    t = span_mid(r[c]); break
        if t is None:
            t = first_last(r)
        out.append((r.get(name_col) or r.get("player") or r.get("driver") or r.get("boxer"), t))
    return out


def olympic_years():
    """name -> list of Olympic years (Wikipedia medallist lists, RULES v1.78), for fields whose lists hold no years."""
    yrs = defaultdict(set)
    for r in csv.DictReader(gzip.open("data/raw/open/olympics_wikipedia/results.csv.gz", "rt", encoding="utf-8-sig")):
        if r["discipline"] in ("Athletics", "Swimming (Aquatics)", "Biathlon") and r["year"]:
            yrs[(r["discipline"].split(" (")[0], r["as"])].add(int(float(r["year"])))
    return yrs


def lam(cs):
    c = Counter(cs); k = len(cs)
    return sum(v * (v - 1) for v in c.values()) / (k * (k - 1))


def b2(pairs):
    """pairs: (country, time) of the field's 50 best; athletes without country or time are left out (counted)."""
    P = sorted((t, c) for c, t in pairs if c and t is not None)
    n = len(P)
    if n < 10:
        return None, n
    cs = [c for _, c in P]
    if n < K:
        L = [lam(cs)]
    else:
        L = [lam(cs[i:i + K]) for i in range(n - K + 1)]
    m = sum(L) / len(L)
    global PLAIN
    PLAIN = round(sum(1 / sum((v / len(w)) ** 2 for v in Counter(w).values()) for w in ([cs] if n < K else [cs[i:i + K] for i in range(n - K + 1)])) / (1 if n < K else n - K + 1), 2)
    m = max(m, 1 / min(K, n))   # cap after averaging (external review, 2026-12-07): B2 never above the window size
    if m <= 0:   # every athlete of every window from a different country: fall back to the plain count
        return round(1 / sum((v / n) ** 2 for v in Counter(cs).values()), 2), n
    return round(1 / m, 2), n


def main():
    # countries exactly as breadth_run.py takes them: run its field list, then attach times by position
    import types
    captured = {}
    orig = br.eff
    def eff_capture(cs):
        captured[len(captured)] = list(cs)
        return orig(cs)
    br.eff = eff_capture
    br.main()
    br.eff = orig
    labels = [r["field"] for r in csv.DictReader(open("results/breadth_v1.csv", encoding="utf-8"))]
    # breadth_run sorts its output; rebuild the unsorted order of its field list from the source of main()
    order = FIELD_ORDER
    oy = olympic_years()
    oyg = defaultdict(set)   # RULES v1.80: Olympic medal years of gymnasts
    for r in csv.DictReader(gzip.open("data/raw/open/olympics_wikipedia/results.csv.gz", "rt", encoding="utf-8-sig")):
        if r["discipline"].startswith("Artistic Gymnastics") and r["year"]:
            oyg[r["as"]].add(int(float(r["year"])))
    res = []
    for idx, (label, fn, ncol, how) in enumerate(order):
        cs = captured[idx]
        if how == "oly":
            disc, g = fn
            src = [r for r in rows({"Athletics": "championship_athletics_v1", "Swimming": "championship_swimming_v1"}.get(disc, f"olympic_biathlon_{g}_v1"))
                   if disc == "Biathlon" or r["gender"] == ("M" if g == "men" else "W")][:50]
            ts = []
            for r in src:
                y = oy.get((disc, r["player"]))
                ts.append((r["player"], statistics.median(sorted(y)) if y else None))
        elif how in ("gM", "gW"):   # RULES v1.80: middle of first and last year with an Olympic medal or a world gold
            wy = {}
            for line in open("data/raw/open/gymnastics_world_years.txt", encoding="utf-8"):
                if not line.startswith("#") and line.strip():
                    n, a, b = line.rstrip("\n").split("|")
                    wy[n] = [int(a), int(b)] if a else []
            ts = []
            for r in [r for r in rows(fn) if r["gender"] == how[1]][:50]:
                ys = sorted(oyg.get(r["player"], set()) | set(wy.get(r["player"], [])))
                ts.append((r["player"], (ys[0] + ys[-1]) / 2 if ys else None))
        elif how == "cyc":
            cy = {}
            for line in open("data/raw/cycling/wikipedia_win_years_2026-12-07.txt", encoding="utf-8"):
                if not line.startswith("#") and line.strip():
                    n, y, _ = line.rstrip("\n").split("|")
                    cy[n] = float(y) if y else None
            ts = [(r["player"], cy.get(r["player"])) for r in rows(fn)][:50]
        else:
            ts = times(fn, ncol)[:50]
        pairs = [(c, t) for c, (_, t) in zip(cs, ts)]
        DETAIL[label] = [(nm, c, t) for c, (nm, t) in zip(cs, ts)]   # model 1.5: era hints per athlete (era_hints.py)
        with_c = sum(1 for c in cs if c)
        with_t = sum(1 for c, t in pairs if c and t is not None)
        e = br.eff(cs)[0]
        global PLAIN
        PLAIN = None
        b, n = b2(pairs)
        res.append({"field": label, "with_country": with_c, "with_time": with_t, "breadth_v1": e, "breadth_b2": b, "breadth_b2_plain": PLAIN})
    res.sort(key=lambda r: r["field"])
    with open("results/breadth_b2_test.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
    v1 = {r["field"]: r for r in csv.DictReader(open("results/breadth_v1.csv", encoding="utf-8"))}
    out = [{**v1[r["field"]], "breadth": "" if r["breadth_b2"] is None else r["breadth_b2"], "breadth_v1": v1[r["field"]]["breadth"],
            "with_time": r["with_time"]} for r in res]
    out.sort(key=lambda r: -(float(r["breadth"]) if r["breadth"] != "" else 0))
    with open("results/breadth_v2.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for r in res:
        print(f'{r["field"]:34s} country {r["with_country"]:2} time {r["with_time"]:2}  v1 {r["breadth_v1"]}  B2 {r["breadth_b2"]}  plain {r["breadth_b2_plain"]}')


FIELD_ORDER = (
    [("Ice hockey, forwards", "nhl_forwards_v1", "player", ""), ("Ice hockey, defencemen", "nhl_defence_v1", "player", ""),
     ("Ice hockey, goalkeepers", "nhl_goalies_v1", "player", ""), ("Baseball, batters", "baseball_batters_v1", "player", ""),
     ("Baseball, pitchers", "baseball_pitchers_v1", "player", ""), ("Cricket, Test batting", "cricket_batting_v1", "player", ""),
     ("Formula 1", "f1_v1_3", "driver", ""), ("Alpine skiing, men", "alpine_men_adj_v1", "player", ""), ("Alpine skiing, women", "alpine_women_adj_v1", "player", ""),
     ("Road cycling, men", "cycling_road_v1", "player", "cyc"), ("Cross-country skiing, men", "crosscountry_men_adj_v1", "player", ""),
     ("Cross-country skiing, women", "crosscountry_women_adj_v1", "player", ""),
     ("Biathlon, men", "biathlon_men_adj_v1", "player", ""), ("Biathlon, women", "biathlon_women_adj_v1", "player", ""),   # RULES v1.80: main lists
     ("Athletics, men", ("Athletics", "men"), None, "oly"), ("Athletics, women", ("Athletics", "women"), None, "oly"),
     ("Swimming, men", ("Swimming", "men"), None, "oly"), ("Swimming, women", ("Swimming", "women"), None, "oly"),
     ("Gymnastics, men", "championship_gymnastics_v1", "player", "gM"), ("Gymnastics, women", "championship_gymnastics_v1", "player", "gW"),
     ("Wrestling, men", "wrestling_men_v1", "player", ""), ("Wrestling, women", "wrestling_women_v1", "player", ""),   # RULES v1.80: main lists
     ("Judo, men", "judo_men_v1", "player", ""), ("Judo, women", "judo_women_v1", "player", ""),
     ("Weightlifting, men", "weightlifting_men_v1", "player", ""), ("Weightlifting, women", "weightlifting_women_v1", "player", ""),
     ("Football", "football_full_v1", "player", ""), ("Tennis, men", "tennis_atp_v1", "player", ""), ("Tennis, women", "tennis_wta_v1", "player", ""),
     ("Basketball", "nba_raptor_v2", "player", ""), ("Chess", "chess_v4", "player", ""), ("Boxing", "boxing_wiki_elo_main", "boxer", ""),
     ("American football, quarterbacks", "nfl_qb_v3", "player", ""), ("Handball", "handball_v1", "player", ""),
     ("Football, women", "football_women_v1", "player", ""), ("Field hockey, men", "hockey_men_v1", "player", ""),
     ("Field hockey, women", "hockey_women_v1", "player", ""), ("Rugby union, men", "rugby_men_v1", "player", ""),
     ("Ice hockey, women", "hockey_ice_women_v1", "player", ""), ("MMA, men", "mma_men_v1", "player", ""), ("MMA, women", "mma_women_v1", "player", ""),
     ("Golf, men", "golf_men_v1", "player", ""), ("Golf, women", "golf_women_v1", "player", ""), ("Darts, men", "darts_men_v1", "player", ""),
     ("Darts, women", "darts_women_v1", "player", ""), ("Squash, men", "squash_men_v1", "player", ""), ("Squash, women", "squash_women_v1", "player", ""),
     ("Sumo", "sumo_men_v1", "player", ""), ("Table tennis, men", "tt_men_v1", "player", ""), ("Table tennis, women", "tt_women_v1", "player", ""),
     ("Karate, men", "karate_men_v1", "player", ""), ("Karate, women", "karate_women_v1", "player", ""),
     ("Handball, women", "handball_women_v1", "player", ""), ("Basketball, women", "basketball_women_v1", "player", ""),
     ("Road cycling, women", "cycling_women_v1", "player", "")])

if __name__ == "__main__":
    main()
