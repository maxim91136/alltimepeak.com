"""Impact (RULES v1.72): distinct main-namespace articles linking to the athlete's article directly or through one of its redirects,
read from Wikipedia's "What links here" (links only, no transclusions), for every athlete with an article in data/raw/legacy/reach_*.tsv.
Writes data/raw/legacy/impact_links_2026-12-06.tsv (field, player, article, links, redirects); resumes where it stopped.
Usage: python3 scripts/impact_wlh.py   (network, about one request per athlete)"""
import glob, html, json, os, re, time, urllib.error, urllib.parse, urllib.request

UA = "AllTimePeak-research/1.0 (https://alltimepeak.com)"
OUT = "data/raw/legacy/impact_links_2026-12-06.tsv"


def fetch(q):
    for k in range(8):
        try:
            req = urllib.request.Request("https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode(q), headers={"User-Agent": UA})
            return urllib.request.urlopen(req, timeout=60).read().decode()  # nosec B310  -- fixed https addresses only
        except Exception:
            time.sleep(20 * (k + 1))
    raise RuntimeError(str(q)[:120])


def resolve(title):
    """The article a list name points to: the REST API names the redirect target (e.g. "Korchnoi, Viktor" -> "Viktor Korchnoi")."""
    for k in range(8):
        try:
            req = urllib.request.Request("https://en.wikipedia.org/w/rest.php/v1/page/" + urllib.parse.quote(title.replace(" ", "_"), safe="") + "/bare",
                                         headers={"User-Agent": UA})
            d = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())  # nosec B310  -- fixed https addresses only
            t = d.get("redirect_target")
            return urllib.parse.unquote(t.split("/page/")[1].split("/bare")[0]).replace("_", " ") if t else d["title"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return title
            time.sleep(20 * (k + 1))
        except Exception:
            time.sleep(10)
    raise RuntimeError(title)


def resolve_all(titles):
    """Redirect targets for many titles at once (MediaWiki API, 50 per request); falls back to resolve() for any not answered."""
    out = {}
    titles = sorted(set(titles))
    for i in range(0, len(titles), 50):
        p = urllib.parse.urlencode({"action": "query", "titles": "|".join(titles[i:i + 50]), "redirects": 1, "format": "json", "formatversion": 2}).encode()
        for k in range(8):
            try:
                req = urllib.request.Request("https://en.wikipedia.org/w/api.php", data=p, headers={"User-Agent": UA})
                q = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())["query"]  # nosec B310  -- fixed https addresses only
                break
            except Exception:
                time.sleep(30 * (k + 1))
        else:
            continue
        norm = {x["from"]: x["to"] for x in q.get("normalized", [])}
        red = {x["from"]: x["to"] for x in q.get("redirects", [])}
        for t in titles[i:i + 50]:
            a = norm.get(t, t)
            out[t] = red.get(a, a)
        time.sleep(2)
    return out


def wlh(title):
    arts, redirs, frm = set(), set(), None
    while True:
        q = {"title": "Special:WhatLinksHere/" + title, "namespace": 0, "limit": 5000, "hidetrans": 1}
        if frm:
            q["from"] = frm
        h = fetch(q)
        body = h.split("mw-whatlinkshere-list", 1)[1] if "mw-whatlinkshere-list" in h else ""
        for seg in body.split("<li>")[1:]:
            m = re.match(r'\s*<bdi[^>]*><a href="[^"]*" (?:class="[^"]*" )?title="([^"]+)"', seg)
            if m:
                (redirs if "redirect page" in seg.split("<ul", 1)[0] else arts).add(html.unescape(m.group(1)))
        m = re.search(r'href="[^"]*?from=(\d+)[^"]*"[^>]*>next 5,000', h)
        if not m:
            return arts - redirs - {title}, redirs
        frm = m.group(1)


def main():
    todo = []
    for f in sorted(glob.glob("data/raw/legacy/reach_*.tsv")):
        for line in open(f, encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if not line.startswith("#") and len(c) > 2 and c[2] and c[0] != "field":
                todo.append((c[0], c[1], c[2]))
    have = set()
    if os.path.exists(OUT):
        have = {tuple(l.split("\t")[:2]) for l in open(OUT, encoding="utf-8") if not l.startswith("#")}
    else:
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write("# Impact (RULES v1.72), read 2026-12-06 from Special:WhatLinksHere (namespace 0, links only, redirects followed). Wikipedia CC BY-SA 4.0.\n"
                     "field\tplayer\tarticle\tlinks\tredirects\n")   # article: redirect followed
    R = resolve_all([a for f, p, a in todo if (f, p) not in have])
    with open(OUT, "a", encoding="utf-8") as fh:
        for f, p, a in todo:
            if (f, p) in have:
                continue
            t = R.get(a) or resolve(a)
            arts, redirs = wlh(t)
            fh.write(f"{f}\t{p}\t{t}\t{len(arts)}\t{len(redirs)}\n"); fh.flush()
            have.add((f, p)); time.sleep(0.8)
    print("done", len(have))


if __name__ == "__main__":
    main()
