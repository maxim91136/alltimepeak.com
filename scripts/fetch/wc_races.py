"""World Cup races, race by race, from the English Wikipedia season pages (CC BY-SA 4.0) – model 1.1 step 1 (RULES).

Replaces the browser extraction of 2026-12-05, which counted some wins twice (Odermatt 57 against 54; found by the
plausibility check on 2026-12-08). Reads the calendar tables of every season page (index.php?action=render), one row per
race: sport, gender, season, date, discipline, winners. Tables of team events, relays and mixed events are skipped (their
winners are nations). Cancelled races are skipped. Which race types count is decided in scripts/ski_cycling_run.py, not here.

Usage: python3 scripts/fetch/wc_races.py  ->  data/raw/wintersport/races_<date>.tsv
"""
import concurrent.futures as cf
import datetime
import html
import os
import re
import subprocess
import sys
import time
import urllib.parse

OUT_DIR = "data/raw/wintersport"
SEASONS = {
    "AL": [("1967 Alpine Skiing World Cup", "1966–67")] + [(f"{y}–{str(y + 1)[2:]} FIS Alpine Ski World Cup", f"{y}–{str(y + 1)[2:]}") for y in range(1967, 2026)],
    "XC": [(f"{y}–{str(y + 1)[2:]} FIS Cross-Country World Cup", f"{y}–{str(y + 1)[2:]}") for y in range(1981, 2026)],
    "BI": [(f"{y}–{str(y + 1)[2:]} Biathlon World Cup", f"{y}–{str(y + 1)[2:]}") for y in range(1977, 2026)],
}
SKIP_HEAD = re.compile(r"relay|team|mixed|nations|single mixed", re.I)


def fetch(title):
    url = "https://en.wikipedia.org/w/index.php?title=" + urllib.parse.quote(title.replace(" ", "_")) + "&action=render"
    for attempt in range(4):                          # the server sometimes answers empty under load: try again
        r = subprocess.run(["curl", "-s", "--max-time", "90", url], capture_output=True)
        page = r.stdout.decode("utf-8", "replace")
        if len(page) >= 5000:
            return page
        time.sleep(3 * (attempt + 1))
    return page


def cells(row):
    out = []
    for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S):
        x = re.sub(r"<style.*?</style>", "", x, flags=re.S)
        x = re.sub(r"<sup.*?</sup>", "", x, flags=re.S)
        out.append(html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip())
    return out


def grid(table):
    """The table as a full grid: rowspan and colspan expanded, so every column keeps its header."""
    out, carry = [], {}
    for row in re.findall(r"<tr.*?</tr>", table, re.S):
        cs = re.findall(r"<t([dh])([^>]*)>(.*?)</t[dh]>", row, re.S)
        line, col = [], 0
        def fill(line=line):
            nonlocal col
            while col in carry:
                txt, left = carry[col]
                line.append(txt)
                if left <= 1:
                    del carry[col]
                else:
                    carry[col] = (txt, left - 1)
                col += 1
        for _, attrs, x in cs:
            fill()
            x = re.sub(r"<style.*?</style>", "", x, flags=re.S)
            x = re.sub(r"<sup.*?</sup>", "", x, flags=re.S)
            x = re.sub(r'<img[^>]*?Flag_of[^>]*?alt="([^"]+)"[^>]*>', lambda f: " ⟨" + f.group(1) + "⟩ ", x)   # the winner's flag: his country, from the same row
            x = re.sub(r'<img[^>]*?alt="([^"]+)"[^>]*?Flag_of[^>]*>', lambda f: " ⟨" + f.group(1) + "⟩ ", x)
            txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip()
            rs = int((re.search(r'rowspan="?(\d+)', attrs) or [0, 1])[1])
            csn = int((re.search(r'colspan="?(\d+)', attrs) or [0, 1])[1])
            for _ in range(csn):
                line.append(txt)
                if rs > 1:
                    carry[col] = (txt, rs - 1)
                col += 1
        fill()
        out.append(line)
    return out


def gender_of(heads):
    for h in reversed(heads):
        hl = h.lower()
        if re.search(r"\bwomen|ladies", hl):
            return "W"
        if re.search(r"\bmen\b|men's", hl):
            return "M"
    return None


