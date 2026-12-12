"""Olympic individual medals from the English Wikipedia medallist lists (CC BY-SA 4.0), RULES v1.78: replaces the Olympedia-derived
dataset (olympics_galli, licence unclarified, v1.74) for athletics, swimming, artistic gymnastics, wrestling, judo, biathlon, alpine and
cross-country skiing. Output has the same columns as data/raw/open/olympics_galli/results.csv.gz (medal rows only), so the field
scripts only change their input path. athlete_id = the athlete's Wikipedia article title (one person, one id across events).
Usage: python3 scripts/olympics_wikipedia.py <dir with the pages saved as <title>.html via index.php?action=render>
"""
import csv, gzip, os, re, sys, tempfile
from bs4 import BeautifulSoup

PAGES = {   # page title -> (discipline as in the old dataset, type, gender of the page or None)
    "List_of_Olympic_medalists_in_athletics_(men)": ("Athletics", "Summer", "Men"),
    "List_of_Olympic_medalists_in_athletics_(women)": ("Athletics", "Summer", "Women"),
    "List_of_Olympic_medalists_in_swimming_(men)": ("Swimming (Aquatics)", "Summer", "Men"),
    "List_of_Olympic_medalists_in_swimming_(women)": ("Swimming (Aquatics)", "Summer", "Women"),
    "List_of_Olympic_medalists_in_gymnastics_(men)": ("Artistic Gymnastics (Gymnastics)", "Summer", "Men"),
    "List_of_Olympic_medalists_in_gymnastics_(women)": ("Artistic Gymnastics (Gymnastics)", "Summer", "Women"),
    "List_of_Olympic_medalists_in_Greco-Roman_wrestling": ("Wrestling", "Summer", None),
    "List_of_Olympic_medalists_in_freestyle_wrestling": ("Wrestling", "Summer", None),
    "List_of_Olympic_medalists_in_judo": ("Judo", "Summer", None),
    "List_of_Olympic_medalists_in_biathlon": ("Biathlon", "Winter", None),
    "List_of_Olympic_medalists_in_alpine_skiing": ("Alpine Skiing (Skiing)", "Winter", None),
    "List_of_Olympic_medalists_in_cross-country_skiing": ("Cross Country Skiing (Skiing)", "Winter", None),
}
TEAMLIKE = re.compile(r"relay|team|4\s*[×x]|mixed|synchron|trampoline|rhythmic|pursuit team|club swinging|rope climbing|tumbling", re.I)
MEDALS = ["Gold", "Silver", "Bronze"]


def grid(table):
    """The table as rows of cells with rowspan/colspan expanded."""
    rows, carry = [], {}
    for tr in table.find_all("tr"):
        cells = tr.find_all(["td", "th"], recursive=False)
        row, ci, k = [], 0, 0
        while k < len(cells) or ci in carry:
            if ci in carry:
                cell, left = carry[ci]
                row.append(cell)
                if left > 1:
                    carry[ci] = (cell, left - 1)
                else:
                    del carry[ci]
                ci += 1
                continue
            c = cells[k]; k += 1
            for _ in range(int(c.get("colspan", 1) or 1)):
                rs = int(re.sub(r"\D", "", c.get("rowspan", "1") or "1") or 1)
                if rs > 1:
                    carry[ci] = (c, rs - 1)
                row.append(c); ci += 1
        rows.append(row)
    return rows


