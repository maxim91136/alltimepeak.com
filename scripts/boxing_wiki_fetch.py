"""Boxing from English Wikipedia only (RULES v1.80 point 5): the pool = members of the "World <class> boxing champions" categories,
identity = the article, and each boxer's "Professional boxing record" table read anew (headings and one "Main article" hatnote as METRICS v2.21).
Also reads the redirects to every pool article (Special:WhatLinksHere, redirects only), so that opponents linked through a redirect are found.
Writes data/raw/boxing/wiki_2026-12-08/{pool.tsv, redirects.tsv, records.tsv.gz}; resumes where it stopped.
Usage: python3 scripts/boxing_wiki_fetch.py   (network, slow on purpose)"""
import gzip, html, os, re, time, urllib.error, urllib.parse, urllib.request
from bs4 import BeautifulSoup

UA = "AllTimePeak-research/1.0 (https://alltimepeak.com)"
D = "data/raw/boxing/wiki_2026-12-08"
CLASSES = ["heavyweight", "bridgerweight", "cruiserweight", "light-heavyweight", "super-middleweight", "middleweight", "light-middleweight", "welterweight",
           "light-welterweight", "lightweight", "super-featherweight", "featherweight", "super-bantamweight", "bantamweight", "super-flyweight", "flyweight",
           "light-flyweight", "mini-flyweight"]
BAD = re.compile(r"amateur|kickbox|exhibition|mixed martial|mma|bare.?knuckle|muay|lethwei|wrestl", re.I)
GOOD = re.compile(r"boxing record|professional record", re.I)


def get(url, tries=8):
    for k in range(tries):
        time.sleep(0.6)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:  # nosec B310  -- fixed https addresses only
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(20 * (k + 1))
        except Exception:
            time.sleep(10 * (k + 1))
    raise RuntimeError(url[:160])


def page(title, **kw):
    return get("https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": title, **kw}))


def category(cls):
    out, frm = [], None
    while True:
        h = page(f"Category:World {cls} boxing champions", **({"pagefrom": frm} if frm else {}))
        if h is None:
            return out
        s = BeautifulSoup(h, "lxml")
        box = s.find(id="mw-pages")
        if not box:
            return out
        for a in box.select("div.mw-category a[title]"):
            out.append(a["title"])
        nxt = box.find("a", string=re.compile("next page"))
        if not nxt:
            return out
        frm = urllib.parse.parse_qs(urllib.parse.urlsplit(html.unescape(nxt["href"])).query).get("pagefrom", [None])[0]
        if not frm:
            return out


def redirects_to(title):
    h = page("Special:WhatLinksHere/" + title, namespace=0, hidelinks=1, hidetrans=1, limit=5000, uselang="en")
    if not h:
        return []
    s = BeautifulSoup(h, "lxml")
    ul = s.find(id="mw-whatlinkshere-list")
    return [a["title"] for a in ul.select("li > bdi > a[title]")] if ul else []


def record_tables(title, follow=True):
    h = page(title, action="render")
    if not h:
        return [], None
    s = BeautifulSoup(h, "lxml")
    heads = s.find_all(["h2", "h3", "h4"])
    for hd in heads:
        txt = hd.get_text(" ", strip=True)
        if not GOOD.search(txt) or BAD.search(txt):
            continue
        level = int(hd.name[1])
        start = hd.parent if hd.parent and "mw-heading" in " ".join(hd.parent.get("class", [])) else hd
        tables, hat = [], None
        for el in start.find_all_next():
            if el is hd:
                continue
            if el.name in ("h2", "h3", "h4") and int(el.name[1]) <= level:
                break
            if el.name == "table" and "wikitable" in el.get("class", []) and not el.find_parent("table"):
                tables.append(el)
            if el.name == "div" and "hatnote" in " ".join(el.get("class", [])) and hat is None:
                a = el.find("a", title=True)
                if a and re.search(r"main article|see also|further", el.get_text(" ", strip=True), re.I):
                    hat = a["title"]
        if tables:
            return tables, txt
        if hat and follow:
            t2, txt2 = record_tables(hat, follow=False)
            if t2:
                return t2, f"{txt} -> {hat}: {txt2}"
    if follow:   # no record heading: a hatnote that points to the record or to the boxing career (METRICS v2.21: follow once)
        links = [a["title"] for d in s.select("div.hatnote") for a in d.find_all("a", title=True)]
        for t2 in sorted(set(links), key=lambda x: (0 if "record" in x.lower() else 1 if "boxing career" in x.lower() else 2)):
            if "record" in t2.lower() or "boxing career" in t2.lower():
                tb, txt2 = record_tables(t2, follow=False)
                if tb:
                    return tb, f"hatnote -> {t2}: {txt2}"
    return [], None


