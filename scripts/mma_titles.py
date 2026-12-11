"""MMA title fields (RULES v1.53): world-title fights won, from the English Wikipedia champion lists (CC BY-SA 4.0).
Input: data/raw/mma/<page>.json (MediaWiki parse API, wikitext + revid). Output: data/raw/honours/mma_men.txt, mma_women.txt
(year|honour|player, honour U/UI = UFC title win or defence / interim, O/OI = other promotion), data/raw/mma/countries.txt,
results/mma_check_v1.csv (title-fight wins per fighter at other-promotion weight 1 and 0.5).
Usage: python3 scripts/mma_titles.py"""
import csv, json, re

PAGES = {"List_of_UFC_champions": "UFC", "List_of_Pride_champions": "Pride", "List_of_WEC_champions": "WEC",
         "List_of_Strikeforce_champions": "Strikeforce", "List_of_Bellator_MMA_champions": "Bellator",
         "List_of_ONE_Championship_champions": "ONE", "List_of_Dream_champions": "Dream", "Invicta_Fighting_Championships": "Invicta"}
SKIP = re.compile(r"North American|Native American|U\.S\.|BMF|Symbolic|Tournament|Grand Prix|Records?\b|Most |Longest|Multi|Simultaneous|"
                  r"nationality|Current|Last champions|overview|Missed weight|Ultimate Fighter|TUF|See also|References|External|Interim", re.I)
MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
DATE = re.compile(r"\{\{dts\|(\d{4})\|([A-Za-z]+|\d{1,2})\|(\d{1,2})|\b([A-Z][a-z]{2,8})\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})|\b(\d{1,2}) ([A-Z][a-z]{2,8}) (\d{4})|\bin (?:[A-Z][a-z]{2,8} )?(\d{4})\b")
NOBOUT = re.compile(r"promoted|awarded|declared|named |recogni[sz]ed|elevated|upgraded", re.I)
DEF = re.compile(r"(?:''')?\d+\.(?:''')?\s*def\.\s*(.*?)(?:\}\}|<br|\n|$)", re.S)


def year_of(m):
    g = m.groups()
    return int(g[0] or g[5] or g[8] or g[9])


def clean_name(cell):
    cell = re.sub(r"\{\{small\|\(\d\)\}\}|\{\{nowrap\|", "", cell)
    m = re.search(r"\{\{flag(?:icon)?\|([^}|]+)[^}]*\}\}\s*(?:\{\{nowrap\|)?\s*(\[\[([^\]|]+)(?:\|([^\]]+))?\]\]|([A-ZÀ-ÿ][^<{\n|]+))", cell)
    if not m:
        return None, None
    name = (m.group(3) or m.group(5) or "").strip()   # identity = linked article, so display variants (Cristiane Justino / Cris Cyborg) meet
    name = re.sub(r"\s*\((?:fighter|MMA|wrestler|judoka|kickboxer|martial artist)\)", "", name).strip()
    return name, m.group(1).strip()


