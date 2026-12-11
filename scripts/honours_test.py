"""All-Time Peak RULES v1.40: honours fields against performance data in the same sport. Usage: python3 scripts/honours_test.py"""
import csv, os, sys
from statistics import mean
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_sport_run as cs


def counts_nba():
    c = {}
    for l in open("data/raw/nba/wikipedia_mvp.txt", encoding="utf-8"):
        if l.startswith("#") or ";" not in l:
            continue
        y, p = l.strip().split(";", 1)
        if int(y) >= 1973:
            c[p] = c.get(p, 0) + 1
    return c


def counts_hart():
    c, sec = {}, None
    for l in open("data/raw/nhl/wikipedia_awards.txt", encoding="utf-8"):
        l = l.strip()
        if l and ";" not in l:
            sec = l
            continue
        if sec == "HART" and ";" in l:
            p = l.split(";", 1)[1]
            c[p] = c.get(p, 0) + 1
    return c


def counts_bdo():
    c = {}
    for r in csv.DictReader(open("results/football_judgement_v2.csv", encoding="utf-8")):
        for t in r["years"].split():
            y, pl = t.split(":")
            if pl == "1" and 2009 <= int(y) <= 2023:
                c[r["player"]] = c.get(r["player"], 0) + 1
    return c


def x_of(vals):
    fx = cs.field_x(vals, 10, 4)
    return sorted(((p, x) for p, x in fx.values()), key=lambda t: -t[1])


def main():
    rows = []
    for sport, perf, hon in (("Football, men", "football_full_v1", counts_bdo()), ("Basketball", "nba_raptor_v2", counts_nba()), ("Ice hockey, forwards", "nhl_v2", counts_hart())):
        P = x_of(cs.read(perf, "score", None))
        H = x_of([(p, 3 * n) for p, n in hon.items()])
        top_p = {cs.ident(p) for p, _ in P[:10]}
        overlap = sum(cs.ident(p) in top_p for p, _ in H[:10])
        rows.append({"sport": sport, "leader_performance": P[0][0], "X_performance": round(P[0][1], 2), "leader_honours": H[0][0], "X_honours": round(H[0][1], 2),
                     "ratio_leader": round(P[0][1] / H[0][1], 3), "top3_X_performance": round(mean(x for _, x in P[:3]), 2), "top3_X_honours": round(mean(x for _, x in H[:3]), 2),
                     "honours_top10_in_performance_top10": overlap, "honours_winners": len(hon)})
    ratio = mean(r["ratio_leader"] for r in rows)
    verdict = "biased upward: correction" if 1 / ratio > 1.25 else "no correction"
    for r in rows:
        r["mean_ratio"] = round(ratio, 3); r["verdict"] = verdict
    with open("results/honours_test_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
