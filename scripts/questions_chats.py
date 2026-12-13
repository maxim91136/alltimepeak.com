"""AllTimePeak questions, rule Q1.0 point Q3 (RULES.md, section Questions): the most asked questions in AI chats.
Data: WildChat-1M (Allen Institute for AI, ODC-BY), parquet files from huggingface.co/datasets/allenai/WildChat-1M.
The raw files (3.4 GB) are not kept in the repository. Writes results/questions_chats_q1.csv (top 25 per language).
Usage: python3 scripts/questions_chats.py <folder with the parquet files>"""
import csv, glob, os, re, sys
from collections import defaultdict

import pyarrow.parquet as pq

LANGS = {"English": "en", "German": "de"}
QWORDS = {"what", "how", "who", "where", "when", "why", "which", "is", "are", "do", "does", "did", "can", "will", "shall", "have",
          "was", "wie", "wer", "wo", "wann", "warum", "welche", "ist", "bist", "sind", "hast", "hat", "kann", "kannst", "willst", "gibt"}
MAX_WORDS = 12
TOP = 25


def normalise(text):
    t = re.sub(r"\s+", " ", (text or "").strip().lower())
    return t


def is_question(t):
    words = t.split(" ")
    if not t or len(words) > MAX_WORDS:
        return False
    return t.endswith("?") or words[0].strip("¿¡\"'") in QWORDS


def key(t):
    """Same question without trailing punctuation or spaces."""
    return re.sub(r"[\s?!.。？！]+$", "", t)


def main(folder):
    users = {lang: defaultdict(set) for lang in LANGS.values()}
    first = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.parquet"))):
        tab = pq.read_table(path, columns=["conversation", "language", "toxic", "hashed_ip"]).to_pylist()
        for row in tab:
            lang = LANGS.get(row["language"])
            if not lang or row["toxic"]:
                continue
            msg = next((m for m in row["conversation"] if m["role"] == "user"), None)
            if not msg:
                continue
            t = normalise(msg["content"])
            if is_question(t):
                k = key(t)
                if k:
                    users[lang][k].add(row["hashed_ip"])
                    first.setdefault((lang, k), t)
    rows = []
    for lang, d in users.items():
        ranked = sorted(d.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:TOP]
        for i, (k, s) in enumerate(ranked, 1):
            rows.append({"lang": lang, "rank": i, "question": first[(lang, k)], "users": len(s),
                         "questions_total": len(d), "users_total": len(set().union(*d.values()))})
    os.makedirs("results", exist_ok=True)
    with open("results/questions_chats_q1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["rank"] <= 10:
            print(r["lang"], r["rank"], r["users"], r["question"][:80])


if __name__ == "__main__":
    main(sys.argv[1])
