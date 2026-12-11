"""Model 1.1 step 1 (RULES): blind acceptance check of the X scale. Prints no names, only distributions.

Compares model 1.0 (scale = SD of places 1..n) with the rule max(SD 1..n, SD 1..23) on the leader of each admitted field
(main variant, n = 10, c = 3) against the four criteria a-d fixed in RULES before computing.
"""
import csv
import sys
from statistics import mean, median, pstdev

from scipy.stats import mannwhitneyu, spearmanr

sys.path.insert(0, "scripts")
import cross_sport_run as cs   # noqa: E402

SEASON = {"score"}
COUNT = {"titles", "points", "wins", "adj_wins", "big_wins", "gold"}


def lead_x(s, n, c, rule):
    mu = mean(s[c - 1:c - 1 + n])
    sd = pstdev(s[:n])
    if rule == "1.1" and len(s) >= 23:
        sd = max(sd, pstdev(s[:23]))
    return (s[0] - mu) / sd if sd else 0.0


def main():
    adm = {r["field"] for r in csv.DictReader(open("results/index_admission_v1.csv", encoding="utf-8")) if r["admitted"] == "yes"}
    rows = []
    for f, _, vs in cs.FIELDS:
        if f not in adm:
            continue
        s = sorted((v for _, v in cs.read(*vs[0])), reverse=True)
        t = s[1:23]
        m_, sd_ = mean(t), pstdev(t)
        skew = mean(((x - m_) / sd_) ** 3 for x in t) if sd_ else 0.0
        ties = 1 - len(set(t)) / len(t)
        kind = "season" if vs[0][1] in SEASON else "count" if vs[0][1] in COUNT else "ratio"
        rows.append({"kind": kind, "ties": ties, "skew": skew, "1.0": lead_x(s, 10, 3, "1.0"), "1.1": lead_x(s, 10, 3, "1.1")})
    print(f"fields {len(rows)}: season {sum(r['kind'] == 'season' for r in rows)}, count {sum(r['kind'] == 'count' for r in rows)}, ratio {sum(r['kind'] == 'ratio' for r in rows)}")
    verdict = {}
    for rule in ("1.0", "1.1"):
        se = [r[rule] for r in rows if r["kind"] == "season"]
        co = [r[rule] for r in rows if r["kind"] == "count"]
        x = [r[rule] for r in rows]
        a_diff = abs(median(se) - median(co)); a_p = mannwhitneyu(se, co).pvalue
        b = spearmanr([r["ties"] for r in rows], x).statistic
        c = spearmanr([r["skew"] for r in rows], x).statistic
        d_max, d_rng = max(x), max(x) - min(x)
        verdict[rule] = (a_diff, a_p, b, c, d_max, d_rng)
        print(f"{rule}: a) median season {median(se):.2f} count {median(co):.2f} diff {a_diff:.2f} p {a_p:.3f} | b) r ties {b:+.2f} | c) r skew {c:+.2f} | d) max {d_max:.2f} range {d_rng:.2f}")
    a_diff, a_p, b, c, d_max, d_rng = verdict["1.1"]
    ok = {"a": a_diff <= 0.25 and a_p > 0.10, "b": abs(b) < 0.25, "c": abs(c) < 0.25, "d": d_max < 4.0 and d_rng < verdict["1.0"][5]}
    print("criteria 1.1:", ok, "->", "PASS" if all(ok.values()) else "FAIL")


if __name__ == "__main__":
    main()
