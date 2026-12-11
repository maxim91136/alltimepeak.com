"""Boxing from English Wikipedia only (RULES v1.80 point 5): turn the records read by boxing_wiki_fetch.py into the inputs of the Elo run
(METRICS v2.21): pool bouts between two pool boxers, active years, world title bouts and the weight class per year.
Writes data/raw/boxing/wiki_2026-12-08/{pool_bouts.txt, activity.txt, titles.tsv, classes.tsv, checks.txt}. Usage: python3 scripts/boxing_wiki_build.py"""
import datetime, gzip, re
from collections import defaultdict

D = "data/raw/boxing/wiki_2026-12-08"
CLASS_WORDS = [("light heavyweight", "light-heavyweight"), ("light-heavyweight", "light-heavyweight"), ("super middleweight", "super-middleweight"),
               ("super-middleweight", "super-middleweight"), ("light middleweight", "light-middleweight"), ("light-middleweight", "light-middleweight"),
               ("junior middleweight", "light-middleweight"), ("super welterweight", "light-middleweight"), ("light welterweight", "light-welterweight"),
               ("light-welterweight", "light-welterweight"), ("junior welterweight", "light-welterweight"), ("super lightweight", "light-welterweight"),
               ("super featherweight", "super-featherweight"), ("super-featherweight", "super-featherweight"), ("junior lightweight", "super-featherweight"),
               ("super bantamweight", "super-bantamweight"), ("super-bantamweight", "super-bantamweight"), ("junior featherweight", "super-bantamweight"),
               ("super flyweight", "super-flyweight"), ("super-flyweight", "super-flyweight"), ("junior bantamweight", "super-flyweight"),
               ("light flyweight", "light-flyweight"), ("light-flyweight", "light-flyweight"), ("junior flyweight", "light-flyweight"),
               ("mini flyweight", "mini-flyweight"), ("mini-flyweight", "mini-flyweight"), ("minimumweight", "mini-flyweight"), ("strawweight", "mini-flyweight"),
               ("cruiserweight", "cruiserweight"), ("junior heavyweight", "cruiserweight"), ("bridgerweight", "bridgerweight"),
               ("heavyweight", "heavyweight"), ("middleweight", "middleweight"), ("welterweight", "welterweight"), ("lightweight", "lightweight"),
               ("featherweight", "featherweight"), ("bantamweight", "bantamweight"), ("flyweight", "flyweight")]
# RULES v1.80: a world title of a body listed on the "List of world <class> boxing champions" pages (WBA, WBC, IBF, WBO, NBA, NYSAC, The Ring,
# lineal or "world"); interim, silver, regional and similar titles of those bodies do not count, and a bout for one of them alongside a minor title
# (e.g. "For WBA, IBF, WBO, IBO and The Ring titles") still counts as a world title bout.
MAJOR = r"(?:WBA|WBC|IBF|WBO|NBA|NYSAC|IBU)"
QUAL = (r"(?:\s*\((?:Super|Regular|Unified|Undisputed|Full)\))?[\s–-]+(?:interim|NABF|NABO|USBA|USNBC|Pan[\s-]*Pacific|Latino|Latin|Silver|Diamond|Gold|Fedelatin|Fedecentro|Fecarbox|Fedebol|"
        r"Inter-?Continental|Intercontinental|International|Youth|Asia\w*|Asian|Oriental|Africa\w*|Mediterranean|Baltic|Continental|Eurasian|"
        r"Francophone|Caribbean|European|Global|USNBC|NABA|North American|Pan\s*African|Pan\s*Asian|Oceania|PABA|Americas)\b")
MINOR_OF_MAJOR = re.compile(MAJOR + QUAL, re.I)
INTERIM_BEFORE = re.compile(r"\binterim\s+" + MAJOR, re.I)
WORLD = re.compile(r"\b(?:WBA|WBC|IBF|WBO|NBA|NYSAC|IBU)\b|\bThe Ring\b|\blineal\b|\bworld\b", re.I)
MINOR_WORLD = re.compile(r"\b(?:IBO|WBU|WBF|IBC|IBA|GBU|UBO|WBB|WPBF|WBFed|IBB|UBF|NBA \(National Boxing Association of America\)|"
                         r"colou?red|junior world|youth world|Golden Gloves|amateur)\b", re.I)


def world_title(notes):
    if "title" not in notes.lower():
        return False
    n = MINOR_OF_MAJOR.sub(" MINOR ", notes)
    n = INTERIM_BEFORE.sub(" MINOR ", n)
    if re.search(r"\b(?:WBA|WBC|IBF|WBO|NBA|NYSAC|IBU)\b|\bThe Ring\b|\blineal\b", n, re.I):
        return True
    return bool(re.search(r"\bworld\b", n, re.I)) and not MINOR_WORLD.search(n)


MON = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def date_of(s):
    s = s.replace(",", " ").replace(".", " ").strip()
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(1) + m.group(2) + m.group(3)
    t = s.split()
    for a, b, c in ((0, 1, 2), (1, 0, 2)):   # "Jul 19 2025" / "19 Jul 2025"
        try:
            mo, d, y = MON[t[a][:3].lower()], int(t[b]), int(t[c][:4])
            return f"{y:04d}{mo:02d}{d:02d}"
        except Exception:
            pass
    m = re.search(r"\b(1[89]\d\d|20[0-2]\d)\b", s)
    return m.group(1) + "0000" if m else None


