"""All-Time Peak pool weight (RULES v1.22): X_pool = X · w_size · w_breadth for every field.
Usage: python3 scripts/cross_sport_pool.py"""
import csv, math, os, sys
from statistics import median
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alltimepeak import model as m
import cross_sport_run as cs

OUT = "results/cross_sport_pool_v1.csv"
# RULES v1.31a §3n-3: centre at places 4-13 (main), 2-11 and 3-12 as scenarios; scale always places 1-n.
STARTS = (4, 2, 3)
# RULES v1.41: fields that count awards, X × 0.85 / 1 / 1.15 as a scenario axis
HONOURS = {"Handball", "Handball, women", "Basketball, women", "Football, women", "Field hockey, men", "Field hockey, women", "Rugby union, men", "Ice hockey, women"}
HF = (1.0,)   # RULES v1.78: award fields are not admitted (K1); the v1.41 axis has nothing left to vary
CAP = (True,)   # RULES v1.44a: the axis without ceiling (False) was withdrawn after its test run


ELITE_MIN_X = 1.0   # Model 1.1 step 2 (E): one spread ahead of the rivals, the threshold that already marks a dominant season (d >= 1)


def main():
    # RULES v1.52: participation as scenario axis, two official sources never mixed within a scenario
    pr = list(csv.DictReader(open("data/seasons/participation_v3.csv", encoding="utf-8")))
    # Model 1.2: the size weight is the competition number – nations in the last World Championship cycle,
    # qualification included (data/seasons/competition_v1.csv), one number per sport, mandatory in every scenario.
    # The key stays "members" so that the builder and the outputs keep their columns.
    import competition_check as cc
    comp = cc.load()
    part = {"members": {f: comp[cc.sport_of(f)] for f, _, _ in cs.FIELDS if cc.sport_of(f) in comp},
            "heads": {r["sport_field"]: float(r["heads"]) for r in pr if r["heads"]}}
    br = {r["field"]: float(r["breadth"]) for r in csv.DictReader(open("results/breadth_v2.csv", encoding="utf-8")) if r["breadth"]}   # RULES v1.77: breadth by era
    import index_admission as ia   # RULES v1.78: only admitted fields enter the joint lists
    adm = ia.run()
    fields = [f for f, _, _ in cs.FIELDS if adm[f]]
    data = {f: [cs.read(*v) for v in vs] for f, _, vs in cs.FIELDS if f in fields}
    nref = {src: median([part[src][f] for f in fields if f in part[src]]) for src in part}
    bref = median(br[f] for f in fields if f in br)

    def w_size(f, src):
        if src == "off" or f not in part[src]:   # off (v1.48) or a gap in this source: neutral
            return 1.0
        return math.sqrt(math.log(part[src][f]) / math.log(nref[src]))

    def w_breadth(f, on):
        if not on or f not in br:
            return 1.0
        return math.sqrt(math.log(1 + br[f]) / math.log(1 + bref))

    nv = max(len(v) for v in data.values())
    # RULES v1.78: heads (8 fields only) and the award axis (no award fields left) leave the scenarios
    # RULES v1.80: field sizes 10 and 20 (five rivals dropped)
    # Model 1.1 step 2 (A): breadth leaves the scenarios – where the best come from is not how deep the competition is (72 → 36)
    # Model 1.2: the competition number is mandatory, the axis with/without leaves (36 → 18)
    scen = [(k, n, form, on, st, hf, cap) for k in range(nv) for n in (10, 20) for form in ("members",) for on in (False,) for st in STARTS for hf in HF for cap in CAP]
    listed = {(f, cs.ident(p)) for f in fields for p, _ in sorted(data[f][0], key=lambda x: -x[1])[:10]}
    pooled, display = [], {}
    for k, n, form, on, st, hf, cap in scen:
        xs = {}
        for f in fields:
            lst = data[f][k] if k < len(data[f]) else data[f][0]
            w = w_size(f, form) * w_breadth(f, on) * (hf if f in HONOURS else 1.0)
            for i, (p, x) in (cs.field_x(lst, n, st) if cap else cs.field_x_nocap(lst, n, st)).items():
                xs[(f, i)] = x * w
                display.setdefault((f, i), p)
        pooled.append(xs)
    ranks = []
    for xs in pooled:
        sc = {k: v for k, v in xs.items() if k in listed}
        for k in listed - set(sc):
            sc[k] = min(v for kk, v in xs.items() if kk[0] == k[0])
        ranks.append(m.ranks(sc))
    mi = scen.index((0, 10, "members", False, STARTS[0], 1.0, True))
    rr = {k: (min(r[k] for r in ranks), max(r[k] for r in ranks)) for k in listed}
    unweighted = {(r["field"], cs.ident(r["player"])): int(r["rank"]) for r in csv.DictReader(open("results/cross_sport_v2.csv", encoding="utf-8"))}
    rows = []
    for k in sorted(listed, key=lambda k: ranks[mi][k]):
        f = k[0]
        rows.append({"rank": ranks[mi][k], "player": display[k], "field": f, "X_pool": round(pooled[mi][k], 2),
                     "weight": round(w_size(f, "members") * w_breadth(f, True), 3), "w_size": round(w_size(f, "members"), 3), "w_heads": round(w_size(f, "heads"), 3),
                     "w_breadth": round(w_breadth(f, True), 3), "breadth": br.get(f), "size_known": f in part["heads"],
                     "rank_best": rr[k][0], "rank_worst": rr[k][1], "rank_unweighted": unweighted.get(k), "data_basis": "checked" if f in cs.BASIS_CHECKED else "not yet checked"})
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # RULES v1.27 §3j: the same scenarios, ranked within individual and within team fields
    overall = {k: ranks[mi][k] for k in listed}
    for kind, out, keep in (("individual", "results/cross_sport_pool_individual_v1.csv", lambda f: f not in cs.TEAM_FIELDS),
                            ("team", "results/cross_sport_pool_team_v1.csv", lambda f: f in cs.TEAM_FIELDS)):
        sub = {k for k in listed if keep(k[0])}
        kr, scs = [], []
        for xs in pooled:
            sc = {k: v for k, v in xs.items() if k in sub}
            for k in sub - set(sc):
                sc[k] = min(v for kk, v in xs.items() if kk[0] == k[0])
            kr.append(m.ranks(sc)); scs.append(sc)
        order, mv, lvl = mean_order(sub, scs)
        krr = {k: (min(r[k] for r in kr), max(r[k] for r in kr)) for k in sub}
        srows = [{"rank": i + 1, "player": display[k], "field": k[0], "X_mean": round(mv[k], 2), "level_with_above": "yes" if lvl[k] else "", "ahead_of_first": round(sum(d[k] > d[order[0]] for d in scs) / len(scs), 3), "X_pool": round(pooled[mi][k], 2), "rank_middle_setting": kr[mi][k],
                  "rank_best": krr[k][0], "rank_worst": krr[k][1], "top3_in": sum(r[k] <= 3 for r in kr), "top10_in": sum(r[k] <= 10 for r in kr), "scenarios": len(kr), "mean_rank": round(sum(r[k] for r in kr) / len(kr), 2), "median_rank": sorted(r[k] for r in kr)[len(kr) // 2], "rank_joint": overall[k],
                  "data_basis": "checked" if k[0] in cs.BASIS_CHECKED else "not yet checked"} for i, k in enumerate(order)]
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(srows[0]))
            w.writeheader()
            w.writerows(srows)
        print(kind, len({k[0] for k in sub}), "fields:", [(r["rank"], r["player"], r["X_mean"], r["level_with_above"]) for r in srows[:10]])
    king(pooled, listed, display, mi, overall)
    builder(data, fields, w_size, w_breadth, listed)
    print("B_ref", bref, "scenarios", len(scen))
    for f in sorted(fields, key=lambda f: -(w_size(f, "members") * w_breadth(f, True))):
        print(f"  {f:34s} members {w_size(f, 'members'):.3f}  heads {w_size(f, 'heads'):.3f}{'' if f in part['heads'] else ' (gap)'}  breadth {w_breadth(f, True):.3f}")
    for r in rows[:15]:
        print(r["rank"], r["player"], "|", r["field"], r["X_pool"], (r["rank_best"], r["rank_worst"]), "unweighted", r["rank_unweighted"])


