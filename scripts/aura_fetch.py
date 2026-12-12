"""Legacy, block Aura = reach (RULES v1.57, renamed v1.58a): match every ranked athlete to his English Wikipedia article and count the Wikipedia
language editions with an article on him (Wikidata sitelinks of the group "wikipedia").
Writes data/raw/legacy/reach_<date>.tsv. Usage: python3 scripts/aura_fetch.py   (network, slow on purpose)"""
import csv, json, os, tempfile, time, datetime, urllib.request, urllib.parse

UA = "AllTimePeak-research/1.0 (https://alltimepeak.com)"
SUFFIX = {"Football": ["footballer"], "Football, women": ["footballer"], "Boxing": ["boxer"], "Tennis": ["tennis"], "Cricket": ["cricketer"],
          "Baseball": ["baseball"], "Wrestling": ["wrestler", "sport wrestler"], "Alpine skiing": ["skier", "alpine skier"],
          "Cross-country skiing": ["skier", "cross-country skier"], "Biathlon": ["biathlete"], "Road cycling": ["cyclist"], "Chess": ["chess player"],
          "Handball": ["handballer", "handball"], "Field hockey": ["field hockey"], "Rugby union": ["rugby union", "rugby player"],
          "Ice hockey": ["ice hockey"], "Basketball": ["basketball"], "American football": ["American football"], "Formula 1": ["racing driver"],
          "Athletics": ["athlete", "sprinter", "runner"], "Swimming": ["swimmer"], "Gymnastics": ["gymnast"], "MMA": ["fighter"], "Judo": ["judoka"], "Weightlifting": ["weightlifter"]}


def get(url, tries=6):
    for _i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:  # nosec B310  -- fixed https addresses only
                return json.loads(r.read().decode())
        except Exception as e:
            if "429" in str(e) or "Too Many" in str(e):
                time.sleep(90); continue
            time.sleep(10)
    raise RuntimeError("failed: " + url[:120])


def pageprops(titles):
    out = {}
    for i in range(0, len(titles), 50):
        q = urllib.parse.urlencode({"action": "query", "titles": "|".join(titles[i:i + 50]), "prop": "pageprops", "ppprop": "wikibase_item|disambiguation",
                                    "redirects": 1, "format": "json", "formatversion": 2})
        d = get("https://en.wikipedia.org/w/api.php?" + q)["query"]
        norm = {x["from"]: x["to"] for x in d.get("normalized", [])}
        red = {x["from"]: x["to"] for x in d.get("redirects", [])}
        pages = {p["title"]: p for p in d["pages"]}
        for t in titles[i:i + 50]:
            t2 = red.get(norm.get(t, t), norm.get(t, t))
            p = pages.get(t2, {})
            if p and not p.get("missing"):
                out[t] = (p["title"], p.get("pageprops", {}).get("wikibase_item"), "disambiguation" in p.get("pageprops", {}))
        time.sleep(3)
    return out


def langcount(titles):
    """English article + its interlanguage links (RULES v1.57), via prop=langlinks with continuation."""
    n = {t: 0 for t in titles}
    for i in range(0, len(titles), 20):
        base = {"action": "query", "titles": "|".join(titles[i:i + 20]), "prop": "langlinks", "lllimit": "max", "format": "json", "formatversion": 2}
        cont = {}
        while True:
            d = get("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**base, **cont}))
            for p in d["query"]["pages"]:
                if p["title"] in n:
                    n[p["title"]] += len(p.get("langlinks", []))
            time.sleep(2)
            if "continue" not in d:
                break
            cont = d["continue"]
    return {t: v + 1 for t, v in n.items()}


def sport(field):
    return next(s for s in sorted(SUFFIX, key=len, reverse=True) if field.startswith(s))


def main():
    ath = []
    for f in ("individual", "team"):
        for r in csv.DictReader(open(f"results/cross_sport_pool_{f}_v1.csv", encoding="utf-8")):
            ath.append((r["field"], r["player"]))
    first = pageprops(sorted({n for _, n in ath}))
    match, need = {}, []
    for f, n in ath:
        hit = first.get(n)
        if hit and hit[1] and not hit[2]:
            match[(f, n)] = (hit[0], hit[1], "name")
        else:
            need.append((f, n))
    cands = sorted({f"{n} ({s})" for f, n in need for s in SUFFIX[sport(f)]})
    second = pageprops(cands) if cands else {}
    for f, n in need:
        for s in SUFFIX[sport(f)]:
            hit = second.get(f"{n} ({s})")
            if hit and hit[1] and not hit[2]:
                match[(f, n)] = (hit[0], hit[1], f"suffix ({s})"); break
    json.dump({f"{f}|{n}": m for (f, n), m in match.items()}, open(os.path.join(tempfile.gettempdir(), "aura_match.json"), "w"))   # cache of the slow step
    titles = sorted({m[0] for m in match.values()})
    counts = langcount(titles)
    day = datetime.date.today().isoformat()
    with open(f"data/raw/legacy/reach_{day}.tsv", "w", encoding="utf-8") as fh:
        fh.write(f"# Reach (RULES v1.57): Wikipedia language editions per athlete, read {day}. Match via the English Wikipedia API (redirects followed),\n"
                 "# count = 1 + interlanguage links of the English article (prop=langlinks). match = name | suffix (...) | none. Wikipedia CC BY-SA 4.0, Wikidata CC0.\n"
                 "field\tplayer\tarticle\tqid\tmatch\teditions\thuman\n")
        for f, n in ath:
            m = match.get((f, n))
            c = counts.get(m[0]) if m else None
            fh.write(f"{f}\t{n}\t{m[0] if m else ''}\t{m[1] if m else ''}\t{m[2] if m else 'none'}\t{c if c else ''}\tyes\n")
    print("athletes", len(ath), "matched", len(match), "by suffix", sum(m[2] != "name" for m in match.values()))


if __name__ == "__main__":
    main()
