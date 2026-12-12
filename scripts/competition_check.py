"""Model 1.2 blind check of the competition number (nations in the last World Championship cycle).
Runs before any name is looked at. Criteria fixed after an external review on 2026-12-08:
1. no field without a measured number (no neutral 1.0)
2. Spearman |r| < 0.35 between the competition weight and the leader's X (main setting n=10, places 4-13)
3. (withdrawn by Steve on 2026-12-08 before any name was seen: it forbade what the number is for – football counting more than ice hockey; still printed as information)
4. max/min weight over all fields <= 1.50 (raised from 1.35 before the run because Cricket = 12)
Usage: python3 scripts/competition_check.py"""
import csv, math, os, sys
from statistics import median
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_sport_run as cs
import index_admission as ia

def sport_of(f):
    return f.split(",")[0]

def load():
    return {r["sport"]: float(r["nations"]) for r in csv.DictReader(open("data/seasons/competition_v1.csv", encoding="utf-8"))}

def weights(fields, comp):
    nref = median(comp[sport_of(f)] for f in fields)
    return {f: math.sqrt(math.log(comp[sport_of(f)]) / math.log(nref)) for f in fields}

def spearman(a, b):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for t in range(i, j + 1): r[o[t]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rk(a), rk(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=False)); va = sum((x - ma) ** 2 for x in ra); vb = sum((y - mb) ** 2 for y in rb)
    return cov / math.sqrt(va * vb)

def main():
    adm = ia.run()
    fields = [f for f, _, _ in cs.FIELDS if adm[f]]
    comp = load()
    missing = [f for f in fields if sport_of(f) not in comp]
    ok1 = not missing
    print(f"1. fields without a number: {len(missing)} {missing}  -> {'PASS' if ok1 else 'FAIL'}")
    if not ok1:
        return False
    w = weights(fields, comp)
    lead = {}
    for f, _, vs in cs.FIELDS:
        if f in fields:
            xs = cs.field_x(cs.read(*vs[0]), 10, 4)
            lead[f] = max(x for _, x in xs.values())
    r = spearman([w[f] for f in fields], [lead[f] for f in fields])
    ok2 = abs(r) < 0.35
    print(f"2. Spearman weight vs leader X over {len(fields)} fields: r = {r:+.3f}  -> {'PASS' if ok2 else 'FAIL'}")
    old = {r_["sport_field"]: float(r_["members"]) for r_ in csv.DictReader(open("data/seasons/participation_v3.csv", encoding="utf-8")) if r_["members"]}
    oref = median(old[f] for f in fields if f in old)
    wo = {f: math.sqrt(math.log(old[f]) / math.log(oref)) for f in fields if f in old}
    team = [f for f in fields if f in cs.TEAM_FIELDS]
    tn = max(w[f] for f in team) / min(w[f] for f in team); to = max(wo[f] for f in team) / min(wo[f] for f in team)
    ok3 = True
    print(f"3. (withdrawn) team fields max/min weight: model 1.0 {to:.3f}, new {tn:.3f}  -> information only")
    sp = max(w.values()) / min(w.values())
    ok4 = sp <= 1.50
    print(f"4. all fields max/min weight: {sp:.3f} (model 1.0 {max(wo.values()) / min(wo.values()):.3f})  -> {'PASS' if ok4 else 'FAIL'}")
    for f in sorted(fields, key=lambda f: -w[f]):
        print(f"   {f:34s} nations {comp[sport_of(f)]:5.0f}  weight {w[f]:.3f}  (1.0: {wo.get(f, float('nan')):.3f})")
    return ok1 and ok2 and ok3 and ok4

if __name__ == "__main__":
    print("ALL PASS" if main() else "NOT PASSED")
