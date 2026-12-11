"""New title fields (RULES v1.62): golf majors, darts and squash world titles, sumo top-division championships, table-tennis world and
Olympic singles. Reads the Wikipedia pages in data/raw/{golf,darts,squash,sumo,tabletennis}/ and writes one honours file per field
(data/raw/honours/<key>.txt, year|honour|player) plus data/raw/honours/countries_more.txt (player|flag), counted by honours_run.py.
Usage: python3 scripts/titles_more.py"""
import glob, json, re, sys, os, unicodedata
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from judo_run import grid, sections

LINK = r"\[\[([^\]|]+)(?:\|([^\]]*))?\]\]"
FLAG = {"United States": "USA", "England": "ENG", "Scotland": "SCO", "Wales": "WAL", "Northern Ireland": "NIR", "Ireland": "IRL",
        "Australia": "AUS", "South Africa": "RSA", "New Zealand": "NZL", "Pakistan": "PAK", "Egypt": "EGY", "Canada": "CAN",
        "Kingdom of Hungary": "HUN", "Hungary": "HUN", "Germany": "GER", "France": "FRA", "Japan": "JPN", "Sweden": "SWE",
        "Netherlands": "NED", "Belgium": "BEL", "Malaysia": "MAS", "China": "CHN", "Czechoslovakia": "TCH", "Austria": "AUT",
        "Romania": "ROU", "Yugoslavia": "YUG", "Korea": "KOR", "South Korea": "KOR", "North Korea": "PRK", "Spain": "ESP",
        "Argentina": "ARG", "Fiji": "FIJ", "Zimbabwe": "ZIM", "India": "IND", "Mexico": "MEX", "Taiwan": "TPE", "Chinese Taipei": "TPE"}
SRC = []


def W(path):
    d = json.load(open(path, encoding="utf-8"))["parse"]
    SRC.append(f'"{d["title"]}" rev {d["revid"]}')
    return re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", d["wikitext"], flags=re.S)


def flag(code):
    code = code.split("|")[0].strip()
    code = {"GBR": "GBR", "ENG": "ENG"}.get(code, code)
    return FLAG.get(code, code if re.fullmatch(r"[A-Z]{3}", code) else code)


def person(target):
    t = re.sub(r"\s*\((?:golfer|darts player|squash player|sportsman|table tennis|table tennis player|wrestler|sumo|sumo wrestler|karateka|born \d+)\)", "", target)
    return t.strip().rstrip(".")


def section(w, *names):
    """Wikitext under the headings whose chain contains all names (case-insensitive)."""
    out = []
    for chain, sec in sections(w):
        c = [x.lower() for x in chain]
        if all(any(x == n.lower() or x.startswith(n.lower() + " ") for x in c) for n in names):
            out.append(sec)
    return "\n".join(out)


def tables(txt):
    return re.findall(r"\{\|.*?\n\|\}", txt, flags=re.S)


def golf(path, key):
    w = W(path); rows = []
    for m in re.finditer(r"\{\{flagicon\|([^}]*)\}\}\s*'*" + LINK + r"'*\s*<small>\(\[\[(\d{4}) ([^|\]]+)\|", w):
        rows.append((int(m.group(4)), "M", person(m.group(2)), flag(m.group(1))))
    return key, rows


def finals(txt, honour, year_from=0, year_to=9999, champ_col=1, bold=False):
    """Champions from finals tables: the year in the first cell, the champion in a later cell."""
    out = []
    for tab in tables(txt):
        for r in grid(tab):
            if not r:
                continue
            y = re.search(r"(1[89]\d\d|20\d\d)", r[0])
            if not y or not (year_from <= int(y.group(1)) <= year_to):
                continue
            cells = r[champ_col:] if not bold else r[1:]
            for c in cells:
                c2 = re.sub(r"\{\{efn\|.*?\}\}", "", c, flags=re.S)
                m = re.search(r"\{\{(?:PDCFlag|WDFFlag|WDFWFlag|BDOFlag)\|([^|}]+)", c2)
                if m:
                    out.append((int(y.group(1)), honour, person(m.group(1)), None)); break
                pat = r"\{\{flagicon\|([^}]*)\}\}\s*'''\s*" + LINK if bold else r"\{\{flagicon\|([^}]*)\}\}\s*'*" + LINK
                m = re.search(pat, c2)
                if m:
                    out.append((int(y.group(1)), honour, person(m.group(2)), flag(m.group(1)))); break
                if not bold:
                    break
    return out


def darts():
    p = W("data/raw/darts/PDC_World_Darts_Championship.json")
    b = W("data/raw/darts/BDO_World_Darts_Championship.json")
    d = W("data/raw/darts/WDF_World_Darts_Championship.json")
    men = finals(section(p, "List of finals"), "P")
    bm = section(b, "Final results")
    men += [(y, "B" if y <= 1993 else "S", n, c) for y, _, n, c in finals(bm, "B")]
    men += [(y, "S", n, c) for y, _, n, c in finals(section(d, "Tournament finals", "Open"), "S")]
    women = finals(section(b, "Women's Championship"), "W")
    women = [r for r in women if not any(r[0] == q[0] for q in women if q is not r and False)]
    women += finals(section(d, "Tournament finals", "Women's"), "W")
    return [("darts_men", men), ("darts_women", women)]


def squash():
    wc = W("data/raw/squash/World_Squash_Championships.json")
    bo = W("data/raw/squash/British_Open_Squash_Championships.json")
    out = []
    for g, key in (("Men", "squash_men"), ("Women", "squash_women")):
        rows = finals(section(wc, "Editions", g), "W", bold=True)
        rows += finals(section(bo, f"{g}'s championship"), "B", year_from=1976, bold=True)
        out.append((key, rows))
    return out


