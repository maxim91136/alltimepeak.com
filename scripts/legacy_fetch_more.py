"""Legacy data for the fields of RULES v1.62 (same measures as v1.57, v1.59, v1.60): English article by name and sport, its language
editions, year of birth and the articles linking to it. Appends to data/raw/legacy/reach_2026-12-06.tsv and impact_era_2026-12-06.tsv.
Usage: python3 scripts/legacy_fetch_more.py   (network, slow on purpose)"""
import csv, json, re, time, urllib.request, urllib.parse

UA = "AllTimePeak-research/1.0 (https://alltimepeak.com)"
SPORT = {"Golf": ("golfers", ["golfer"]), "Darts": ("darts players", ["darts player"]), "Squash": ("squash players", ["squash player"]),
         "Sumo": ("sumo wrestlers", ["sumo wrestler", "sumo"]), "Table tennis": ("table tennis players", ["table tennis"]),
         "Karate": ("karateka", ["karateka"]), "Handball": ("handball players", ["handballer", "handball player"]),
         "Basketball": ("basketball players", ["basketball", "basketball player"]), "Road cycling": ("cyclists", ["cyclist"])}
NEW = {"Golf, men", "Golf, women", "Darts, men", "Darts, women", "Squash, men", "Squash, women", "Sumo", "Table tennis, men", "Table tennis, women",
       "Karate, men", "Karate, women", "Handball, women", "Basketball, women", "Road cycling, women"}   # RULES v1.62, v1.69


def get(params):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2})
    for _i in range(12):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:  # nosec B310  -- fixed https addresses only
                return json.loads(r.read().decode())
        except Exception as e:
            time.sleep(75 if "429" in str(e) else 5)
    raise RuntimeError(url[:150])


def page(title):
    d = get({"action": "query", "titles": title, "redirects": 1, "prop": "pageprops|categories|langlinks", "ppprop": "wikibase_item|disambiguation",
             "cllimit": "max", "clshow": "!hidden", "lllimit": "max"})["query"]["pages"][0]
    time.sleep(1.5)
    if d.get("missing") or "disambiguation" in d.get("pageprops", {}):
        return None
    cats = [c["title"] for c in d.get("categories", [])]
    born = next((int(m.group(1)) for c in cats for m in [re.match(r"Category:(\d{3,4}) births$", c)] if m), None)
    return {"title": d["title"], "qid": d.get("pageprops", {}).get("wikibase_item", ""), "cats": " ".join(cats).lower(), "born": born,
            "editions": 1 + len(d.get("langlinks", []))}


def main():
    have = {tuple(l.split("\t")[:2]) for l in open("data/raw/legacy/reach_2026-12-06.tsv", encoding="utf-8") if not l.startswith("#")}
    todo = [(r["field"], r["player"]) for r in csv.DictReader(open("results/cross_sport_v2.csv", encoding="utf-8"))
            if r["field"] in NEW and (r["field"], r["player"]) not in have]
    note = "# Rows below: fields of RULES v1.62, read 2026-12-06 server-side via the MediaWiki API (scripts/legacy_fetch_more.py); same measures.\n"
    fr = open("data/raw/legacy/reach_2026-12-06.tsv", "a", encoding="utf-8"); fi = open("data/raw/legacy/impact_era_2026-12-06.tsv", "a", encoding="utf-8")
    if todo:
        fr.write(note); fi.write(note)
    for f, n in todo:
        key, sfx = SPORT[f.split(",")[0]]
        hit, how = None, "none"
        for cand, h in [(n, "name")] + [(f"{n} ({s})", "suffix") for s in sfx]:
            p = page(cand)
            if p and key.split()[0] in p["cats"]:
                hit, how = p, h; break
        if not hit:
            fr.write("\t".join([f, n, "", "", "none", "", ""]) + "\n"); fr.flush(); print("GAP", f, n); continue
        links = get({"action": "query", "list": "search", "srnamespace": 0, "srlimit": 1, "srinfo": "totalhits", "srprop": "",
                     "srsearch": f'linksto:"{hit["title"]}"'})["query"]["searchinfo"]["totalhits"]
        time.sleep(1.5)
        fr.write("\t".join([f, n, hit["title"], hit["qid"], how, str(hit["editions"]), "yes" if hit["born"] else "no"]) + "\n"); fr.flush()
        fi.write("\t".join([f, n, hit["title"], str(hit["born"] or ""), str(links)]) + "\n"); fi.flush()
        print(f, n, "->", hit["title"], hit["editions"], hit["born"], links, flush=True)


if __name__ == "__main__":
    main()
