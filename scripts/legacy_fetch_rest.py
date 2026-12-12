"""Legacy data for the fields of RULES v1.70, same measures as scripts/legacy_fetch_more.py, read through other Wikipedia endpoints
because the MediaWiki API answered 429 for hours: the article's wikitext (index.php?action=raw, redirects followed by hand) for the
categories and the year of birth, the REST API for the language links (editions = 1 + links), and the search page for the number of
articles linking to it (linksto:, the same search index as list=search). Checked on Cristina Neagu: 31 editions, 231 links, as the API gave.
Appends to data/raw/legacy/reach_2026-12-06.tsv and impact_era_2026-12-06.tsv. Usage: python3 scripts/legacy_fetch_rest.py (network)"""
import csv, json, re, sys, os, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legacy_fetch_more import SPORT, NEW, UA


def fetch(url):
    for _i in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:  # nosec B310  -- fixed https addresses only
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(30 if e.code == 429 else 5)
        except Exception:
            time.sleep(5)
    raise RuntimeError(url[:150])


def raw(title):
    return fetch("https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": title, "action": "raw"}))


def page(title):
    w = raw(title)
    for _ in range(2):
        m = re.match(r"\s*#REDIRECT\s*\[\[([^\]|#]+)", w or "", re.I)
        if not m:
            break
        title = m.group(1).strip(); w = raw(title)
    time.sleep(1)
    if not w or re.search(r"\{\{\s*(disambiguation|hndis|dab)\b", w, re.I):
        return None
    cats = re.findall(r"\[\[Category:([^\]|]+)", w)
    born = next((int(m.group(1)) for c in cats for m in [re.match(r"(\d{3,4}) births$", c.strip())] if m), None)
    ll = json.loads(fetch("https://en.wikipedia.org/w/rest.php/v1/page/" + urllib.parse.quote(title.replace(" ", "_"), safe="") + "/links/language") or "[]")
    time.sleep(1)
    return {"title": title, "qid": "", "cats": " ".join(cats).lower(), "born": born, "editions": 1 + len(ll)}


def links(title):
    h = fetch("https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"search": f'linksto:"{title}"', "fulltext": 1, "ns0": 1}))
    time.sleep(1)
    m = re.search(r'data-mw-num-results-total="(\d+)"', h or "")
    return int(m.group(1)) if m else 0


def main():
    have = {tuple(l.split("\t")[:2]) for l in open("data/raw/legacy/reach_2026-12-06.tsv", encoding="utf-8") if not l.startswith("#")}
    todo = [(r["field"], r["player"]) for r in csv.DictReader(open("results/cross_sport_v2.csv", encoding="utf-8"))
            if r["field"] in NEW and (r["field"], r["player"]) not in have]
    note = "# Rows below: fields of RULES v1.70, read 2026-12-06 via wikitext, REST language links and the search page (scripts/legacy_fetch_rest.py); same measures, no Wikidata id.\n"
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
            fr.write("\t".join([f, n, "", "", "none", "", ""]) + "\n"); fr.flush(); print("GAP", f, n, flush=True); continue
        k = links(hit["title"])
        fr.write("\t".join([f, n, hit["title"], hit["qid"], how, str(hit["editions"]), "yes" if hit["born"] else "no"]) + "\n"); fr.flush()
        fi.write("\t".join([f, n, hit["title"], str(hit["born"] or ""), str(k)]) + "\n"); fi.flush()
        print(f, n, "->", hit["title"], hit["editions"], hit["born"], k, flush=True)


if __name__ == "__main__":
    main()