def people(cell, noc_cell=None):
    """[(article title, shown name, country)] of a medallist cell; two names = a tie (shared medal). Countries from links
    "<country> at the <year> Olympics" / "<country> at the Olympics", in the cell itself or in its own NOC column."""
    def links(c):
        return [a for a in c.find_all("a") if a.get("title") and not a.get("title").startswith(("File:", "Help:"))] if c is not None else []
    cs, ps = [], []
    if noc_cell is not None:   # own NOC column: its text names the countries, in the order of the athletes
        cs = [x.strip() for x in noc_cell.get_text("\n", strip=True).split("\n") if x.strip()]
    for a in links(cell):
        t = a["title"]
        m = re.match(r"(.+?) at the (\d{4} (Summer|Winter) )?Olympics", t)
        if m:
            cs.append(m.group(1))
        elif "Olympics" not in t:
            ps.append((re.sub(r" \(page does not exist\)$", "", t), a.get_text(strip=True)))
    if not ps or len(ps) > 2:
        return []
    if len(cs) < len(ps):
        cs = (cs or [""]) * len(ps)
    return [(p[0], p[1], cs[i]) for i, p in enumerate(ps)]


def main(src):
    out = []
    for title, (disc, typ, page_gender) in PAGES.items():
        html = open(os.path.join(src, title + ".html"), encoding="utf-8").read()
        soup = BeautifulSoup(html, "html.parser")
        for table in soup.find_all("table", class_="wikitable"):
            G = grid(table)
            if not G:
                continue
            head = [c.get_text(" ", strip=True) for c in G[0]]
            if not all(m in " ".join(head) for m in MEDALS):
                continue
            col = {m: next((i for i, h in enumerate(head) if h.startswith(m)), None) for m in MEDALS}
            if None in col.values():
                continue
            sub = [c.get_text(" ", strip=True) for c in G[1]] if len(G) > 1 else []
            split = len(sub) == len(head) and "NOC" in sub and "Athlete" in sub   # athlete and NOC in two columns
            evcol = next((i for i, h in enumerate(head) if h == "Event"), None)
            body = G[2:] if split else G[1:]
            seen = set()
            for r in body:
                if not r:
                    continue
                games = r[0]
                gl = [a.get("title", "") for a in games.find_all("a")] + ([a.get("title", "") for a in r[evcol].find_all("a")] if evcol is not None and evcol < len(r) else [])
                ym = next((re.search(r"(\d{4}) (Summer|Winter) Olympics", t) for t in gl if re.search(r"(\d{4}) (Summer|Winter) Olympics", t)), None)
                if not ym:
                    continue
                year = ym.group(1)
                ev = next((t.split("–", 1)[1].strip() for t in gl if "–" in t), None)
                if not ev:
                    continue
                gender = "Women" if ev.startswith("Women") else "Men" if ev.startswith("Men") else page_gender
                if gender is None or TEAMLIKE.search(ev):
                    continue
                evname = re.sub(r"^(Men's|Women's)\s+", "", ev)
                for m in MEDALS:
                    i = col[m]
                    if i is None or i >= len(r):
                        continue
                    cell = r[i]
                    if id(cell) in seen:
                        continue
                    seen.add(id(cell))
                    noc = r[i + 1] if split and i + 1 < len(r) else None
                    for p in people(cell, noc):
                        out.append({"year": f"{year}.0", "type": typ, "discipline": disc, "event": f"{evname}, {gender} (Olympic)",
                                    "as": p[1], "athlete_id": p[0], "noc": p[2] or "", "team": "", "place": "", "tied": "", "medal": m})
                # a tie row (only a second bronze) has the year cell carried by rowspan: handled by the grid, de-duplicated by cell id
    os.makedirs("data/raw/open/olympics_wikipedia", exist_ok=True)
    uniq = {}
    for r in out:   # the same medal can stand in two tables of a page (by event and by Games)
        uniq.setdefault((r["discipline"], r["event"], r["year"], r["medal"], r["athlete_id"]), r)
    out = list(uniq.values())
    with gzip.open("data/raw/open/olympics_wikipedia/results.csv.gz", "wt", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["year", "type", "discipline", "event", "as", "athlete_id", "noc", "team", "place", "tied", "medal"])
        w.writeheader(); w.writerows(sorted(out, key=lambda r: (r["discipline"], r["event"], r["year"], MEDALS.index(r["medal"]), r["athlete_id"])))
    from collections import Counter
    print(len(out), "medals;", Counter((r["discipline"], r["medal"]) for r in out))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "wpol"))
