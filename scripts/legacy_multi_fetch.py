"""Legacy in many languages (RULES v1.80 point 6): for every ranked athlete of an admitted field, find his Wikidata item, count the
Wikipedia language editions with an article (sitelinks), read his year of birth (P569), and count, in each of the ten Wikipedias with the
most active editors, the distinct main-namespace articles that link to his article directly or through a redirect (Special:WhatLinksHere,
links only, uselang=en so the page text is the same everywhere).
Writes data/raw/legacy/multi_<date>.tsv; resumes where it stopped. Usage: python3 scripts/legacy_multi_fetch.py   (network, slow on purpose)"""
import concurrent.futures as cf, html, json, os, re, sys, threading, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
UA = "AllTimePeak-research/1.0 (https://alltimepeak.com)"
DAY = "2026-12-08"
OUT = f"data/raw/legacy/multi_{DAY}.tsv"
# RULES v1.80: the ten Wikipedias with the most active editors on 2026-12-08 (Special:Statistics), with that number
WIKIS = (("en", 249509), ("fr", 34997), ("es", 34899), ("de", 32853), ("it", 23882), ("ja", 22803), ("ru", 16653), ("zh", 12994), ("pl", 8876), ("fa", 8474))
NOT_WP = {"commonswiki", "specieswiki", "metawiki", "mediawikiwiki", "wikidatawiki", "sourceswiki", "wikimaniawiki", "incubatorwiki", "outreachwiki",
          "foundationwiki", "testwiki", "test2wiki", "testwikidatawiki", "wikifunctionswiki", "advisorywiki", "strategywiki"}
LOCK = threading.Lock()
LAST = {}
SPACING = 0.6   # seconds between two requests to the same host


def get(url, tries=8):
    host = urllib.parse.urlsplit(url).netloc
    for k in range(tries):
        with LOCK:
            wait = LAST.get(host, 0) + SPACING - time.time()
            LAST[host] = max(time.time(), LAST.get(host, 0) + SPACING)
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:  # nosec B310  -- fixed https addresses only
                return r.geturl(), r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, None
            time.sleep(15 * (k + 1))
        except Exception:
            time.sleep(10 * (k + 1))
    raise RuntimeError(url[:160])


def qid_of(enwiki_title):
    u, _ = get("https://www.wikidata.org/wiki/Special:ItemByTitle/enwiki/" + urllib.parse.quote(enwiki_title.replace(" ", "_")))
    m = re.search(r"/wiki/(Q\d+)", u or "")
    return m.group(1) if m else None


