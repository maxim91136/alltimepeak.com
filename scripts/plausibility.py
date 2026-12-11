"""Plausibility check after every computation (Steve, 2026-12-08: "Immer wieder rutscht was durch").

Three parts, each written to results/plausibility_v1.md:
  1. Duplicate persons in a field's main list: the same name key twice, a sub-article ("Boxing career of …"),
     or two rows with the same numeric record (how Muhammad Ali was found twice).
  2. Prüfsteine (data/checks/pruefsteine.tsv): names experts expect near the top. They do not enter any
     computation. A name outside its top N is a finding unless the file explains it with a named limit.
  3. Build effects: fields whose top ten is squeezed against the top 23, or whose top 23 is mostly ties.
     These change how large a lead X looks without any athlete being better (see the 1.1 draft on X).

Exit code 1 if part 1 finds a duplicate (blocks the rebuild and the tests). Unexplained Prüfstein misses are printed and listed in the report as findings to be explained.
"""
import csv
import re
import sys
from statistics import pstdev

sys.path.insert(0, "scripts")
import cross_sport_run as cs   # noqa: E402

OUT = "results/plausibility_v1.md"
SUSPECT = []   # possible name changes: reported, checked by hand, not a failure
try:
    DIFFERENT = {tuple(sorted(l.rstrip("\n").split("\t")[:2])) for l in open("data/checks/different_persons.tsv", encoding="utf-8") if l.strip() and not l.startswith("#")}
except FileNotFoundError:
    DIFFERENT = set()
SUB = re.compile(r"^(boxing|professional|career) (career|record) of |^list of |\(boxer\)", re.I)


def main_rows(fn, col, flt):
    rows = list(csv.DictReader(open(f"results/{fn}.csv", encoding="utf-8")))
    nc = next(c for c in cs.NAME_COLS if c in rows[0])
    keep = [r for r in rows if (not flt or r.get("gender") == flt) and r.get(col) not in (None, "")]
    return nc, keep


def duplicates():
    found = []
    for f, _, vs in cs.FIELDS:
        try:
            nc, rows = main_rows(*vs[0])
        except FileNotFoundError:
            continue
        seen, prints = {}, {}
        num = [k for k in rows[0] if k not in (nc, "rank", "tier", "score") and not k.startswith("rank")] if rows else []
        firsts = {}
        cc = next((k for k in ("country", "noc", "nation") if rows and k in rows[0]), None)
        for r in rows[:200]:
            fp_all = tuple(r.get(k, "") for k in num if k != cc)
            first = cs.ident(r[nc]).split(" ")[1]
            key = (first, r.get(cc, "") if cc else "", fp_all)
            if cc and r.get(cc) and first and len(first) > 3 and key in firsts and firsts[key] != r[nc]:
                pair = tuple(sorted((firsts[key], r[nc])))
                if pair not in DIFFERENT:
                    SUSPECT.append((f, r[nc], f"same first name, country and record as {firsts[key]}: name change? check and record in data/checks/different_persons.tsv"))
            firsts.setdefault(key, r[nc])
        for r in rows[:200]:
            name = r[nc]
            if SUB.search(name):
                found.append((f, name, "sub-article, not a person"))
            key = cs.ident(SUB.sub("", name))
            if key in seen and seen[key] != name and tuple(sorted((seen[key], name))) not in DIFFERENT:
                found.append((f, name, f"same name key as {seen[key]}"))
            seen.setdefault(key, name)
            fp = tuple(r.get(k, "") for k in num)
            dec = [x for x in fp if re.fullmatch(r"-?\d+\.\d*[1-9]\d*", x or "")]
            if len(dec) >= 2:   # a record with decimals (season models, Elo): identical twice is no coincidence; counts of titles often are
                if fp in prints and prints[fp] != name:
                    found.append((f, name, f"same record as {prints[fp]}"))
                prints.setdefault(fp, name)
    return found


def pruefsteine():
    rows = []
    for line in open("data/checks/pruefsteine.tsv", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f, name, n, why = (line.rstrip("\n").split("\t") + [""])[:4]
        rows.append((f, name, int(n), why.strip()))
    fields = {f: vs for f, _, vs in cs.FIELDS}
    out = []
    for f, name, n, why in rows:
        if f not in fields:
            out.append((f, name, n, None, "field not in FIELDS", "error"))
            continue
        vals = sorted(cs.read(*fields[f][0]), key=lambda x: -x[1])
        place = next((i + 1 for i, (p, _) in enumerate(vals) if cs.ident(p) == cs.ident(name)), None)
        if place is not None and place <= n:
            out.append((f, name, n, place, "", "ok"))
        else:
            out.append((f, name, n, place, why, "explained" if why else "FINDING"))
    return out


def build_effects():
    out = []
    for f, _, vs in cs.FIELDS:
        try:
            s = sorted((v for _, v in cs.read(*vs[0])), reverse=True)
        except FileNotFoundError:
            continue
        if len(s) < 23:
            continue
        sd10, sd23 = pstdev(s[:10]), pstdev(s[:23])
        ratio = sd10 / sd23 if sd23 else 0
        ties = 1 - len(set(s[:23])) / 23
        flags = []
        if ratio < 0.75:
            flags.append("top ten squeezed")
        if ties >= 0.6:
            flags.append("mostly ties")
        out.append((f, round(ratio, 2), round(ties, 2), ", ".join(flags)))
    return out


def main():
    d, p, b = duplicates(), pruefsteine(), build_effects()
    L = ["# Plausibility check", "", "Written by scripts/plausibility.py after every computation. Prüfsteine do not enter any computation.", "",
         "## 1. Duplicate persons", ""]
    L += [f"- **{f}**: {n} ({why})" for f, n, why in d] or ["None."]
    L += ["", "### To check by hand: possible name changes", ""] + ([f"- **{f}**: {n} ({why})" for f, n, why in SUSPECT] or ["None."])
    L += ["", "## 2. Prüfsteine", "", "| Field | Name | Expected top | Place | Status | Explanation |", "|---|---|---|---|---|---|"]
    L += [f"| {f} | {n} | {t} | {pl if pl else 'not in list'} | {st} | {why} |" for f, n, t, pl, why, st in p]
    L += ["", "## 3. Build effects on X (report only)", "", "| Field | SD top 10 / top 23 | Share of ties in top 23 | Flag |", "|---|---|---|---|"]
    L += [f"| {f} | {r} | {t} | {fl} |" for f, r, t, fl in sorted(b, key=lambda x: x[1])]
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    bad = [x for x in p if x[5] in ("FINDING", "error")]
    print(f"duplicates {len(d)} | name-change suspects {len(SUSPECT)} | pruefsteine ok {sum(x[5] == 'ok' for x in p)}, explained {sum(x[5] == 'explained' for x in p)}, findings {len(bad)} | build flags {sum(1 for x in b if x[3])}")
    for x in d:
        print("DUP", *x)
    for x in SUSPECT:
        print("CHECK", *x)
    for x in bad:
        print("FINDING", x[0], "|", x[1], "| expected top", x[2], "| place", x[3])
    return 1 if d else 0


if __name__ == "__main__":
    sys.exit(main())
