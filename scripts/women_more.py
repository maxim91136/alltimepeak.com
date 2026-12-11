"""Women's fields of RULES v1.70: handball women and basketball women (honours), road cycling women (big wins).
Reads the Wikipedia pages in data/raw/women/ (read 2026-12-06) and writes data/raw/honours/<key>.txt (year|honour|player),
counted by honours_run.py, plus data/raw/honours/countries_women.txt (player|flag) for breadth_run.py.
Names: English Wikipedia article titles, redirects followed (data/raw/women/redirects_2026-12-06.json), disambiguation removed.
Usage: python3 scripts/women_more.py"""
import glob, json, os, re
from collections import Counter

D = "data/raw/women/"
LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
CODE = re.compile(r"\{\{(?:[Ff]lagicon|hbwicon|bkw|[Ff]lagu|[Ff]lag)\|([A-Z]{3})|\{\{[Ff]lag(?:athlete|medalist)\|.*?\|([A-Z]{3})\b|\{\{([A-Z]{3})\}\}|nat=([A-Z]{3})")
CANON = json.load(open(D + "redirects_2026-12-06.json", encoding="utf-8"))
SRC, FLAGS = [], {}


def W(title):
    d = json.load(open(D + re.sub(r"[^\w'–-]+", "_", title) + ".json", encoding="utf-8"))["parse"]
    SRC.append(f'"{d["title"]}" rev {d["revid"]}')
    w = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", d["wikitext"], flags=re.S)
    w = re.sub(r"\{\{efn\|[^{}]*\}\}", "", w)   # footnotes name stripped winners (Giro 2001)
    w = re.sub(r"\{\{[Ss]ortname\|([^|}]*)\|([^|}]*)\|dab=([^|}]+)\}\}", lambda m: f"[[{m.group(1)} {m.group(2)} ({m.group(3)})]]", w)
    w = re.sub(r"\{\{[Ss]ortname\|([^|}]*)\|([^|}]*)\|([^|}]+)(?:\|[^}]*)?\}\}", lambda m: f"[[{m.group(3)}]]" if m.group(3) not in ("nolink", "dab") else f"[[{m.group(1)} {m.group(2)}]]", w)
    w = re.sub(r"\{\{[Ss]ortname\|([^|}]*)\|([^|}]*)(?:\|[^}]*)?\}\}", lambda m: f"[[{m.group(1)} {m.group(2)}]]", w)
    return re.sub(r"\{\{[Ii]nterlanguage link\|([^|}]*)[^}]*\}\}", lambda m: f"[[{m.group(1)}]]", w)


def name(target):
    t = CANON.get(target.strip()) or target.strip()
    return re.sub(r"\s*\((?:cyclist|handballer|basketball|basketball player|born \d+)\)", "", t).strip()


def people(cell, row=""):
    """Person links in a cell with their flag: the code right after the link inside a flag template ({{flagathlete|[[X]]|NED}}),
    else the nearest flag icon before it in the cell ({{hbwicon|ROU}} [[X]]), else the first code of the row."""
    out = []
    for m in LINK.finditer(cell):
        t = m.group(1)
        if re.search(r"\d|^(File|Image|Category):|national|team|season|Basketball positions|^(Center|Forward|Guard|Point guard|Shooting guard|Small forward|Power forward) \(basketball\)", t, re.I):
            continue
        inside = re.match(r"\s*\|\s*([A-Z]{3})\b", cell[m.end():])
        before = [c for c in CODE.finditer(cell[:m.start()]) if not c.group(2)]
        c = None if inside else (before[-1] if before else CODE.search(row))
        code = inside.group(1) if inside else (next((g for g in c.groups() if g), "") if c else "")
        n = name(t)
        if code:
            FLAGS.setdefault(n, Counter())[{"NLD": "NED", "ROM": "ROU", "SPA": "ESP"}.get(code, code)] += 1
        out.append(n)
    return out


def tables(txt):
    return re.findall(r"\{\|.*?\n\|\}", txt, flags=re.S)


def rows(tab):
    """Rows as lists of cells; header cells (!) kept, so a year in a row header is read too."""
    out = []
    for chunk in tab.split("\n|-")[1:]:
        cells = []
        for line in chunk.split("\n"):
            if line[:1] in ("|", "!") and not line.startswith("|}"):
                cells += re.split(r"\|\||!!", line[1:])
            elif cells:
                cells[-1] += "\n" + line
        if cells:
            out.append(cells)
    return out


def year(cell):
    m = re.search(r"\b(19[5-9]\d|20[0-2]\d)\b", cell)
    return int(m.group(0)) if m else None


def first_person_rows(tab, y_from=0, y_to=9999):
    out = []
    for r in rows(tab):
        y = year(" ".join(r[:2]))
        if not y or not (y_from <= y <= y_to):
            continue
        ps = [p for c in r for p in people(c, "\n".join(r))]
        if ps:
            out.append((y, ps[0]))
    return out