def sumo():
    w = W("data/raw/sumo/List_of_sumo_top_division_champions.json"); rows = []
    for sec in (section(w, "1958 to present"), section(w, "1909 to 1957")):
        for tab in tables(sec):
            for r in grid(tab):
                if not r:
                    continue
                y = re.search(r"(19\d\d|20\d\d)", r[0])
                if not y:
                    continue
                for c in r[1:]:
                    if "{{n/a" in c:
                        continue
                    m = re.search(LINK, c)
                    if m and not re.match(r"\d{4} in sumo", m.group(1)):
                        rows.append((int(y.group(1)), "Y", person(m.group(1)), None))
    return "sumo_men", rows


def table_tennis():
    wc = W("data/raw/tabletennis/List_of_World_Table_Tennis_Championships_medalists.json")
    og = W("data/raw/tabletennis/List_of_Olympic_medalists_in_table_tennis.json")
    out = []
    for g, key in (("Men's singles", "tt_men"), ("Women's singles", "tt_women")):
        rows = []
        for tab in tables(section(wc, g)):
            for r in grid(tab):
                if len(r) < 3:
                    continue
                y = re.search(r"\[\[(\d{4}) World Table Tennis", r[0])
                if not y:
                    continue
                for m in re.finditer(r"\{\{flagicon\|([^}]*)\}\}\s*'*" + LINK, r[2]):
                    t = (int(y.group(1)), "W", person(m.group(2)), flag(m.group(1)))
                    if t not in rows:          # the gold cell is carried down over the two bronze rows
                        rows.append(t)
        for blk in re.split(r"\n\|-", section(og, g)):
            y = re.search(r"\[\[Table tennis at the (\d{4}) Summer Olympics", blk)
            m = re.search(r"\{\{flagIOCmedalist\s*\|" + LINK + r"\|([A-Z]{3})", blk)
            if y and m:
                rows.append((int(y.group(1)), "O", person(m.group(1)), m.group(3)))
        out.append((key, rows))
    return out


def karate():
    """RULES v1.69: individual world titles (kata and kumite, open included) per edition page, and Olympic gold 2020."""
    out, seen = {"Men": [], "Women": []}, set()
    for path in sorted(glob.glob("data/raw/karate/[12][09][0-9][0-9]_World_Karate_Championships.json")):
        y = int(os.path.basename(path)[:4])
        w = W(path)
        for g in ("Men", "Women"):
            for tab in tables(section(w, g)):
                for r in grid(tab):
                    if len(r) < 2 or re.search(r"[Tt]eam", r[0]) or not re.search(r"[Kk]ata|[Kk]umite|kg|[Oo]pen|[Hh]eavy|[Ll]ight|[Mm]iddle|[Ww]elter", r[0]):
                        continue
                    m = re.search(r"\{\{flag(?:medalist|athlete|IOCmedalist)\|" + LINK + r"\|([A-Z]{3})", r[1])
                    if m and (y, g, r[0]) not in seen:     # the gold cell is carried down over the second bronze row
                        seen.add((y, g, r[0]))
                        out[g].append((y, "W", person(m.group(1)), m.group(3)))
    og = W("data/raw/karate/List_of_Olympic_medalists_in_karate.json")
    for chain, sec in sections(og):
        g = "Men" if any(c.startswith("Men") for c in chain) else "Women" if any(c.startswith("Women") for c in chain) else None
        if not g:
            continue
        for tab in tables(sec):
            for r in grid(tab):
                if len(r) < 2:
                    continue
                m = re.search(r"\{\{flagIOCmedalist\s*\|" + LINK + r"\|([A-Z]{3})\|(\d{4}) Summer", r[1])
                if m and ("O", g, r[0]) not in seen:
                    seen.add(("O", g, r[0]))
                    out[g].append((int(m.group(4)), "O", person(m.group(1)), m.group(3)))
    return [("karate_men", out["Men"]), ("karate_women", out["Women"])]


def main():
    fields = [golf(glob.glob("data/raw/golf/Chronological_list_of_men*")[0], "golf_men"),
              golf("data/raw/golf/Women's_major_golf_championships.json", "golf_women"), *darts(), *squash(), sumo(), *table_tennis(), *karate()]
    countries = {}
    for key, rows in fields:
        # one athlete, one name: spellings that differ only by diacritics (Hakuho Sho / Hakuhō Shō) are merged, the commoner kept
        plain = lambda n: unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
        forms = {}
        for _, _, n, _ in rows:
            forms.setdefault(plain(n), Counter())[n] += 1
        rows = sorted((y, h, forms[plain(n)].most_common(1)[0][0], c) for y, h, n, c in rows)
        with open(f"data/raw/honours/{key}.txt", "w", encoding="utf-8") as fh:
            fh.write(f"# {key} (RULES v1.62), English Wikipedia (CC BY-SA 4.0), read 2026-12-06 via the MediaWiki API. Generated by scripts/titles_more.py.\n# year|honour|player\n")
            for y, h, n, c in rows:
                fh.write(f"{y}|{h}|{n}\n")
                if c:
                    countries.setdefault(n, Counter())[c] += 1
        cnt = Counter(n for _, _, n, _ in rows)
        print(key, len(rows), "titles,", f"{min(r[0] for r in rows)}–{max(r[0] for r in rows)}", "| most:", cnt.most_common(6))
    with open("data/raw/honours/countries_more.txt", "w", encoding="utf-8") as fh:
        fh.write("# Flag beside the champion in the tables of the pages below (RULES v1.62); PDC and sumo tables carry no flag (a gap).\n# "
                 + "; ".join(sorted(set(SRC))) + "\n# player|flag\n")
        for n in sorted(countries):
            fh.write(f"{n}|{countries[n].most_common(1)[0][0]}\n")


if __name__ == "__main__":
    main()
