"""Core blocks of the All-Time Peak model. Pure functions, no I/O.

RULES.md section 2: D (dominance), P (peak), L (longevity), T (titles).
Section 4: composite = weighted sum of block z-scores within one population.
Section 5: season bootstrap and weight sensitivity.
"""
from __future__ import annotations

import random
from statistics import mean, pstdev

FIELD_N = 10
D_BEST = 5
P_RUN = 3
L_THRESHOLD = 1.0
L_CAP = 15
WEIGHTS = {"D": 0.40, "P": 0.25, "L": 0.20, "T": 0.15}
WEIGHTS_EFFICIENCY = {"D": 0.40, "P": 0.25, "L": 0.10, "T": 0.25}  # RULES v1.4
WEIGHTS_TEAM_S = {"D": 0.36, "P": 0.225, "L": 0.18, "T": 0.135, "S": 0.10}  # RULES v1.6, pooled leagues in team sports
WEIGHTS_ELO = {"D": 0.30, "P": 0.20, "L": 0.15, "T": 0.15, "E": 0.10, "S": 0.10}  # RULES v1.5, sports with Elo
SEED = 20261203


def zscores(values):
    """Population z-scores; all zero if there is no spread."""
    if not values:
        return []
    mu, sd = mean(values), pstdev(values)
    return [0.0 if sd == 0 else (v - mu) / sd for v in values]


SEASON_START = 4   # RULES v1.45: centre from place 4 on (top group left out); 1 = the earlier measure


def season_d(value, season_values, field_n=FIELD_N, start=None):
    """Distance of one value to its season: (value - mean of places start..start+n-1) / SD of places 1..n (RULES v1.45)."""
    start = SEASON_START if start is None else start
    srt = sorted(season_values, reverse=True)
    top = srt[:field_n]
    if len(top) < 2:
        return None
    centre = srt[start - 1:start - 1 + field_n] or top
    mu, sd = mean(centre), pstdev(top)
    if sd == 0:
        return 0.0
    return (value - mu) / sd


def block_D(ds, best=D_BEST):
    ds = [d for d in ds if d is not None]
    if len(ds) < best:
        return None
    return mean(sorted(ds, reverse=True)[:best])


def block_P(ds_in_order, run=P_RUN):
    """Best mean over `run` consecutive eligible seasons (missing seasons are skipped, not zero)."""
    ds = [d for d in ds_in_order if d is not None]
    if len(ds) < run:
        return None
    return max(mean(ds[i:i + run]) for i in range(len(ds) - run + 1))


def block_L(ds, threshold=L_THRESHOLD, cap=L_CAP):
    return min(sum(1 for d in ds if d is not None and d >= threshold), cap)


def block_T(won, contestable):
    if not contestable:
        return None
    return won / contestable


def block_E(elos, best=D_BEST):
    """RULES v1.5: strength = mean of the athlete's `best` highest season Elo values."""
    elos = [e for e in elos if e is not None]
    if len(elos) < best:
        return None
    return mean(sorted(elos, reverse=True)[:best])


def block_S(ds, fields, best=D_BEST):
    """RULES v1.5: competition = mean rival strength (top-10 Elo of the season without the athlete)
    in the athlete's `best` seasons by d."""
    pairs = [(d, f) for d, f in zip(ds, fields, strict=False) if d is not None and f is not None]
    if len(pairs) < best:
        return None
    return mean(f for _, f in sorted(pairs, key=lambda x: -x[0])[:best])


def blocks(ds_in_order, won, contestable, elos=None, fields=None):
    b = {"D": block_D(ds_in_order), "P": block_P(ds_in_order),
         "L": block_L(ds_in_order), "T": block_T(won, contestable)}
    if elos is not None:
        b["E"] = block_E(elos)
    if fields is not None:
        b["S"] = block_S(ds_in_order, fields)
    return b


def relevant(ds_by_athlete):
    """RULES v1.3: athletes with at least one eligible season at or above the top-10 mean (d >= 0)."""
    return {n for n, ds in ds_by_athlete.items() if any(d is not None and d >= 0 for d in ds)}