def entity(q):
    _, t = get(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")
    e = json.loads(t)["entities"]
    return e[next(iter(e))]


def wlh(lang, title):
    arts, redirs, frm = set(), set(), None
    while True:
        q = {"title": "Special:WhatLinksHere/" + title, "namespace": 0, "limit": 5000, "hidetrans": 1, "uselang": "en"}
        if frm:
            q["from"] = frm
        _, h = get(f"https://{lang}.wikipedia.org/w/index.php?" + urllib.parse.urlencode(q))
        if h is None:
            return 0
        body = h.split("mw-whatlinkshere-list", 1)[1] if "mw-whatlinkshere-list" in h else ""
        for seg in body.split("<li>")[1:]:
            m = re.match(r'\s*<bdi[^>]*><a href="[^"]*" (?:class="[^"]*" )?title="([^"]+)"', seg)
            if m:
                (redirs if "redirect page" in seg.split("<ul", 1)[0] else arts).add(html.unescape(m.group(1)))
        m = re.search(r'href="[^"]*?from=(\d+)[^"]*"[^>]*>next 5,000', h)
        if not m:
            return len(arts - redirs - {title})
        frm = m.group(1)


def athletes():
    """(field, player, english article or '', qid or '') for the ranked athletes of admitted fields (RULES v1.78, v1.80)."""
    import cross_sport_run as cs, index_admission as ia
    adm = ia.run(write=False)
    known = {}
    for fn in ("data/raw/legacy/reach_2026-12-06.tsv",):
        for line in open(fn, encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if not line.startswith("#") and len(c) > 3 and c[0] != "field":
                known[(c[0], c[1])] = (c[2], c[3])
    hand = {}
    if os.path.exists("data/raw/legacy/qid_by_hand_2026-12-08.txt"):
        for line in open("data/raw/legacy/qid_by_hand_2026-12-08.txt", encoding="utf-8"):
            if not line.startswith("#") and line.strip():
                f, p, q, _note = line.rstrip("\n").split("|")
                hand[(f, p)] = q
    out = []
    for f, _, vs in cs.FIELDS:
        if not adm[f]:
            continue
        for p, _ in sorted(cs.read(*vs[0]), key=lambda x: -x[1])[:10]:
            a, q = known.get((f, p), ("", ""))
            out.append((f, p, a, hand.get((f, p), q)))
    return out


SUFFIX = {"Gymnastics": ["gymnast"], "Boxing": ["boxer"], "Swimming": ["swimmer"], "Cricket": ["cricketer"], "Karate": ["karateka"],
          "Wrestling": ["wrestler", "sport wrestler"], "Athletics": ["athlete", "runner", "sprinter"], "Judo": ["judoka"], "Weightlifting": ["weightlifter"]}


def human(q):
    e = entity(q)
    return any(c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id") == "Q5" for c in e.get("claims", {}).get("P31", []))


def one(f, p, art, q):
    if not q and art:
        q = qid_of(art)
    if not q and not art:   # new athlete (RULES v1.80): plain name, then the sport's disambiguation, human items only
        for t in [p] + [f"{p} ({s})" for s in SUFFIX.get(f.split(",")[0], [])]:
            c = qid_of(t)
            if c and human(c):
                q = c
                break
    if not q:
        return [f, p, art, "", "", "", "no item"] + [""] * len(WIKIS)
    e = entity(q)
    sl = e.get("sitelinks", {})
    wp = [k for k in sl if k.endswith("wiki") and k not in NOT_WP]
    born = ""
    for c in e.get("claims", {}).get("P569", []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("time", "")
        if v:
            born = v[1:5]
            break
    links = []
    for lang, _ in WIKIS:
        t = sl.get(lang + "wiki", {}).get("title")
        links.append(str(wlh(lang, t)) if t else "0")
    return [f, p, sl.get("enwiki", {}).get("title", ""), e["id"], str(len(wp)), born, "ok"] + links


def main():
    todo = athletes()
    have = set()
    if os.path.exists(OUT):
        have = {tuple(l.split("\t")[:2]) for l in open(OUT, encoding="utf-8") if not l.startswith("#")}
    else:
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write(f"# Legacy in many languages (RULES v1.80), read {DAY}: Wikidata item (CC0) from the English article (Special:ItemByTitle) or by hand "
                     "(data/raw/legacy/qid_by_hand_2026-12-08.txt); editions = Wikipedia sitelinks; born = P569; links_<xx> = distinct main-namespace "
                     "articles linking directly or through a redirect (Special:WhatLinksHere, links only), 0 where the wiki has no article. Wikipedia CC BY-SA 4.0.\n"
                     "# Active editors used as weights: " + " ".join(f"{l}={n}" for l, n in WIKIS) + "\n"
                     "field\tplayer\tarticle\tqid\teditions\tborn\tstatus\t" + "\t".join("links_" + l for l, _ in WIKIS) + "\n")
    todo = [t for t in todo if (t[0], t[1]) not in have]
    print("to fetch", len(todo), flush=True)
    with cf.ThreadPoolExecutor(4) as ex, open(OUT, "a", encoding="utf-8") as fh:
        for row in ex.map(lambda t: one(*t), todo):
            fh.write("\t".join(row) + "\n"); fh.flush()
    print("done", flush=True)


if __name__ == "__main__":
    main()
