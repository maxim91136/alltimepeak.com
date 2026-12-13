"""AllTimePeak questions, rule Q1.0 points Q2 and Q4 (RULES.md, section Questions): writes results/questions_books_q1.csv and
results/questions_search_q1.csv from the retrieved raw data in data/raw/questions/.

Books: data/raw/questions/ngram_top10_<date>.json holds, per language and epoch, the number of candidate questions the Ngram
Viewer returned for the fixed wildcard queries of Q2 and the top 10 by mean yearly relative frequency (per million n-grams of the
same length, smoothing 0). Retrieved 2026-12-13 through the Ngram Viewer's JSON interface in a browser (books.google.com cannot be
reached from the build container). Search: data/raw/questions/trends_<date>.txt holds the means of the monthly Google Trends values
per query; the hypothesis term is the anchor in every query and the others are scaled to its first query (Q4).
Usage: python3 scripts/questions_books_search.py"""
import csv, json

BOOKS = "data/raw/questions/ngram_top10_2026-12-13.json"
TRENDS = "data/raw/questions/trends_2026-12-13.txt"
ANCHOR = {"en": "what to eat", "de": "was essen"}
ORIGIN = {"en": {"why not": "b", "what happened": "b", "do you understand": "b", "who are you": "c", "how are you": "c", "what can you do": "c"},
          "de": {"warum nicht": "b", "was ist passiert": "b", "was ist das": "b", "kannst du deutsch": "c", "sprichst du deutsch": "c",
                 "hallo wie geht es dir": "c"}}


def books():
    d = json.load(open(BOOKS, encoding="utf-8"))
    out = []
    for key, (n, top) in d.items():
        lang, epoch = key[:2], key[2:]
        for i, (q, v) in enumerate(top, 1):
            out.append({"lang": lang, "epoch": epoch, "rank": i, "question": q.replace(" ?", "?"), "per_million": v, "candidates": n})
    with open("results/questions_books_q1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


def search():
    q = {}
    for line in open(TRENDS, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        lang, name, *terms = line.strip().split("|")
        q.setdefault(lang, []).append({t.split("=")[0]: float(t.split("=")[1]) for t in terms})
    out = []
    for lang, queries in q.items():
        base = queries[0][ANCHOR[lang]]
        vals = {}
        for qq in queries:
            f = base / qq[ANCHOR[lang]]
            for t, v in qq.items():
                if t != ANCHOR[lang]:
                    vals[t] = v * f
        vals[ANCHOR[lang]] = base
        for t, v in sorted(vals.items(), key=lambda kv: -kv[1]):
            out.append({"lang": lang, "term": t, "mean_interest": round(v, 2), "origin": "h" if t == ANCHOR[lang] else ORIGIN[lang][t],
                        "from": "2004", "to": "2026"})
    with open("results/questions_search_q1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


if __name__ == "__main__":
    for r in books():
        if r["rank"] <= 2:
            print(r["lang"], r["epoch"], r["rank"], r["question"], r["per_million"])
    for r in search():
        print(r["lang"], r["term"], r["mean_interest"], r["origin"])
