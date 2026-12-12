"""All-Time Peak football run 1/2: top-5 leagues 1995-96 to 2024-25 (run 1) or 2025-26 (run 2, pass SRC OUT) (METRICS v2.8, RULES v1.4). Scorers and assist leaders only."""
import csv, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

SRC = sys.argv[1] if len(sys.argv) > 1 else "data/raw/football/top5_scorers_1995_2024.txt"
OUT = sys.argv[2] if len(sys.argv) > 2 else "results/football_v1.csv"
GOALS_ONLY = len(sys.argv) > 3 and sys.argv[3] == "goals"  # METRICS v2.9
STRENGTH = len(sys.argv) > 4 and sys.argv[4] == "strength"  # METRICS v2.28, RULES v1.6: block S from league strength; RULES v1.82: league strength v2 (schochastics, ODC-By), engsoccerdata removed
LS = {}
if STRENGTH:
    for r in csv.DictReader(open("data/seasons/football_league_strength_v2.csv", encoding="utf-8")):
        LS[({"ENG": "EPL"}.get(r["league"], r["league"]), int(r["season"]))] = float(r["mean_elo"])
W = m.WEIGHTS_TEAM_S if STRENGTH else m.WEIGHTS
# Ballon d'Or winners, English Wikipedia "Ballon d'Or" rev. 1388488065 (2020 not awarded)
BDO = {1995: "George Weah", 1996: "Matthias Sammer", 1997: "Ronaldo", 1998: "Zinedine Zidane", 1999: "Rivaldo", 2000: "Luís Figo", 2001: "Michael Owen",
       2002: "Ronaldo", 2003: "Pavel Nedvěd", 2004: "Andriy Shevchenko", 2005: "Ronaldinho", 2006: "Fabio Cannavaro", 2007: "Kaká", 2008: "Cristiano Ronaldo",
       2009: "Lionel Messi", 2010: "Lionel Messi", 2011: "Lionel Messi", 2012: "Lionel Messi", 2013: "Cristiano Ronaldo", 2014: "Cristiano Ronaldo",
       2015: "Lionel Messi", 2016: "Cristiano Ronaldo", 2017: "Cristiano Ronaldo", 2018: "Luka Modrić", 2019: "Lionel Messi", 2021: "Lionel Messi",
       2022: "Karim Benzema", 2023: "Lionel Messi", 2024: "Rodri", 2025: "Ousmane Dembélé",
       2026: "Harry Kane"}  # 2026: ceremony 26 Oct 2026 (AP/NBC, SI); only counted when the data reach 2025-26
