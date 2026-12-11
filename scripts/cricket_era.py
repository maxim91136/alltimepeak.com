"""Runs per dismissal of all Test batsmen per year (RULES v1.71), the baseline of the era-adjusted cricket average.
Reads the "List of <country> Test cricketers" pages in data/raw/cricket/era/ (all 12 Test nations): per player career years, runs and
batting average; dismissals = runs / average; both spread evenly over the career years. Writes data/seasons/cricket_rpd_v1.csv
(year, runs, dismissals, players) and data/seasons/cricket_players_v1.csv (the parsed rows, for checking).
Usage: python3 scripts/cricket_era.py"""
import csv, glob, json, re
from collections import Counter

LAST = 2026


def clean(c):
    c = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", c, flags=re.S)
    c = re.sub(r"\{\{sortname\|([^|}]*)\|([^|}]*)[^}]*\}\}", r"\1 \2", c)
    c = re.sub(r"\{\{sort\|[^|}]*\|([^}]*)\}\}", lambda m: m.group(1).split("|")[0], c)
    c = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", c)
    c = re.sub(r"\{\{(?:nts|ntsh|n/a|nowrap)\|?([^}]*)\}\}", r"\1", c, flags=re.I)
    c = re.sub(r'^\s*(?:scope="?row"?|style="[^"]*"|align=\w+|data-sort-value="[^"]*")\s*\|', "", c.strip())
    return c.replace(",", "").replace("'''", "").replace("''", "").strip()


def players(w):
    """Rows of the player tables: (first year, last year, runs, average or None)."""
    out = []
    for chunk in re.split(r"\n\|-[^\n]*", w):
        cells = []
        for line in chunk.split("\n"):
            if line[:1] in "|!" and not line.startswith(("|}", "{|", "|+")):
                cells += re.split(r"\|\||!!", line[1:])
        cells = [clean(c) for c in cells]
        ci = next((i for i, c in enumerate(cells) if re.fullmatch(r"(18|19|20)\d\d(\s*[–—-]\s*((18|19|20)\d\d|present)?)?", c)), None)
        if ci is None:
            continue
        y = re.findall(r"(?:18|19|20)\d\d", cells[ci])
        a = int(y[0]); b = int(y[-1]) if len(y) > 1 or not re.search(r"[–—-]", cells[ci]) else LAST
        j = ci + 1
        if len(y) == 1 and j < len(cells) and re.fullmatch(r"(18|19|20)\d\d", cells[j]) and int(cells[j]) >= a:   # England: from | to
            b = int(cells[j]); j += 1
        ai = next((i for i in range(j, len(cells)) if re.fullmatch(r"\d+\.\d\d", cells[i])), None)
        ints = [int(re.sub(r"\D", "", c)) for c in cells[j:ai if ai else len(cells)] if re.fullmatch(r"\d+\*?", c)]
        if ints and 1877 <= a <= b <= LAST:
            name = next((c for c in reversed(cells[:ci]) if re.search(r"[A-Za-z]", c)), "")
            out.append((a, b, max(ints), float(cells[ai]) if ai else None, re.sub(r"\s*\(.*?\)|\*|†|‡|&nbsp;|\{\{[^}]*\}\}", " ", name).strip(), ints[0]))
    return out


def main():
    rows, src = [], []
    for f in sorted(glob.glob("data/raw/cricket/era/*.json")):
        d = json.load(open(f, encoding="utf-8"))["parse"]
        src.append(f'"{d["title"]}" rev {d["revid"]}')
        c = d["title"].replace("List of ", "").replace(" Test cricketers", "")
        rows += [p + (c,) for p in players(d["wikitext"])]
    R, O, N = Counter(), Counter(), Counter()
    for a, b, r, avg, *_ in rows:
        if not avg:
            continue
        n = b - a + 1
        for y in range(a, b + 1):
            R[y] += r / n; O[y] += r / avg / n; N[y] += 1
    with open("data/seasons/cricket_rpd_v1.csv", "w", newline="", encoding="utf-8") as fh:
        fh.write("# Runs per dismissal of all Test batsmen per year (RULES v1.71), from " + "; ".join(src) + ". Wikipedia CC BY-SA 4.0.\n")
        w = csv.writer(fh); w.writerow(["year", "runs", "dismissals", "players"])
        for y in sorted(R):
            w.writerow([y, round(R[y], 1), round(O[y], 2), N[y]])
    with open("data/seasons/cricket_players_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["first", "last", "runs", "average", "player", "tests", "country"]); w.writerows(sorted(rows, key=lambda r: (r[0], r[1], r[2])))
    print(len(rows), "players,", round(sum(r[2] for r in rows)), "runs; all years", round(sum(R.values()) / sum(O.values()), 2), "runs per dismissal")


if __name__ == "__main__":
    main()
