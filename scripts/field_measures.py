"""All-Time Peak RULES v1.46: write docs/FIELD_MEASURES.md, the main measure of every field, from the code. Usage: python3 scripts/field_measures.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cross_sport_run as cs

L = ["# Field measures (written by scripts/field_measures.py; do not edit by hand)", "",
     "Main variant first; further variants are scenarios (RULES v1.22). Team fields per RULES v1.27 and later.", "",
     "| Field | List | Main: results file, column | Variants |", "|---|---|---|---|"]
for f, _de, vs in cs.FIELDS:
    fn, col, flt = vs[0]
    var = "; ".join(f"{v[0]}.{v[1]}" + (f" ({v[2]})" if v[2] else "") for v in vs[1:]) or "–"
    L.append(f"| {f} | {'team' if f in cs.TEAM_FIELDS else 'individual'} | results/{fn}.csv, {col}" + (f" (gender {flt})" if flt else "") + f" | {var} |")
open("docs/FIELD_MEASURES.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(len(cs.FIELDS), "fields")
