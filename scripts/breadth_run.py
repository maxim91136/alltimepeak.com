"""All-Time Peak breadth of a field (RULES v1.21): effective number of countries among the 50 best of the main list.
Usage: python3 scripts/breadth_run.py"""
import csv, gzip, io, os, re, zipfile
from collections import Counter

TOP = 50
SUP = "data/raw/wikidata/countries_v178_2026-12-07.txt"
SUP2 = "data/raw/wikidata/countries_v180_2026-12-08.txt"
SUP3 = "data/raw/wikidata/countries_v14a_2026-12-09.txt"   # model 1.4a: basketball RAPTOR list   # RULES v1.80: gymnastics with World Championships


def rows(fn):
    return list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))


def gz(path):
    return list(csv.DictReader(gzip.open(path, "rt", encoding="utf-8-sig")))


def by_name(pairs):
    """name -> country; a name with two different countries is ambiguous (None)."""
    out = {}
    for n, c in pairs:
        if n in out and out[n] != c:
            out[n] = None
        else:
            out.setdefault(n, c)
    return out


def eff(countries):
    known = [c for c in countries if c]
    cnt = Counter(known)
    n = len(known)
    return (round(1 / sum((v / n) ** 2 for v in cnt.values()), 2) if n else None), cnt, len(countries) - n


