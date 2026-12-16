"""AllTimePeak questions, rule Q1.0 points Q2 and Q4 (RULES.md, section Questions): writes results/questions_books_q1.csv and
results/questions_search_q1.csv (and, Q1.2, results/questions_books_sentences_q12.csv) from the retrieved raw data in data/raw/questions/.

Books: data/raw/questions/ngram_top10_<date>.json holds, per language and epoch, the number of candidate questions the Ngram
Viewer returned for the fixed wildcard queries of Q2 and the top 10 by mean yearly relative frequency (per million n-grams of the
same length, smoothing 0). Retrieved 2026-12-13 through the Ngram Viewer's JSON interface in a browser (books.google.com cannot be
reached from the build container). Search: data/raw/questions/trends_<date>.txt holds the means of the monthly Google Trends values
per query; the hypothesis term is the anchor in every query and the others are scaled to its first query (Q4).
Usage: python3 scripts/questions_books_search.py"""
import csv, json

BOOKS = "data/raw/questions/ngram_top10_q11_2026-12-13.json"   # Q1.1: seven corpora
SENTENCES = "data/raw/questions/ngram_sentences_q12_2026-12-13.json"   # Q1.2: three-word questions, 6 corpora (es = gap)
EPOCHS = ["1800", "1850", "1900", "1950", "2000"]
TRENDS = "data/raw/questions/trends_words_2026-12-13.txt"   # Q1.1; the Q1.0 cross-check file stays for the record
ORIGIN_Q10 = {"en": {"why not": "b", "what happened": "b", "do you understand": "b", "who are you": "c", "how are you": "c", "what can you do": "c"},
          "de": {"warum nicht": "b", "was ist passiert": "b", "was ist das": "b", "kannst du deutsch": "c", "sprichst du deutsch": "c",
                 "hallo wie geht es dir": "c"}}


def marker(q):
    """Q1.1: a single letter or a number before "?" is a page or abbreviation marker, not a question."""
    core = q.replace("¿", "").replace("?", "").strip()
    return len(core) <= 1 or core.isdigit()


def books():
    d = json.load(open(BOOKS, encoding="utf-8"))
    out = []
    for key, (n, top) in d.items():
        lang, epoch = key[:2], key[2:]
        top = [(q, v) for q, v in top if not marker(q)]
        for i, (q, v) in enumerate(top, 1):
            out.append({"lang": lang, "epoch": epoch, "rank": i, "question": q.replace(" ?", "?"), "per_million": v, "candidates": n})
    with open("results/questions_books_q1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


def sentences():
    """Q1.2: the leading three-word questions per epoch (opening word, its five most frequent second words, every third word)."""
    d = json.load(open(SENTENCES, encoding="utf-8"))
    out = []
    for lang, v in d.items():
        for epoch, top in zip(EPOCHS, v["top"], strict=False):
            top = [(q, x) for q, x in top if len(q.replace("?", "").split()) == 3 and not any(t.isdigit() or len(t) == 1 and not t.isalpha()
                                                                                              for t in q.replace("?", "").split())]
            for i, (q, x) in enumerate(top, 1):
                out.append({"lang": lang, "epoch": epoch, "rank": i, "question": q.replace(" ?", "?"), "per_million": x, "candidates": v["n"]})
    with open("results/questions_books_sentences_q12.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


AMBIGUOUS = {("es", "qué"), ("es", "cómo"), ("pt", "o que"), ("pt", "como"), ("fr", "qui"), ("de", "was"), ("de", "wie"), ("de", "wo"), ("ar", "من")}


def search():
    """Q1.1 point web search: question words worldwide, one scale through the anchor "why"."""
    out = []
    for line in open(TRENDS, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        lang, word, mean, yearly = line.rstrip("\n").split("|")
        out.append({"lang": lang, "term": word, "mean": float(mean), "ambiguous": "yes" if (lang, word) in AMBIGUOUS else "no",
                    "yearly": json.dumps([float(v) for v in yearly.split(",")] if yearly else []), "from": "2004", "to": "2026"})
    out.sort(key=lambda r: -r["mean"])
    with open("results/questions_search_q1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


if __name__ == "__main__":
    for r in books():
        if r["rank"] <= 2:
            print(r["lang"], r["epoch"], r["rank"], r["question"], r["per_million"])
    for r in sentences():
        if r["rank"] <= 2:
            print(r["lang"], r["epoch"], r["rank"], r["question"], r["per_million"])
    for r in search():
        print(r["lang"], r["term"], r["mean"], r["ambiguous"])