def rows_of(table):
    trs = table.find_all("tr")
    if not trs:
        return []
    hdr = [c.get_text(" ", strip=True).lower() for c in trs[0].find_all(["th", "td"])]
    def col(*keys):
        for i, h in enumerate(hdr):
            if any(k in h for k in keys):
                return i
        return None
    ix = {"result": col("result", "res"), "opponent": col("opponent"), "type": col("type", "method"), "round": col("round"),
          "date": col("date"), "location": col("location", "venue"), "notes": col("notes")}
    if ix["result"] is None or ix["opponent"] is None or ix["date"] is None:
        return []
    out = []
    for tr in trs[1:]:
        cells = tr.find_all(["td", "th"])
        if len(cells) < len(hdr) - 2:
            continue
        def tx(k, cells=cells):
            i = ix[k]
            if i is None or i >= len(cells):
                return ""
            c = cells[i]
            for x in c.select("span[style*='display:none'], .sortkey, sup"):
                x.decompose()
            return re.sub(r"\s+", " ", c.get_text(" ", strip=True))
        oi = ix["opponent"]
        a = cells[oi].find("a", title=True) if oi < len(cells) else None
        opp_title = a["title"] if a and "redlink" not in (a.get("class") or []) and "(page does not exist)" not in a["title"] else ""
        out.append([tx("result"), opp_title, tx("opponent"), tx("type"), tx("round"), tx("date"), tx("location"), tx("notes")])
    return out


def main():
    os.makedirs(D, exist_ok=True)
    pool_f = f"{D}/pool.tsv"
    if not os.path.exists(pool_f):
        mem = {}
        for c in CLASSES:
            for t in category(c):
                mem.setdefault(t, []).append(c)
            print("category", c, len(mem), flush=True)
        with open(pool_f, "w", encoding="utf-8") as fh:
            fh.write("# Members of the English Wikipedia categories 'World <class> boxing champions' (18 classes), read 2026-12-08 (CC BY-SA 4.0).\narticle\tclasses\n")
            for t in sorted(mem):
                fh.write(f"{t}\t{';'.join(mem[t])}\n")
    pool = [l.split("\t")[0] for l in open(pool_f, encoding="utf-8") if not l.startswith("#") and not l.startswith("article\t")]
    red_f, rec_f = f"{D}/redirects.tsv", f"{D}/records.tsv.gz"
    done = set()
    if os.path.exists(red_f):
        done = {l.split("\t")[0] for l in open(red_f, encoding="utf-8") if not l.startswith("#")}
    else:
        with open(red_f, "w", encoding="utf-8") as fh:
            fh.write("# article\tsource of the record\tredirects to the article ('|'-separated)\n")
    print("pool", len(pool), "to do", len(set(pool) - done), flush=True)
    import concurrent.futures as cf, threading
    lock = threading.Lock()

    def work(t):
        tables, src = record_tables(t)
        rows = [r for tb in tables for r in rows_of(tb)]
        reds = redirects_to(t)
        with lock:
            with gzip.open(rec_f, "at", encoding="utf-8") as g:
                for j, r in enumerate(rows):
                    g.write("\t".join([t, str(j)] + [x.replace("\t", " ") for x in r]) + "\n")
            with open(red_f, "a", encoding="utf-8") as fh:
                fh.write(f"{t}\t{src or 'NO RECORD'}\t{'|'.join(reds)}\n")
        return t, len(rows), src

    with cf.ThreadPoolExecutor(4) as ex:
        for i, (t, n, src) in enumerate(ex.map(work, [t for t in pool if t not in done])):
            if i % 50 == 0:
                print(i, t, n, src, flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