def main():
    # RULES v1.78 K3: countries still missing among the 50 best, looked up in Wikidata (CC0; P1532, else P27; English label + occupation)
    sup = {}
    for fn in (SUP, SUP2, SUP3):
        if not os.path.exists(fn):
            continue
        for line in open(fn, encoding="utf-8"):
            if not line.startswith("#") and line.strip():
                f, n, c, _via = line.rstrip("\n").split("|")
                sup[(f, n)] = c or None
    def noc_of(fn, n):
        return next((r["noc"] for r in rows(fn) if r["player"] == n and r["noc"]), None)
    box = {}   # RULES v1.80: boxing countries from the pool's Wikidata items (P1532, else P27 if exactly one)
    bw = "data/raw/boxing/wiki_2026-12-08/wikidata.tsv"
    if os.path.exists(bw):
        for line in open(bw, encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if line.startswith("#") or c[0] == "article" or len(c) < 5:
                continue
            p27 = [x for x in c[4].split(";") if x]
            cty = c[3].split(";")[0] if c[3] else (p27[0] if len(p27) == 1 else None)
            box[re.sub(r" \(boxer.*\)$", "", c[0])] = cty
    nhl = by_name((f'{r["firstName"]} {r["lastName"]}', r["birthCountry"] or None) for r in gz("data/raw/open/hockey_databank/Master.csv.gz"))
    mlb = by_name((f'{r["nameFirst"]} {r["nameLast"]}', r["birthCountry"] or None) for r in gz("data/raw/open/baseballdatabank/People.csv.gz"))
    z = zipfile.ZipFile("data/raw/open/f1db/f1db-csv.zip")
    f1 = by_name((r["name"], r["nationalityCountryId"]) for r in csv.DictReader(io.TextIOWrapper(z.open("f1db-drivers.csv"), encoding="utf-8")))
    fields = [
        ("Ice hockey, forwards", [nhl.get(r["player"]) for r in rows("nhl_forwards_v1")[:TOP]]),
        ("Ice hockey, defencemen", [nhl.get(r["player"]) for r in rows("nhl_defence_v1")[:TOP]]),
        ("Ice hockey, goalkeepers", [nhl.get(r["player"]) for r in rows("nhl_goalies_v1")[:TOP]]),
        ("Baseball, batters", [mlb.get(r["player"]) for r in rows("baseball_batters_v1")[:TOP]]),
        ("Baseball, pitchers", [mlb.get(r["player"]) for r in rows("baseball_pitchers_v1")[:TOP]]),
        ("Cricket, Test batting", [r["country"] for r in rows("cricket_batting_v1")[:TOP]]),
        ("Formula 1", [f1.get(r["driver"]) for r in rows("f1_v1_3")[:TOP]]),
        ("Alpine skiing, men", [r["country"] for r in rows("alpine_men_adj_v1")[:TOP]]),   # model 1.1: main lists, country from the flag beside each win
        ("Alpine skiing, women", [r["country"] for r in rows("alpine_women_adj_v1")[:TOP]]),   # RULES v1.80: main list
        ("Road cycling, men", [r["country"] for r in rows("cycling_road_v1")[:TOP]]),
        ("Cross-country skiing, men", [r["country"] for r in rows("crosscountry_men_adj_v1")[:TOP]]),
        ("Cross-country skiing, women", [r["country"] for r in rows("crosscountry_women_adj_v1")[:TOP]]),
        ("Biathlon, men", [r["country"] or noc_of("olympic_biathlon_men_v1", r["player"]) or sup.get(("Biathlon, men", r["player"])) for r in rows("biathlon_men_adj_v1")[:TOP]]),   # model 1.1: main lists
        ("Biathlon, women", [r["country"] or noc_of("olympic_biathlon_women_v1", r["player"]) or sup.get(("Biathlon, women", r["player"])) for r in rows("biathlon_women_adj_v1")[:TOP]]),
    ]
    for sp, en in (("athletics", "Athletics"), ("swimming", "Swimming")):
        for g, ge in (("M", "men"), ("W", "women")):
            fields.append((f"{en}, {ge}", [r["noc"] or sup.get((f"{en}, {ge}", r["player"])) for r in rows(f"championship_{sp}_v1") if r["gender"] == g][:TOP]))
    for g, ge in (("M", "men"), ("W", "women")):
        fields.append((f"Gymnastics, {ge}", [r["noc"] or sup.get((f"Gymnastics, {ge}", r["player"])) for r in rows("championship_gymnastics_v1") if r["gender"] == g][:TOP]))   # RULES v1.80
    for g in ("men", "women"):   # RULES v1.80: main list (world-level titles), country from the Olympic medal list, else Wikidata
        fields.append((f"Wrestling, {g}", [noc_of(f"olympic_wrestling_{g}_v1", r["player"]) or sup.get((f"Wrestling, {g}", r["player"])) for r in rows(f"wrestling_{g}_v1")[:TOP]]))
    fields.append(("Judo, men", [r["noc"] or None for r in rows("judo_men_v1")[:TOP]]))   # RULES v1.54: flag in the medal lists
    fields.append(("Judo, women", [r["noc"] or None for r in rows("judo_women_v1")[:TOP]]))
    fields.append(("Weightlifting, men", [r["noc"] or None for r in rows("weightlifting_men_v1")[:TOP]]))   # model 1.3
    fields.append(("Weightlifting, women", [r["noc"] or None for r in rows("weightlifting_women_v1")[:TOP]]))
    same = {"Kingdom of Denmark": "Denmark", "Kingdom of the Netherlands": "Netherlands"}
    wd = {}
    for line in open("data/raw/wikidata/countries_top50_2026-12-05.txt", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f, n, c, _via = line.rstrip("\n").split("|")
        wd[(f, n)] = same.get(c, c) or None
    for key, label, fn, col, _flt in (("football", "Football", "football_full_v1", "player", None), ("tennis_m", "Tennis, men", "tennis_atp_v1", "player", None),
                                      ("tennis_w", "Tennis, women", "tennis_wta_v1", "player", None), ("basketball", "Basketball", "nba_raptor_v2", "player", None),
                                      ("chess", "Chess", "chess_v4", "player", None), ("boxing", "Boxing", "boxing_wiki_elo_main", "boxer", None),   # RULES v1.80: main lists
                                      ("nfl", "American football, quarterbacks", "nfl_qb_v3", "player", None), ("handball", "Handball", "handball_v1", "player", None)):
        fields.append((label, [wd.get((key, r[col])) or sup.get((label, r[col])) or box.get(r[col]) for r in rows(fn)[:TOP]]))
    # RULES v1.49: honours fields, nationality beside the name in the award tables
    nat = {}
    for line in open("data/raw/honours/nationalities.txt", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        n, c = line.rstrip("\n").split("|")
        nat[n] = c
    for label, fn in (("Football, women", "football_women_v1"), ("Field hockey, men", "hockey_men_v1"), ("Field hockey, women", "hockey_women_v1"),
                      ("Rugby union, men", "rugby_men_v1"), ("Ice hockey, women", "hockey_ice_women_v1")):
        fields.append((label, [nat.get(r["player"]) for r in rows(fn)[:TOP]]))
    # RULES v1.53: MMA, the flag beside the name in the champion lists
    flag = {}
    for line in open("data/raw/mma/countries.txt", encoding="utf-8"):
        if not line.startswith("#") and line.strip():
            n, c = line.rstrip("\n").split("|")
            flag[n] = c
    for label, fn in (("MMA, men", "mma_men_v1"), ("MMA, women", "mma_women_v1")):
        fields.append((label, [flag.get(r["player"]) for r in rows(fn)[:TOP]]))
    # RULES v1.62: the flag beside the champion; PDC and sumo tables carry none (gap)
    more = {}
    for line in open("data/raw/honours/countries_more.txt", encoding="utf-8"):
        if not line.startswith("#") and line.strip():
            n, c = line.rstrip("\n").split("|")
            more[n] = c
    for label, fn in (("Golf, men", "golf_men_v1"), ("Golf, women", "golf_women_v1"), ("Darts, men", "darts_men_v1"), ("Darts, women", "darts_women_v1"),
                      ("Squash, men", "squash_men_v1"), ("Squash, women", "squash_women_v1"), ("Sumo", "sumo_men_v1"),
                      ("Table tennis, men", "tt_men_v1"), ("Table tennis, women", "tt_women_v1"),
                      ("Karate, men", "karate_men_v1"), ("Karate, women", "karate_women_v1")):
        fields.append((label, [more.get(r["player"]) or sup.get((label, r["player"])) for r in rows(fn)[:TOP]]))
    sumo = {}   # RULES v1.78: the sumo tables carry no flag; country from the riders' Wikipedia categories
    for line in open("data/raw/honours/countries_sumo_2026-12-07.txt", encoding="utf-8"):
        if not line.startswith("#") and line.strip():
            n, c, *_ = line.rstrip("\n").split("|")
            sumo[n] = c or None
    fields = [(f, [sumo.get(r["player"]) for r in rows("sumo_men_v1")[:TOP]]) if f == "Sumo" else (f, cs) for f, cs in fields]
    women = {}   # RULES v1.70
    for line in open("data/raw/honours/countries_women.txt", encoding="utf-8"):
        if not line.startswith("#") and line.strip():
            n, c = line.rstrip("\n").split("|")
            women[n] = c
    for label, fn in (("Handball, women", "handball_women_v1"), ("Basketball, women", "basketball_women_v1"), ("Road cycling, women", "cycling_women_v1")):
        fields.append((label, [women.get(r["player"]) for r in rows(fn)[:TOP]]))
    out = []
    for f, cs in fields:
        e, cnt, unknown = eff(cs)
        top3 = ", ".join(f"{c} {v}" for c, v in cnt.most_common(3))
        out.append({"field": f, "athletes": len(cs), "without_country": unknown, "countries": len(cnt), "breadth": e, "largest": top3})
    out.sort(key=lambda r: -(r["breadth"] or 0))
    with open("results/breadth_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(f'{r["field"]:32s} {str(r["breadth"]):6} countries {r["countries"]:3}  unknown {r["without_country"]:2}  {r["largest"]}')


if __name__ == "__main__":
    main()