def mean_order(keys, per_scen):
    """RULES v1.42: order by the mean over all scenarios; level = the lower one is ahead in at least a third of them."""
    mv = {k: sum(d[k] for d in per_scen) / len(per_scen) for k in keys}
    order = sorted(keys, key=lambda k: (-round(mv[k], 9), str(k)))
    level = {order[0]: False}
    for a, b in zip(order, order[1:]):
        level[b] = sum(d[b] > d[a] for d in per_scen) >= len(per_scen) / 3
    return order, mv, level


def builder(data, fields, w_size, w_breadth, listed):
    """RULES v1.37 §3p: the published numbers the builder recomputes from (main variant of each field)."""
    import json
    F, A = [], []
    for fi, f in enumerate(fields):
        de = next(d for ff, d, _ in cs.FIELDS if ff == f)
        F.append({"f": f, "de": de, "team": f in cs.TEAM_FIELDS, "ws": round(w_size(f, "members"), 4), "wl": round(w_size(f, "heads"), 4), "wb": round(w_breadth(f, True), 4)})
        xs = {}
        for n in (10, 20):   # RULES v1.80: five rivals dropped
            for st in STARTS:
                for i, (p, x) in cs.field_x(data[f][0], n, st).items():
                    xs.setdefault(i, [p, {}])[1][f"{n}{st}"] = round(x, 3)
        for i, (p, d) in xs.items():
            if (f, i) in listed:
                A.append([fi, p, d])
    with open("results/builder_v1.json", "w", encoding="utf-8") as fh:
        json.dump({"fields": F, "athletes": A}, fh, ensure_ascii=False, separators=(",", ":"))