def composite(population, weights=WEIGHTS, norm="z", ref=None):
    """population: {name: {"D":..,"P":..,"L":..,"T":..}}; athletes with a gap are left out.

    norm="z": z-score of each block within the population (main).
    norm="pct": percentile rank within the population (check, RULES section 3).
    """
    names = [n for n, b in population.items() if all(b[k] is not None for k in weights)]
    refn = [n for n in names if ref is None or n in ref] or names
    out = {n: 0.0 for n in names}
    for k, w in weights.items():
        vals = [population[n][k] for n in names]
        if norm == "z":
            rv = [population[n][k] for n in refn]
            mu, sd = mean(rv), pstdev(rv)
            sc = [0.0 if sd == 0 else (v - mu) / sd for v in vals]
        else:
            rv = [population[n][k] for n in refn]
            sc = [sum(1 for v in rv if v < x) / max(1, len(rv) - 1) for x in vals]
        for n, s in zip(names, sc, strict=False):
            out[n] += w * s
    return out


def ranks(scores):
    order = sorted(scores, key=lambda n: -scores[n])
    return {n: i + 1 for i, n in enumerate(order)}


def bootstrap(population_seasons, titles, n=1000, seed=SEED, weights=WEIGHTS, ref=None, elos=None, fields=None):
    """Resample each athlete's seasons with replacement (order kept for P), recompute composite.

    population_seasons: {name: [d in season order]}; titles: {name: (won, contestable)}.
    elos, fields (optional, RULES v1.5): {name: [value per season]}, resampled with the same seasons.
    Returns {name: (p5, median, p95)} of composite score and {name: (best_rank, worst_rank)} of 5–95 % ranks.
    """
    rng = random.Random(seed)
    draws = {k: [] for k in population_seasons}
    rank_draws = {k: [] for k in population_seasons}
    for _ in range(n):
        pop = {}
        for name, ds in population_seasons.items():
            idx = sorted(rng.randrange(len(ds)) for _ in ds)
            sample = [ds[i] for i in idx]
            won, cont = titles[name]
            # titles resampled with the same share of seasons
            pop[name] = blocks(sample, won * len(sample) / len(ds) if ds else 0, cont,
                               [elos[name][i] for i in idx] if elos else None,
                               [fields[name][i] for i in idx] if fields else None)
        sc = composite(pop, weights, ref=ref)
        rk = ranks(sc)
        for name in sc:
            draws[name].append(sc[name])
            rank_draws[name].append(rk[name])
    def q(xs, p):
        xs = sorted(xs)
        return xs[min(len(xs) - 1, max(0, int(round(p * (len(xs) - 1)))))] if xs else None
    return ({k: (q(v, .05), q(v, .5), q(v, .95)) for k, v in draws.items() if v},
            {k: (q(v, .05), q(v, .95)) for k, v in rank_draws.items() if v})


def weight_variants(weights=WEIGHTS, change=0.5):
    """Each weight ×(1±change), others rescaled so the sum stays 1."""
    out = []
    for k in weights:
        for f in (1 - change, 1 + change):
            w = dict(weights)
            w[k] = weights[k] * f
            rest = 1 - w[k]
            others = sum(v for kk, v in weights.items() if kk != k)
            for kk in weights:
                if kk != k:
                    w[kk] = weights[kk] * rest / others
            out.append((f"{k}×{f}", w))
    return out


def rank_range_over_weights(population, weights=WEIGHTS, ref=None):
    rr = {}
    for _, w in [("base", weights)] + weight_variants(weights):
        rk = ranks(composite(population, w, ref=ref))
        for n, r in rk.items():
            lo, hi = rr.get(n, (r, r))
            rr[n] = (min(lo, r), max(hi, r))
    return rr


def tiers(rank_ci):
    """Tiers by 5–95 % rank ranges: a tier starts with the best remaining athlete;
    everyone whose best rank lies within that leader's range joins it (no chaining)."""
    order = sorted(rank_ci, key=lambda n: (rank_ci[n][0], rank_ci[n][1]))
    out, cur, lead_hi = [], [], None
    for n in order:
        lo, hi = rank_ci[n]
        if cur and lo > lead_hi:
            out.append(cur)
            cur, lead_hi = [], None
        if not cur:
            lead_hi = hi
        cur.append(n)
    if cur:
        out.append(cur)
    return out