def past_winners(w, y_from=0, y_to=9999):
    out = []
    for m in re.finditer(r"\{\{Cycling past winner rider\|(.*)", w):
        s = m.group(1)
        y = re.search(r"year=[^|]*?\b(19\d\d|20\d\d)\b", s)
        n = re.search(r"name=\s*\[\[([^\]|]+)", s)
        nat = re.search(r"nat=([A-Z]{3})", s)
        if y and n and y_from <= int(y.group(1)) <= y_to:
            p = name(n.group(1))
            if nat:
                FLAGS.setdefault(p, Counter())[nat.group(1)] += 1
            out.append((int(y.group(1)), p))
    return out


def handball():
    out = []
    w = W("IHF World Women's Handball Championship")
    tab = next(t for t in tables(w) if "Top scorer" in t and "Best player" in t)
    for r in rows(tab):
        y = year(r[0])
        if y and len(r) >= 4:
            out += [(y, "TOP", p) for p in people(r[1])] + [(y, "MVP", p) for p in people(r[3])]
    w = W("European Women's Handball Championship")
    for tab in tables(w):
        kind = "TOP" if "!Goals" in tab[:300] else "MVP" if "!Player" in tab[:300] else None
        if kind:
            out += [(year(r[0]), kind, p) for r in rows(tab) if year(r[0]) and len(r) >= 2 for p in people(r[1])]
    w = W("IHF World Player of the Year")
    w = w[w.index("==Women=="):w.index("==Previous awards==")]
    for tab in tables(w):
        for r in rows(tab):
            ps = people(r[1], "\n".join(r)) if len(r) > 1 else []
            if year(r[0]) and ps:
                out.append((year(r[0]), "WPOY", ps[0]))
    for y in (1976, 1980, 1984, 1988, 1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024):
        w = W(f"Handball at the {y} Summer Olympics – Women's tournament")
        m = re.search(r"Most valuable player\s*\|\|?\s*(.*)", w, re.I)
        if m:
            out += [(y, "MVP", p) for p in people(m.group(1))[:1]]
        i = re.search(r"=+\s*Top (?:goal)?scorers?\s*=+", w, re.I)
        if i:
            tab = tables(w[i.end():])[0]
            rs = [r for r in rows(tab) if any(people(c) for c in r)]
            top = [r for r in rs if re.sub(r"[^0-9]", "", r[0]) == "1"] or rs[:1]
            out += [(y, "TOP", next(p for c in r for p in people(c))) for r in top]
    return "handball_women", out


def basketball():
    out = []
    for title, h in (("WNBA Most Valuable Player", "MVP"), ("WNBA Finals Most Valuable Player", "FMVP"),
                     ("FIBA Women's Basketball World Cup Most Valuable Player", "WCMVP")):
        out += [(y, h, p) for y, p in first_person_rows(tables(W(title))[1])]
    return "basketball_women", out


def cycling():
    out = []
    out += [(y, "W", p) for y, p in first_person_rows(tables(W("UCI Road World Championships – Women's road race"))[0])]
    out += [(y, "G", p) for y, p in first_person_rows(tables(W("Giro d'Italia Women"))[0])]
    out += [(y, "G", p) for y, p in sorted(set(first_person_rows(tables(W("Tour de France Femmes"))[0])))]
    out += [(y, "G", p) for y, p in past_winners(W("La Vuelta Femenina"), 2023)]
    out += [(y, "M", p) for y, p in first_person_rows(next(t for t in tables(W("Tour of Flanders (women's race)")) if "!1st" in t))]
    out += [(y, "M", p) for y, p in first_person_rows(tables(W("Paris–Roubaix Femmes"))[0])]
    out += [(y, "M", p) for y, p in past_winners(W("Liège–Bastogne–Liège Femmes"))]
    out += [(y, "M", p) for y, p in past_winners(W("Milan–San Remo Women"))]
    return "cycling_women", out


if __name__ == "__main__":
    for key, rs in (handball(), basketball(), cycling()):
        rs = sorted(rs)   # no set: one rider can win two Grand Tours, one player two MVPs in a year
        with open(f"data/raw/honours/{key}.txt", "w", encoding="utf-8") as fh:
            fh.write(f"# {key} (RULES v1.70), English Wikipedia (CC BY-SA 4.0), read 2026-12-06. year|honour|player\n")
            fh.writelines(f"{y}|{h}|{p}\n" for y, h, p in rs)
        print(key, len(rs), "rows")
    with open("data/raw/honours/countries_women.txt", "w", encoding="utf-8") as fh:
        fh.write("# Flag beside the athlete in the pages below (RULES v1.70).\n# " + "; ".join(sorted(set(SRC))) + "\n# player|flag\n")
        fh.writelines(f"{p}|{c.most_common(1)[0][0]}\n" for p, c in sorted(FLAGS.items()))
    print("flags", len(FLAGS))
