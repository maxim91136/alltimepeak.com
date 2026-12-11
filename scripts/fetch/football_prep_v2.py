"""Clean the grid-parser export (Wikipedia season pages, 155 league seasons 1995-96 to 2025-26) into the run format.
- champion: taken from run-1 file (single club) for 1995-2024; 2025-26 = first club of the infobox list
- ESP2010 goals list: empty in the grid export, taken from run-1 file
- removes leaked CSS from multi-club cells, fixes "Last, FirstFirst Last" names (GER2013)
"""
import re, sys
RAW, OLD, OUT = sys.argv[1:4]
CHAMP_2025 = {"EPL2025": "Arsenal", "ESP2025": "Barcelona", "FRA2025": "Paris Saint-Germain", "GER2025": "Bayern Munich", "ITA2025": "Inter Milan"}
old = {}
for l in open(OLD, encoding="utf-8"):
    if l.startswith("#") or not l.strip(): continue
    p = l.rstrip("\n").split("#"); old[p[0]] = p
def fix_name(n):
    if ", " not in n: return n
    rest = n.split(", ", 1)[1]
    for i in range(1, len(rest)):
        if rest[i:].startswith(rest[:i]): return rest[i:]
    return rest
def fix_row(r):
    bits = r.split("/")
    bits[0] = fix_name(bits[0])
    if len(bits) >= 3: bits[1:-1] = [", ".join(x for x in re.split(r" \(\d+\)", "/".join(bits[1:-1])) if x.strip())]
    return "/".join(bits)
out = ["# All-Time Peak football raw v2: top-5 league scorers (+ assists where the page has them), 1995-96 to 2025-26",
       "# Source: English Wikipedia season pages via MediaWiki API (rev ids per line), read 2026-12-04; cleaned by scripts/fetch/football_prep_v2.py",
       "# KEY#rev#champion#G: name/club/goals;...#A: name/club/assists;..."]
for l in open(RAW, encoding="utf-8"):
    if not l.strip(): continue
    k, rev, champ, g, a = l.rstrip("\n").split("#")
    champ = old[k][2] if k in old else CHAMP_2025[k]
    if not g and k in old and old[k][3]: g = old[k][3]
    css = lambda t: re.sub(r"\.mw-parser-output[^{]*\{[^}]*\}", "", t)
    g, a = css(g), css(a)
    g = ";".join(fix_row(r) for r in g.split(";") if r)
    a = ";".join(fix_row(r) for r in a.split(";") if r)
    out.append("#".join([k, rev, champ, g, a]))
open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out) - 3, "lines")