ALIAS = {"inter milan": "internazionale", "ac milan": "milan"}
def club(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()
    return ALIAS.get(s, s)
def clean_name(s):
    s = re.sub(r"^.+?, .+?(?=[A-Z][a-zé]+ [A-Z])", "", s) if "," in s else s  # "Lewandowski, RobertRobert Lewandowski"
    return s.strip()

seasons, titles_won, clubs_by = {}, {}, {}
for line in open(SRC, encoding="utf-8"):
    if line.startswith("#") or not line.strip():
        continue
    key, rev, champ, g, a = line.rstrip("\n").split("#")
    if GOALS_ONLY: a = ""
    y = int(key[3:])
    champ_c = club(re.split(r"\d", champ)[0])
    G = {}; A = {}
    for part, tgt in ((g, G), (a, A)):
        for row in filter(None, part.split(";")):
            bits = row.split("/")
            if len(bits) < 3 or not bits[-1].isdigit():
                continue
            name = clean_name(bits[0]); tgt[name] = (int(bits[-1]), "/".join(bits[1:-1]))
    names = sorted(set(G) | set(A))
    if len(names) < 3:
        continue
    zg = dict(zip([n for n in names if n in G], m.zscores([G[n][0] for n in names if n in G]), strict=False))
    za = dict(zip([n for n in names if n in A], m.zscores([A[n][0] for n in names if n in A]), strict=False)) if A else {}
    mv = {}
    for n in names:
        parts = [(0.62, zg[n])] if n in zg else []
        if A and n in za: parts.append((0.38, za[n]))
        mv[n] = sum(w * z for w, z in parts) / sum(w for w, _ in parts)
    vals = list(mv.values())
    for n in names:
        c = (G.get(n) or A.get(n))[1]
        seasons.setdefault(n, []).append((y, key[:3], m.season_d(mv[n], vals), G.get(n, (None,))[0], A.get(n, (None,))[0]))
        won = champ_c and (club(c).startswith(champ_c) or champ_c in club(c))
        titles_won[n] = titles_won.get(n, 0) + (1 if won else 0)

pop, ds_by, tit, extra, fi_by = {}, {}, {}, {}, {}
for n, ss in seasons.items():
    ss.sort()
    if len(ss) < m.D_BEST:
        continue
    y0, y1 = ss[0][0], ss[-1][0] + 1
    bdo = sum(1 for yr, w in BDO.items() if w == n and y0 <= yr <= y1)
    ds = [d for _, _, d, _, _ in ss]
    ds_by[n] = ds; tit[n] = (bdo + 0.5 * titles_won.get(n, 0), len(ss))
    fi_by[n] = [LS[(lg, max(y2 for l2, y2 in LS if l2 == lg and y2 <= yr))] for yr, lg, *_ in ss] if STRENGTH else None   # a season missing in the source uses the last rated one before it (v2.28)
    pop[n] = m.blocks(ds, *tit[n], None, fi_by[n]); extra[n] = (bdo, titles_won.get(n, 0))
ref = m.relevant(ds_by)
sc = m.composite(pop, W, ref=ref); rk = m.ranks(sc)
rk_e = m.ranks(m.composite(pop, m.WEIGHTS_EFFICIENCY, ref=ref)); rk_old = m.ranks(m.composite(pop, m.WEIGHTS, ref=ref))
ci, rank_ci = m.bootstrap(ds_by, tit, ref=ref, weights=W, fields=fi_by if STRENGTH else None)
wr = m.rank_range_over_weights(pop, W, ref=ref)
tiers = m.tiers(rank_ci); tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
rows = []
for n in sorted(sc, key=lambda x: rk[x]):
    b = pop[n]; ss = seasons[n]
    rows.append({"rank": rk[n], "tier": tier_of[n], "player": n, "seasons": f"{ss[0][0]}–{ss[-1][0]+1}", "listed_seasons": len(ss),
                 "leagues": ",".join(sorted({l for _, l, _, _, _ in ss})), "goals_listed": sum(g or 0 for *_, g, _ in ss),
                 "ballon_dor": extra[n][0], "league_titles": extra[n][1], "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3),
                 "score": round(sc[n], 3), "rank_p5": rank_ci[n][0], "rank_p95": rank_ci[n][1], "rank_weights_best": wr[n][0], "rank_weights_worst": wr[n][1],
                 "rank_efficiency": rk_e[n]})
    if STRENGTH:
        rows[-1].update({"S_league_strength": round(b["S"]), "rank_without_S": rk_old[n]})
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("players with 5+ listed seasons:", len(pop), "reference:", len(ref))
for r in rows[:15]:
    print(r["rank"], r["tier"], r["player"], r["seasons"], r["listed_seasons"], r["ballon_dor"], r["league_titles"], r["D"], r["P"], r["L"], r["T"], r["score"], (r["rank_p5"], r["rank_p95"]), "eff", r["rank_efficiency"], r.get("S_league_strength"), r.get("rank_without_S"))
for p in ["Lionel Messi", "Cristiano Ronaldo", "Ronaldo", "Zinedine Zidane", "Thierry Henry", "Robert Lewandowski", "Kylian Mbappé", "Harry Kane", "Zlatan Ibrahimović"]:
    r = [x for x in rows if x["player"] == p]
    print("CHECK", p, (r[0]["rank"], r[0]["tier"], (r[0]["rank_p5"], r[0]["rank_p95"]), "eff", r[0]["rank_efficiency"], r[0]["listed_seasons"], r[0]["seasons"]) if r else ("not scored: " + str(len(seasons.get(p, []))) + " listed seasons"))