def king(pooled, listed, display, mi, overall):
    """RULES v1.29 §3l: way A (K, K_rest within one's own list, all ranked together) and way D (list leaders side by side)."""
    from statistics import mean, pstdev
    kind = {k: ("team" if k[0] in cs.TEAM_FIELDS else "individual") for k in listed}
    Ks, Krs, shares = [], [], []
    stress, stress_n = {}, [0]
    # RULES v1.58/v1.61: GOAT = (1 - w) K + w Legacy, w 10-25 %, only for Elite and above (top 3 of a field, ties included), in every stress run
    xs0 = {k: sum(p[k] if k in p else min(v for kk, v in p.items() if kk[0] == k[0]) for p in pooled) / len(pooled) for k in listed}
    elite = set()
    for f in {k[0] for k in listed}:
        srt = sorted((k for k in listed if k[0] == f), key=lambda k: -round(xs0[k], 6))
        cut = round(xs0[srt[min(2, len(srt) - 1)]], 6)
        elite |= {k for k in srt if round(xs0[k], 6) >= cut and xs0[k] >= ELITE_MIN_X}   # Model 1.1 step 2 (E): Elite only with a real lead
    leg = {}
    if os.path.exists("results/legacy_v1.csv"):
        for r in csv.DictReader(open("results/legacy_v1.csv", encoding="utf-8")):
            leg[(r["field"], r["player"])] = (float(r["legacy"]), float(r["legacy_raw"]))
    gl = {k: leg[(k[0], display[k])] for k in elite if (k[0], display[k]) in leg}
    WS = (0.10, 0.15, 0.20, 0.25)
    goat1, goat3, goat_sum, goat_n = {}, {}, {}, [0]
    goat_cnt = {}   # RULES v1.80: runs that contain the athlete
    goat1w, goatnw = {}, {}
    lgoat1, lgoat3 = {}, {}   # RULES v1.79: first and top-3 places within each list (individual, team)
    for xs in pooled:
        sc = {}
        for k in listed:
            sc[k] = xs[k] if k in xs else min(v for kk, v in xs.items() if kk[0] == k[0])
        K, Kr = {}, {}
        for kd in ("individual", "team"):
            mem = sorted((k for k in listed if kind[k] == kd), key=lambda k: -sc[k])
            ref = [sc[k] for k in mem]   # RULES v1.55: all ranked athletes of the list, so an added field barely moves the scale
            mu, sd = mean(ref), pstdev(ref)
            for k in mem:
                K[k] = (sc[k] - mu) / sd
                oth = [sc[x] for x in mem if x != k]
                Kr[k] = (sc[k] - mean(oth)) / pstdev(oth)
        Ks.append(K); Krs.append(Kr)
        # RULES v1.56: stress runs, the scenario as computed and again with each field left out; count top-3 places
        for drop in [None] + sorted({k[0] for k in listed}):
            Kd = {}
            for kd in ("individual", "team"):
                mem = [k for k in listed if kind[k] == kd and k[0] != drop]
                ref = [sc[k] for k in mem]
                mu, sd = mean(ref), pstdev(ref)
                for k in mem:
                    Kd[k] = (sc[k] - mu) / sd
            for k in sorted(Kd, key=lambda k: -Kd[k])[:5]:   # v1.56a: top 5
                stress[k] = stress.get(k, 0) + 1
            stress_n[0] += 1
            for w in WS:
                for v in (0, 1):                          # era-corrected Legacy, and uncorrected as stress variant
                    g = {k: (1 - w) * Kd[k] + w * gl[k][v] for k in gl if k in Kd}
                    top = sorted(g, key=lambda k: -g[k])
                    goat1[top[0]] = goat1.get(top[0], 0) + 1
                    goat1w[(w, top[0])] = goat1w.get((w, top[0]), 0) + 1
                    goatnw[w] = goatnw.get(w, 0) + 1
                    for k in top[:3]:
                        goat3[k] = goat3.get(k, 0) + 1
                    for k, x in g.items():
                        goat_sum[k] = goat_sum.get(k, 0) + x
                        goat_cnt[k] = goat_cnt.get(k, 0) + 1
                    for kd in ("individual", "team"):
                        tl = [k for k in top if kind[k] == kd]
                        if tl:
                            lgoat1[tl[0]] = lgoat1.get(tl[0], 0) + 1
                            for k in tl[:3]:
                                lgoat3[k] = lgoat3.get(k, 0) + 1
                    goat_n[0] += 1
        order = sorted(listed, key=lambda k: -K[k])
        shares.append((sum(kind[k] == "team" for k in order[:10]), sum(kind[k] == "team" for k in order[:20])))
    rk = [m.ranks(K) for K in Ks]
    korder, kmean, klvl = mean_order(listed, Ks)
    rr = {k: (min(r[k] for r in rk), max(r[k] for r in rk)) for k in listed}
    rk_rest = m.ranks(Krs[mi])
    rows = [{"rank": i + 1, "player": display[k], "field": k[0], "list": kind[k], "K_mean": round(kmean[k], 3), "level_with_above": "yes" if klvl[k] else "", "ahead_of_first": round(sum(K[k] > K[korder[0]] for K in Ks) / len(Ks), 3), "K": round(Ks[mi][k], 2), "rank_middle_setting": rk[mi][k], "K_rest": round(Krs[mi][k], 2),
             "rank_best": rr[k][0], "rank_worst": rr[k][1], "scenarios_first": sum(r[k] == 1 for r in rk), "top3_in": sum(r[k] <= 3 for r in rk), "top10_in": sum(r[k] <= 10 for r in rk), "scenarios": len(rk), "mean_rank": round(sum(r[k] for r in rk) / len(rk), 2), "median_rank": sorted(r[k] for r in rk)[len(rk) // 2], "mean_K": round(sum(K[k] for K in Ks) / len(Ks), 3), "rank_by_K_rest": rk_rest[k], "rank_joint_archive": overall[k], "top5_stress": round(stress.get(k, 0) / stress_n[0], 3)}
            for i, k in enumerate(korder)]
    grows = sorted(({"player": display[k], "field": k[0], "list": kind[k], "goat_score_mean": round(goat_sum[k] / goat_cnt[k], 3), "goat_first": round(goat1.get(k, 0) / goat_n[0], 3),
                     "goat_top3": round(goat3.get(k, 0) / goat_n[0], 3),
                     "first_in_list": round(lgoat1.get(k, 0) / goat_n[0], 3), "top3_in_list": round(lgoat3.get(k, 0) / goat_n[0], 3),
                     "K_mean": round(kmean[k], 3), "legacy": gl[k][0], "legacy_raw": gl[k][1]} for k in gl),
                   key=lambda r: (-r["goat_score_mean"], -r["goat_first"]))   # RULES v1.64a: list by mean score
    for i, r in enumerate(grows, 1):
        r["rank"] = i
    for kd in ("individual", "team"):   # RULES v1.79: the rank inside each list is the result; the joint rank stays for the archive
        for i, r in enumerate((r for r in grows if r["list"] == kd), 1):
            r["rank_in_list"] = i
    with open("results/goat_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["rank"] + [c for c in grows[0] if c != "rank"]); w.writeheader(); w.writerows(grows)
    with open("results/goat_by_weight_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w_ = csv.writer(fh); w_.writerow(["legacy_weight", "player", "field", "first_share"])
        for wt in WS:
            for k in sorted(gl, key=lambda k: -goat1w.get((wt, k), 0))[:6]:
                w_.writerow([wt, display[k], k[0], round(goat1w.get((wt, k), 0) / goatnw[wt], 3)])
    print("GOAT (v1.58):", [(r["player"], r["goat_first"], r["goat_top3"], r["goat_score_mean"]) for r in grows[:8]], "| runs", goat_n[0],
          "| elite without Legacy:", sorted(display[k] for k in elite if k not in gl))
    with open("results/king_A_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    t10, t20 = shares[mi]
    ok = sum(3 <= a <= 7 and 6 <= b <= 14 for a, b in shares)
    verdict = "passed" if (3 <= t10 <= 7 and 6 <= t20 <= 14 and ok >= 0.8 * len(shares)) else "failed"
    fair = [{"main_top10_team": t10, "main_top20_team": t20, "scenarios_in_band": ok, "scenarios": len(shares), "share_in_band": round(ok / len(shares), 3), "verdict": verdict,
             "top10_below_3": sum(a < 3 for a, _ in shares), "top10_above_7": sum(a > 7 for a, _ in shares), "top20_below_6": sum(b < 6 for _, b in shares), "top20_above_14": sum(b > 14 for _, b in shares)}]
    with open("results/king_A_fairness_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(fair[0])); w.writeheader(); w.writerows(fair)
    D = []
    for kd in ("individual", "team"):
        lst = [r for r in rows if r["list"] == kd]
        lead = max(lst, key=lambda r: r["K"])
        sub = list(csv.DictReader(open(f"results/cross_sport_pool_{kd}_v1.csv", encoding="utf-8")))
        D.append({"list": kd, "leader": sub[0]["player"], "field": sub[0]["field"], "X": sub[0]["X_mean"], "rank_range_in_list": f"{sub[0]['rank_best']}–{sub[0]['rank_worst']}",
                  "second_in_list": sub[1]["player"], "second_X": sub[1]["X_mean"], "lead": round(float(sub[0]["X_mean"]) - float(sub[1]["X_mean"]), 2), "level": "yes" if sub[1]["level_with_above"] else "",
                  "fields_in_list": len({r["field"] for r in sub}),
                  "why_not_ranked": "Not ranked against the other list: in individual sports the measured result belongs to one person, in team sports it is shared; and the lists stand on different numbers of fields (RULES v1.28)."})
    with open("results/king_D_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(D[0])); w.writeheader(); w.writerows(D)
    # RULES v1.31 §3n-5: the ladder
    def group(rs):   # RULES v1.50: the first and everyone ahead of him in at least a third of the scenarios
        return [rs[0]] + [r for r in rs[1:] if float(r["ahead_of_first"]) >= 1 / 3]
    # RULES v1.77 (replaces v1.58b, v1.64 and v1.64b; follows v1.42 and v1.64a): GOAT and the three kings by the mean DL Peak score,
    # i.e. places 1 to 3 of the GOAT list; shares of top-3 and first places are shown beside it as robustness, not used to rank.
    # RULES v1.79: two GOATs, one per list (individual sports, team sports), never ranked against each other; per list GOAT = place 1,
    # Apex = places 1 to 3, Alpha = top ten, all by the mean DL Peak score inside the list (v1.42, v1.77)
    lad = []
    for kd, name in (("individual", "individual sports"), ("team", "team sports")):
        L = [r for r in grows if r["list"] == kd]
        lad.append({"level": "GOAT", "player": L[0]["player"], "where": f"GOAT of {name} (mean score {L[0]['goat_score_mean']}; top 3 of the list in {round(100 * L[0]['top3_in_list'], 1)} % of {goat_n[0]} runs)", "value": L[0]["goat_score_mean"], "measure": "goat_score_mean"})
        lad += [{"level": "Apex", "player": r["player"], "where": f"one of the three kings of {name} (mean score {r['goat_score_mean']}; top 3 of the list in {round(100 * r['top3_in_list'], 1)} % of {goat_n[0]} runs)", "value": r["goat_score_mean"], "measure": "goat_score_mean"} for r in L[:3]]
        lad += [{"level": "Alpha", "player": r["player"], "where": f"top ten of {name} (mean score {r['goat_score_mean']})", "value": r["goat_score_mean"], "measure": "goat_score_mean"} for r in L[:10]]
    print("GOAT / Apex (v1.79):", [(kd, [(r["player"], r["goat_score_mean"], r["top3_in_list"]) for r in grows if r["list"] == kd][:3]) for kd in ("individual", "team")], "| dominance top-5 share:", [(r["player"], r["top5_stress"]) for r in sorted(rows, key=lambda r: -r["top5_stress"])[:4]])
    # v1.47b: same fallback as the lists (an athlete missing from a scenario's field takes the field's lowest value there)
    xs = {k: sum(p[k] if k in p else min(v for kk, v in p.items() if kk[0] == k[0]) for p in pooled) / len(pooled) for k in listed}
    for f in sorted({k[0] for k in listed}):
        srt = sorted((k for k in listed if k[0] == f), key=lambda k: (-round(xs.get(k, -99), 6), display[k]))
        cut = round(xs.get(srt[min(2, len(srt) - 1)], -99), 6)
        best = [k for k in srt if round(xs.get(k, -99), 6) >= cut]   # v1.47a: ties at place 3 are all Elite
        best = [k for k in best if xs.get(k, -99) >= ELITE_MIN_X or round(xs.get(k, -99), 6) == round(xs.get(srt[0], -99), 6)]   # 1.1 (E): place 2-3 need X >= 1.0; the first stays Hunter
        top = round(xs.get(srt[0], -99), 6)
        for k in best:   # v1.69a: ties at place 1 share the Hunter, never decided by name
            lad.append({"level": "Hunter" if round(xs.get(k, -99), 6) == top else "Elite", "player": display[k], "where": f, "value": round(xs.get(k, float("nan")), 2), "measure": "X_mean"})
    with open("results/ladder_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lad[0])); w.writeheader(); w.writerows(lad)
    print("King A:", [(r["rank"], r["player"], r["list"], r["K_mean"], r["level_with_above"], (r["rank_best"], r["rank_worst"])) for r in rows[:12]])
    print("Fairness:", fair[0])
    print("King D:", [(d["list"], d["leader"], d["X"], d["lead"]) for d in D])


if __name__ == "__main__":
    main()
