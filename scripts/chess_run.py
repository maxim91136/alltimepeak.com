"""All-Time Peak chess: official Elo, open list. Run 1 (METRICS v2.16) and run 2 with E and S (METRICS v2.22, RULES v1.5).
Usage: python3 scripts/chess_run.py [v1|v2]   -> results/chess_v1.csv or chess_v2.csv
Data: data/raw/chess/olimpbase_top20_1967_2001.txt (OlimpBase, non-commercial, cite source),
      data/raw/chess/wikidata_elo_january_2001_2026.txt (Wikidata P1087, CC0).
"""
import csv, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

OLIMP = "data/raw/chess/olimpbase_top20_1967_2001.txt"
WIKI = "data/raw/chess/wikidata_elo_january_2001_2026.txt"
INACTIVE = {("fischer", 1973), ("fischer", 1974), ("fischer", 1975)}
ALIAS = {"kortschnoj": "korchnoi", "jussupow": "yusupov", "dzindzikhashvili": "dzindzichashvili", "ivanchuk vasyl": "ivanchuk vassily",
         "kaidanov grigory": "kaidanov gregory", "yermolinsky alex": "yermolinsky alexey"}
CHAMPION = {}
for name, a, b in [("spassky", 1969, 1971), ("fischer", 1972, 1974), ("karpov", 1975, 1984), ("kasparov", 1985, 1999), ("kramnik", 2000, 2006),
                   ("anand", 2007, 2012), ("carlsen", 2013, 2022), ("ding", 2023, 2023), ("gukesh", 2024, 2026)]:
    for y in range(a, b + 1):
        CHAMPION[y] = name


CM_CHAMP = [("steinitz", 1886, 1893), ("lasker", 1894, 1920), ("capablanca", 1921, 1926), ("alekhine", 1927, 1934), ("euwe", 1935, 1936),
            ("alekhine", 1937, 1945), ("botvinnik", 1948, 1956), ("smyslov", 1957, 1957), ("botvinnik", 1958, 1959), ("tal", 1960, 1960),
            ("botvinnik", 1961, 1962), ("petrosian", 1963, 1968)]   # before 1969, as in the Chessmetrics run (open_runs.CM_CHAMP)


