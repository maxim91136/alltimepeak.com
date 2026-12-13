"""AllTimePeak questions, rules Q1.0 point Q3 and Q1.1 (RULES.md, section Questions): the most asked questions in AI chats.
Data: WildChat-1M (Allen Institute for AI, ODC-BY), parquet files from huggingface.co/datasets/allenai/WildChat-1M.
The raw files (3.4 GB) are not kept in the repository. Writes results/questions_chats_q1.csv (top 25 per language).
Usage: python3 scripts/questions_chats.py <folder with the parquet files>"""
import csv, glob, os, re, sys
from collections import defaultdict

import pyarrow.parquet as pq

MAX_WORDS = 12
MAX_CHARS = 40          # languages written without spaces (Q1.1)
NOSPACE = {"Chinese", "Japanese", "Korean", "Thai"}
QMARKS = ("?", "？", "؟")
MIN_USERS = 30          # threshold: the leading question needs at least this many distinct users (Q1.1)
TOP = 10


def normalise(text):
    t = re.sub(r"\s+", " ", (text or "").strip().lower())
    return t


def is_question(t, lang):
    if not t or not t.endswith(QMARKS):
        return False
    return len(t) <= MAX_CHARS if lang in NOSPACE else len(t.split(" ")) <= MAX_WORDS


def key(t):
    """Same question without trailing punctuation or spaces."""
    return re.sub(r"[\s?!.。？！؟]+$", "", t)


def main(folder):
    users = defaultdict(lambda: defaultdict(set))
    first = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.parquet"))):
        tab = pq.read_table(path, columns=["conversation", "language", "toxic", "hashed_ip"]).to_pylist()
        for row in tab:
            lang = row["language"]
            if not lang or row["toxic"]:
                continue
            msg = next((m for m in row["conversation"] if m["role"] == "user"), None)
            if not msg:
                continue
            t = normalise(msg["content"])
            if is_question(t, lang):
                k = key(t)
                if k:
                    users[lang][k].add(row["hashed_ip"])
                    first.setdefault((lang, k), t)
    rows = []
    for lang, d in users.items():
        ranked = sorted(d.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:TOP]
        for i, (k, s) in enumerate(ranked, 1):
            rows.append({"lang": lang, "rank": i, "question": first[(lang, k)], "users": len(s),
                         "questions_total": len(d), "users_total": len(set().union(*d.values())), "shown": "yes" if ranked[0][1] and len(ranked[0][1]) >= MIN_USERS else "no"})
    os.makedirs("results", exist_ok=True)
    with open("results/questions_chats_q1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["rank"] == 1:
            print(r["lang"], r["users"], r["shown"], r["users_total"], r["question"][:60])


if __name__ == "__main__":
    main(sys.argv[1])