def res_of(s):
    s = s.lower()
    if s.startswith("win"):
        return "W"
    if s.startswith("loss") or s.startswith("lose"):
        return "L"
    if s.startswith("draw"):
        return "D"
    return None   # no contest, no decision, exhibition, scheduled


def klass(notes):
    n = notes.lower()
    for w, c in CLASS_WORDS:
        if w in n:
            return c
    return None


def main():
    pool, cat_cls = [], {}
    for l in open(f"{D}/pool.tsv", encoding="utf-8"):
        if l.startswith("#") or l.startswith("article\t"):
            continue
        a, c = l.rstrip("\n").split("\t")
        if a.startswith("Boxing career of "):   # data fix 2026-12-08: a sub-article of a boxer who is in the pool himself (Muhammad Ali); counted twice, every bout doubled
            continue
        pool.append(a); cat_cls[a] = c.split(";")
    canon, src = {}, {}
    for l in open(f"{D}/redirects.tsv", encoding="utf-8"):
        if l.startswith("#"):
            continue
        a, s_, reds = (l.rstrip("\n").split("\t") + [""])[:3]
        src[a] = s_
        canon[a] = a
        for r in filter(None, reds.split("|")):
            canon.setdefault(r, a)
    female = set()   # RULES v1.80 point 8: the field is men's boxing; women's boxing is a named gap (v1.70)
    for l in open(f"{D}/wikidata.tsv", encoding="utf-8"):
        c = l.rstrip("\n").split("\t")
        if not l.startswith("#") and c[0] != "article" and len(c) > 2 and "female" in c[2].split(";"):
            female.add(c[0])
    pool = [a for a in pool if a not in female]
    ids = {a: str(i + 1) for i, a in enumerate(sorted(pool))}
    rec, seen = defaultdict(list), set()
    for l in gzip.open(f"{D}/records.tsv.gz", "rt", encoding="utf-8"):
        c = l.rstrip("\n").split("\t")
        if len(c) < 10 or (c[0], c[1]) in seen:   # a row written twice after a restart counts once
            continue
        seen.add((c[0], c[1]))
        rec[c[0]].append(c)
    act, tw, tf, wins_cls, pair = defaultdict(set), defaultdict(int), defaultdict(int), defaultdict(list), {}
    disagree, undated = [], 0
    for a, rows in rec.items():
        if a not in ids:
            continue
        for c in rows:
            _, _, result, opp, opp_txt, typ, rnd, dt, loc, notes = c[:10]
            d = date_of(dt)
            if not d:
                undated += 1
                continue
            act[a].add(int(d[:4]))
            r = res_of(result)
            if r is None:
                continue
            if world_title(notes):
                tf[a] += 1
                if r == "W":
                    tw[a] += 1
                    k = klass(notes)
                    if k:
                        wins_cls[a].append((d, k))
            b = canon.get(opp)
            if not b or b == a or b not in ids:
                continue
            key = (d, min(a, b), max(a, b))
            ra = {"W": "1", "L": "0", "D": "D"}[r] if a == key[1] else {"W": "0", "L": "1", "D": "D"}[r]   # result for key[1]
            t = "S" if typ.upper().startswith("SD") else "M" if typ.upper().startswith("MD") else "-"
            if key in pair and pair[key][0] != ra:
                disagree.append(key); pair[key] = ("X", t)
            else:
                pair.setdefault(key, (ra, t))
    with open(f"{D}/pool_bouts.txt", "w", encoding="utf-8") as fh:
        for (d, a, b), (r, t) in sorted(pair.items()):
            if r != "X":
                fh.write(f"{d},{ids[a]},{ids[b]},{r},{t}\n")
    with open(f"{D}/activity.txt", "w", encoding="utf-8") as fh:
        for a in sorted(act):
            fh.write(f"{ids[a]}:{','.join(str(y) for y in sorted(act[a]))}\n")
    with open(f"{D}/titles.tsv", "w", encoding="utf-8") as fh:
        fh.write("id\tarticle\ttitle_bouts\ttitle_bouts_won\n")
        for a in sorted(ids):
            fh.write(f"{ids[a]}\t{a}\t{tf[a]}\t{tw[a]}\n")
    with open(f"{D}/classes.tsv", "w", encoding="utf-8") as fh:   # RULES v1.80: class of each world title won (date order); else the category class
        fh.write("id\tarticle\tfrom_date\tclass\tvia\n")
        for a in sorted(ids):
            if wins_cls[a]:
                for d, k in sorted(wins_cls[a]):
                    fh.write(f"{ids[a]}\t{a}\t{d}\t{k}\ttitle won\n")
            else:
                fh.write(f"{ids[a]}\t{a}\t\t{cat_cls[a][0]}\tcategory\n")
    no_rec = [a for a in pool if src.get(a, "NO RECORD") == "NO RECORD"]
    with open(f"{D}/checks.txt", "w", encoding="utf-8") as fh:
        fh.write(f"women left out {len(female)}; pool {len(pool)}, with record {len(pool) - len(no_rec)}, pool bouts {sum(1 for v in pair.values() if v[0] != 'X')}, "
                 f"left out (records disagree) {len(disagree)}, undated rows {undated}\n")
        fh.write("no record: " + "; ".join(no_rec) + "\n")
        fh.write("disagree: " + "; ".join(f"{d} {a} v {b}" for d, a, b in disagree) + "\n")
    print(open(f"{D}/checks.txt", encoding="utf-8").read()[:600])


if __name__ == "__main__":
    main()