def races(sport, title, season):
    s = fetch(title)
    if len(s) < 5000:
        return [], f"{title}: page missing or empty"
    heads = [(m.start(), re.sub(r"<[^>]+>", "", m.group(0)).strip()) for m in re.finditer(r"<h[2-4][^>]*>.*?</h[2-4]>", s, re.S)]
    out, seen = [], set()
    for m in re.finditer(r"<table.*?</table>", s, re.S):
        if m.group(0).count("<table") > 1:
            continue                                  # a table with nested tables: not a race calendar
        G = grid(m.group(0))
        hi = next((i for i, r in enumerate(G) if any(c.startswith("Winner") for c in r)), None)
        if hi is None:
            continue
        hdr = G[hi]
        hs = [x for p, x in heads if p < m.start()][-3:]
        if hs and SKIP_HEAD.search(hs[-1]):
            continue
        g = gender_of(hs)
        iw = next(i for i, c in enumerate(hdr) if c.startswith("Winner"))
        idis = next((i for i, c in enumerate(hdr) if re.match(r"(Discipline|Event|Type)", c)), None)
        for c in G[hi + 1:]:
            if len(c) <= iw or c == hdr or any(x.startswith("Winner") for x in c):
                continue
            w = c[iw]
            dis = c[idis] if idis is not None and idis < len(c) else ""
            if not w or w == dis or re.search(r"cancel|cnx|postponed|moved to", w + " " + dis, re.I):
                continue
            if re.search(r"world cup overall", dis, re.I):   # the season's overall title is not a race (Odermatt and Diggins +3 each); tour overall wins stay, the career lists count them
                continue
            if re.search(r"\b1\. ", w):           # a nation with its team members: team event
                continue
            key = (g, tuple(c))
            if key in seen:
                continue
            seen.add(key)
            out.append((sport, g or "?", season, dis, w, " / ".join(c[:3])))
    return out, None


def biathlon_worlds(rows):
    """Biathlon World Championships 1978-1998: their individual races counted for the World Cup, but most season pages of those
    years do not list them (Roetsch 10 against 15, Kirchner 7 against 11). Added where the season page has no race at the host
    town. Gender by the distance (men: 20 km individual, 10 km sprint, 12.5 km pursuit; women: 15/10 km individual, 7.5/5 km
    sprint, 10 km pursuit). Relays and team events are left out (their gold is a nation)."""
    add = []
    for y in range(1978, 1999):
        s = fetch(f"Biathlon World Championships {y}")
        if len(s) < 3000:
            continue
        host = re.search(r"Host city</t[hd]>\s*<td[^>]*>(.*?)</td>", s, re.S)
        host = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", host.group(1)))) if host else ""
        towns = [t.strip().split(" ")[0] for t in re.split(r"[,()]", host) if t.strip() and not re.match(r"(men|women)\b", t.strip(), re.I)]
        season = f"{y - 1}–{str(y)[2:]}"
        heads = [(m.start(), re.sub(r"<[^>]+>", "", m.group(0)).strip()) for m in re.finditer(r"<h[2-4][^>]*>.*?</h[2-4]>", s, re.S)]
        for m in re.finditer(r"<table.*?</table>", s, re.S):
            G = grid(m.group(0))
            if len(G) < 2 or G[0][:2] != ["Medal", "Name"]:
                continue
            ev = ([x for p, x in heads if p < m.start()] or [""])[-1]
            if re.search(r"relay|team", ev, re.I):
                continue
            km = re.search(r"([\d.]+)\s*km", ev)
            kind = "individual" if re.search(r"individual", ev, re.I) else "sprint" if re.search(r"sprint", ev, re.I) else "pursuit" if re.search(r"pursuit", ev, re.I) else None
            if not km or not kind:
                continue
            g = {("individual", "20"): "M", ("sprint", "10"): "M", ("pursuit", "12.5"): "M"}.get((kind, km.group(1)), "W")
            gold = G[1][1]
            if any(r[0] == "BI" and r[1] == g and r[2] == season and any(t and t in r[5] for t in towns) for r in rows):
                continue                              # the season page has this championship's races
            add.append(("BI", g, season, f"{ev} (World Championships {y})", gold, f"World Championships {y} / {host}"))
    return add


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = [(sp, t, se) for sp, L in SEASONS.items() for t, se in L]
    rows, problems = [], []
    with cf.ThreadPoolExecutor(4) as ex:
        for (_sp, t, _se), (rr, pb) in zip(jobs, ex.map(lambda j: races(*j), jobs), strict=False):
            rows += rr
            if pb:
                problems.append(pb)
            if not rr and not pb:
                problems.append(f"{t}: no race table found")
    wch = biathlon_worlds(rows)
    rows += wch
    print("biathlon World Championship races added:", len(wch))
    day = datetime.date.today().isoformat()
    path = f"{OUT_DIR}/races_{day}.tsv"
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# World Cup races from the English Wikipedia season pages (CC BY-SA 4.0), read {day} by scripts/fetch/wc_races.py.\n")
        f.write("# sport (AL alpine, XC cross-country, BI biathlon)\tgender\tseason\tdiscipline as on the page\twinner(s) as on the page\tfirst cells of the row\n")
        for r in rows:
            f.write("\t".join(r) + "\n")
    print(path, len(rows), "races;", len(problems), "problems")
    for p in problems:
        print("  ", p)


if __name__ == "__main__":
    sys.exit(main())