def parse(page, prom):
    d = json.load(open(f"data/raw/mma/{page}.json", encoding="utf-8"))["parse"]
    w = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", d["wikitext"], flags=re.S)
    out, heads = [], {}
    pos = 0
    for sec in re.split(r"^(==+[^=\n].*?==+)\s*$", w, flags=re.M):
        h = re.match(r"^(==+)\s*(.*?)\s*==+$", sec)
        if h:
            lvl = len(h.group(1)); heads = {k: v for k, v in heads.items() if k < lvl}; heads[lvl] = h.group(2); continue
        chain = " / ".join(heads[k] for k in sorted(heads))
        last = heads[max(heads)] if heads else ""
        if not re.search(r"Champion|Title", last, re.I) or SKIP.search(chain):
            continue
        women = prom == "Invicta" or bool(re.search(r"Women", chain))
        for tab in re.findall(r"\{\|.*?\n\|\}", sec, flags=re.S):
            mode = "mma"
            for row in re.split(r"\n\|-", tab)[1:]:
                first = row.strip().split("\n", 1)[0]
                if "colspan" in first and re.search(r"<big>|bgcolor", first):   # sport separator inside a table (ONE: kickboxing, Muay Thai, grappling)
                    mode = "mma" if re.search(r"Mixed martial arts|\bMMA\b", first, re.I) else "other"
                    continue
                if mode != "mma" or "colspan" in first or "flag" not in row:
                    continue
                cells = re.split(r"\n\s*[|!]", "\n" + row.strip())
                namecell = next((c for c in cells if "flag" in c), "")
                name, cc = clean_name(namecell)
                if not name:
                    continue
                interim = bool(re.search(r"interim", namecell, re.I))
                dm = DATE.search(row[row.find(namecell) + len(namecell):])
                if not dm:
                    continue
                y = year_of(dm)
                code = ("U" if prom == "UFC" else "O") + ("I" if interim else "")
                bare = re.sub(r"\{\{efn\|.*?\}\}", "", namecell)
                if "def." in bare or not NOBOUT.search(bare):   # a reign that began in a bout
                    out.append((y, code, name, cc, prom, women, "win"))
                for dd in DEF.finditer(row):
                    dm2 = DATE.search(dd.group(1))
                    if dm2:
                        out.append((year_of(dm2), code, name, cc, prom, women, "def"))
    return d["title"], d["revid"], out


def main():
    allrows, src = [], []
    for page, prom in PAGES.items():
        try:
            t, rev, rows = parse(page, prom)
        except FileNotFoundError:
            print("missing", page); continue
        src.append(f'"{t}" rev {rev}'); allrows += rows
        print(prom, len(rows), "title-fight wins", sum(r[6] == "def" for r in rows), "defences")
    hdr = ("# MMA title fields (RULES v1.53): world-title fights won, English Wikipedia (CC BY-SA 4.0), read 2026-12-06 via the MediaWiki API:\n# "
           + "; ".join(src) + "\n# U = UFC title win or defence, UI = UFC interim; O = other promotion, OI = other interim. Generated by scripts/mma_titles.py.\n# year|honour|player\n")
    for g, fn in ((False, "mma_men"), (True, "mma_women")):
        rs = sorted((r for r in allrows if r[5] == g), key=lambda r: (r[0], r[2]))
        open(f"data/raw/honours/{fn}.txt", "w", encoding="utf-8").write(hdr + "".join(f"{y}|{c}|{n}\n" for y, c, n, *_ in rs))
    # one code per country: names and variants to the IOC code; England, Scotland, Wales count as Great Britain (individual sport)
    same = {"Brazil": "BRA", "Japan": "JPN", "Netherlands": "NED", "Russia": "RUS", "Slovakia": "SVK", "US": "USA", "ROK": "KOR",
            "MNG": "MGL", "MMR": "MYA", "England": "GBR", "ENG": "GBR", "SCO": "GBR", "Scotland": "GBR", "WAL": "GBR", "Wales": "GBR"}
    cc = {}
    for r in allrows:
        cc.setdefault(r[2], same.get(r[3], r[3]))
    open("data/raw/mma/countries.txt", "w", encoding="utf-8").write("# player|flag code as in the champion lists\n" + "".join(f"{n}|{c}\n" for n, c in sorted(cc.items())))
    chk = {}
    for y, c, n, _, prom, g, _k in allrows:
        if y < 2001:
            continue
        r = chk.setdefault((n, g), {"player": n, "women": g, "ufc": 0.0, "other": 0.0, "promotions": set()})
        v = 0.5 if c.endswith("I") else 1.0
        r["ufc" if c.startswith("U") else "other"] += v; r["promotions"].add(prom)
    rows = []
    for r in chk.values():
        rows.append({**r, "promotions": " ".join(sorted(r["promotions"])), "at_1": r["ufc"] + r["other"], "at_075": r["ufc"] + 0.75 * r["other"], "at_05": r["ufc"] + 0.5 * r["other"]})
    rows.sort(key=lambda r: (r["women"], -r["at_075"], r["player"]))
    with open("results/mma_check_v1.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["player", "women", "ufc", "other", "at_1", "at_075", "at_05", "promotions"]); wr.writeheader(); wr.writerows(rows)


if __name__ == "__main__":
    main()
