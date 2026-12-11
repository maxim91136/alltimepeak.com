"""RULES v1.4: recompute F1 run 2 with the efficiency weights, side by side with the main weights. (RULES v1.81: the NBA part is removed with the NBA.com season values.)"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alltimepeak import model as m

def run(path, name_col):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    pop = {r[name_col]: {"D": float(r["D"]), "P": float(r["P"]), "L": float(r["L"]), "T": float(r["T"])} for r in rows}
    ref = set(pop) if "nba" in path else None
    main = m.ranks(m.composite(pop, m.WEIGHTS, ref=ref)); eff = m.ranks(m.composite(pop, m.WEIGHTS_EFFICIENCY, ref=ref))
    return [(n, main[n], eff[n]) for n in sorted(pop, key=lambda n: eff[n])][:10]

out = ["# Efficiency variant (RULES v1.4)", "", "Ranks from the block values in results/f1_v1_3.csv (rounded block values; reference population as in the runs; F1 reference approximated by all scored drivers).", ""]
for title, path, col in [("Formula 1", "results/f1_v1_3.csv", "driver")]:
    out += [f"## {title}", "", "| Efficiency rank | Name | Main rank |", "|---|---|---|"]
    for n, a, b in run(path, col):
        out.append(f"| {b} | {n} | {a} |")
    out.append("")
open("results/efficiency_v1_4.md", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
