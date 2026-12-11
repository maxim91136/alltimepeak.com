"""Shared steps for whole-field runs from open collections (METRICS v2.30 onward).
season values -> d against the season's top field -> blocks -> composite, bootstrap, tiers -> CSV rows."""
import csv, gzip, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m


def read_gz(path, encoding="utf-8"):
    with gzip.open(path, "rt", encoding=encoding, newline="") as f:
        return list(csv.DictReader(f))


def season_ds(values_by_season, field_n=m.FIELD_N):
    """values_by_season: {season: {player: value}} -> {player: [(season, d)]} in season order."""
    out = {}
    for y in sorted(values_by_season):
        vals = values_by_season[y]
        allv = list(vals.values())
        for p, v in vals.items():
            d = m.season_d(v, allv, field_n=field_n)
            if d is not None:
                out.setdefault(p, []).append((y, d))
    return out


def window(seasons, start=None, end=None, min_in=5, min_share=0.5):
    """RULES v1.31 §3n-1: keep only seasons inside [start, end]; a player stays if he has min_in seasons inside and at least
    min_share of his recorded seasons inside. Returns (kept {p: [(y, d)]}, out {p: (n_in, n_all, first, last)})."""
    kept, out = {}, {}
    for p, ss in seasons.items():
        inside = [(y, d) for y, d in ss if (start is None or y >= start) and (end is None or y <= end)]
        if len(inside) >= min_in and len(inside) >= min_share * len(ss):
            kept[p] = inside
        elif ss:
            out[p] = (len(inside), len(ss), ss[0][0], ss[-1][0], round(max(d for _, d in ss), 2))
    return kept, out


def write_out(out, names, field, why, path, extra=None):
    """Who leaves a list by a window (for the legends section)."""
    rows = [{"player": names.get(p, p), "field": field, "seasons_recorded": f"{v[2]}–{v[3]}", "seasons_in_window": v[0], "seasons_all": v[1],
             "best_season_d": v[4], "why": why, **((extra or {}).get(p, {}))} for p, v in out.items() if v[1] >= 5]
    rows.sort(key=lambda r: (-r["best_season_d"], r["player"]))   # the most dominant seasons first
    if rows:
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)


def score(seasons, titles, names, weights=m.WEIGHTS, extra=None, min_seasons=m.D_BEST, fields=None, n_boot=1000):
    """seasons: {player: [(season, d)]}; titles: {player: (won, contestable)}; fields: {player: [S value per season]} or None.
    Returns list of row dicts sorted by rank."""
    keep = {p: s for p, s in seasons.items() if len(s) >= min_seasons}
    rel = m.relevant({p: [d for _, d in s] for p, s in keep.items()})
    keep = {p: s for p, s in keep.items() if p in rel}        # list = reference group (RULES v1.3); others cannot reach the top
    ds_by = {p: [d for _, d in s] for p, s in keep.items()}
    tit = {p: titles.get(p, (0, len(keep[p]))) for p in keep}
    fl = {p: fields[p] for p in keep} if fields else None
    pop = {p: m.blocks(ds_by[p], *tit[p], fields=fl[p] if fl else None) for p in keep}
    ref = m.relevant(ds_by)
    sc = m.composite(pop, weights, ref=ref)
    rk = m.ranks(sc)
    ds_ok = {p: ds_by[p] for p in sc}
    _, rank_ci = m.bootstrap(ds_ok, tit, n=n_boot, weights=weights, ref=ref, fields={p: fl[p] for p in sc} if fl else None)
    wr = m.rank_range_over_weights({p: pop[p] for p in sc}, weights, ref=ref)
    tiers = m.tiers(rank_ci)
    tier_of = {x: i + 1 for i, t in enumerate(tiers) for x in t}
    rows = []
    for p in sorted(sc, key=lambda x: rk[x]):
        s = keep[p]
        b = pop[p]
        best = max(s, key=lambda x: x[1])
        row = {"rank": rk[p], "tier": tier_of[p], "player": names.get(p, p), "seasons": f"{s[0][0]}–{s[-1][0]}", "eligible_seasons": len(s)}
        if extra:
            row.update(extra.get(p, {}))
        row.update({"best_d": round(best[1], 2), "best_d_season": best[0], "D": round(b["D"], 2), "P": round(b["P"], 2), "L": b["L"], "T": round(b["T"], 3)})
        if fl:
            row["S"] = round(b["S"], 3)
        row.update({"score": round(sc[p], 3), "rank_p5": rank_ci[p][0], "rank_p95": rank_ci[p][1],
                    "rank_weights_best": wr[p][0], "rank_weights_worst": wr[p][1]})
        rows.append(row)
    return rows


def write(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def show(rows, n=15, cols=("rank", "tier", "player", "seasons", "eligible_seasons", "D", "P", "L", "T", "score", "rank_p5", "rank_p95")):
    for r in rows[:n]:
        print(*[r.get(c) for c in cols])