def ascii_(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()


def key(name):
    """'Kasparov, Garry' and 'Garry Kasparov' -> 'kasparov garry'."""
    if "," in name:
        last, first = [x.strip() for x in name.split(",", 1)]
    else:
        parts = name.split()
        first, last = " ".join(parts[:-1]), parts[-1]
        if name in ("Ding Liren", "Wang Hao", "Wei Yi", "Yu Yangyi", "Li Chao", "Ni Hua", "Bu Xiangzhi", "Wang Yue"):
            last, first = parts[0], " ".join(parts[1:])
        if name.startswith("Gukesh"):
            last, first = "Gukesh", "D"
    k = ALIAS.get(ascii_(last), ascii_(last)) + (" " + ascii_(first).split()[0] if first else "")
    return ALIAS.get(k, k)


def load(olimp=True):
    lists = {}   # season -> {key: rating}
    names = {}
    for line in (open(OLIMP, encoding="utf-8") if olimp else []):
        if not line.startswith("@"):
            continue
        tag, body = line[1:].strip().split(" ", 1)
        season = int(tag[:4]) - 1
        if season in lists:
            continue
        lists[season] = {}
        for item in body.split("|"):
            n, r = item.rsplit(";", 1)
            k = key(n); lists[season][k] = int(r); names.setdefault(k, n)
    prev = {}
    for line in open(WIKI, encoding="utf-8"):
        if not line.startswith("@"):
            continue
        tag, body = line[1:].strip().split(" ", 1)
        year = int(tag[:4])
        cur = {}
        for item in body.split("|"):
            n, r = item.rsplit(";", 1)
            k = key(n); cur[k] = int(r); names[k] = n
        if year >= 2002 and sum(1 for r in cur.values() if r >= 2700) >= 10:   # fewer = Wikidata gap (2022, 2023)
            active = {k: r for k, r in cur.items() if prev.get(k) != r}
            top = dict(sorted(active.items(), key=lambda x: -x[1])[:20])
            lists[year - 1] = top
        prev = cur
    return lists, names


def shown(n):
    """'Lasker, Emanuel' -> 'Emanuel Lasker'; middle initials dropped, 'Sr'/'Jr' kept."""
    if "," not in n:
        return n
    last, first = [x.strip() for x in n.split(",", 1)]
    parts = first.split()
    suf = [p for p in parts if p in ("Sr", "Jr")]
    given = [p for p in parts if p not in ("Sr", "Jr") and not (len(p.rstrip(".")) == 1)]
    return " ".join(given + [last] + suf)


def load_v3():
    """Model 1.4a: Chessmetrics yearly ratings (CC BY 4.0) up to 2000, top 20 per year, instead of OlimpBase (no licence);
    FIDE January ratings from Wikidata (CC0) from 2001 as in run 1."""
    import gzip
    lists, names = load(olimp=False)
    with gzip.open("data/raw/open/chessmetrics/ranking_chessplayers_1851_2000_yearly.csv.gz", "rt", encoding="latin-1") as fh:
        by = {}
        for r in csv.DictReader(fh):
            p = r["Player"]
            try:
                p = p.encode("latin-1").decode("utf-8")       # the yearly file holds UTF-8 names read as Latin-1
            except UnicodeError:
                pass
            by.setdefault(int(r["year"]), {})[p] = float(r["Rating"])
    for y, d in by.items():
        top = dict(sorted(d.items(), key=lambda x: -x[1])[:20])
        lists[y] = {}
        for n, r in top.items():
            k = key(n); lists[y][k] = r; names.setdefault(k, shown(n))
    return lists, names


def main(version="v1"):
    v2 = version == "v2"; W = m.WEIGHTS_ELO if v2 else m.WEIGHTS
    if version == "v3":
        for n, a, b in CM_CHAMP:
            for y in range(a, b + 1):
                CHAMPION.setdefault(y, n)
    lists, names = load_v3() if version == "v3" else load(olimp=False) if version == "v4" else load()   # v4: model 1.4c, Wikidata only
    seasons = {}
    for y in sorted(lists):
        lst = {k: r for k, r in lists[y].items() if (k.split()[0], y) not in INACTIVE}
        vals = list(lst.values())
        ranked = sorted(lst, key=lambda q: -lst[q])
        for k, r in lst.items():
            riv = [lst[q] for q in ranked if q != k][:m.FIELD_N]
            seasons.setdefault(k, []).append((y, m.season_d(r, vals), r, sum(riv) / len(riv)))
    pop, ds_by, tit, el_by, fi_by = {}, {}, {}, {}, {}
    for k, ss in seasons.items():
        ss.sort()
        if len(ss) < m.D_BEST:
            continue
        ds = [x[1] for x in ss]
        won = sum(1 for x in ss if CHAMPION.get(x[0]) == k.split()[0])
        el_by[k] = [x[2] for x in ss]; fi_by[k] = [x[3] for x in ss]
        ds_by[k] = ds; tit[k] = (won, len(ss)); pop[k] = m.blocks(ds, won, len(ss), el_by[k] if v2 else None, fi_by[k] if v2 else None)
    ref = m.relevant(ds_by)
    sc = m.composite(pop, W, ref=ref); rk = m.ranks(sc)
    rk_e = m.ranks(m.composite(pop, m.WEIGHTS_EFFICIENCY, ref=ref)); rk_old = m.ranks(m.composite(pop, m.WEIGHTS, ref=ref))
    ci, rank_ci = m.bootstrap(ds_by, tit, ref=ref, weights=W, elos=el_by if v2 else None, fields=fi_by if v2 else None)
    wr = m.rank_range_over_weights(pop, W, ref=ref)
    tiers = m.tiers(rank_ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    out = []
    for k in sorted(sc, key=lambda x: rk[x]):
        ss = seasons[k]; b = pop[k]; best = max(ss, key=lambda s: s[2]); bestd = max(ss, key=lambda s: s[1])
        out.append({"rank": rk[k], "tier": tier_of[k], "player": names[k], "seasons": f"{ss[0][0]}–{ss[-1][0]}", "listed_seasons": len(ss),
                    "champion_years": tit[k][0], "peak_rating": best[2], "peak_year": best[0], "best_d": round(bestd[1], 2), "best_d_year": bestd[0],
                    "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3), "score": round(sc[k], 3),
                    "rank_p5": rank_ci[k][0], "rank_p95": rank_ci[k][1], "rank_weights_best": wr[k][0], "rank_weights_worst": wr[k][1], "rank_efficiency": rk_e[k]})
        if v2:
            out[-1].update({"E": round(b["E"]), "S": round(b["S"]), "rank_without_elo_blocks": rk_old[k]})
    with open(f"results/chess_{version}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print("seasons", min(lists), max(lists), "players 5+", len(pop), "reference", len(ref))
    for r in out[:15]:
        print(r["rank"], r["tier"], r["player"], r["seasons"], r["listed_seasons"], r["champion_years"], r["peak_rating"], r["peak_year"], r["best_d"], r["best_d_year"], r["D"], r["P"], r["L"], r["T"], r["score"], (r["rank_p5"], r["rank_p95"]), "eff", r["rank_efficiency"], r.get("E"), r.get("S"), r.get("rank_without_elo_blocks"))
    print("top-10 mean:", " ".join(f"{y}:{round(sum(sorted(lists[y].values())[-10:]) / 10)}" for y in sorted(lists) if y % 5 == 0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v1")
