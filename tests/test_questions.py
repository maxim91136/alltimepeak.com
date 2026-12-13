"""Area Questions (RULES Q1.0): three windows, each on its own; the spoken gap is named; every number has a source."""
import csv, os, re, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def rd(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


def rows(fn):
    return list(csv.DictReader(open(os.path.join(ROOT, "results", fn), encoding="utf-8")))


class Questions(unittest.TestCase):
    def test_rule_fixed_before_computing(self):
        r = rd("RULES.md")
        self.assertIn("# Questions (/questions/): Q1.0", r)
        self.assertIn("## Q1.1", r)
        self.assertIn("never added up", r)
        self.assertIn("named gap", r)

    def test_results_exist_per_window(self):
        b = rows("questions_books_q1.csv")
        langs = ("en", "de", "fr", "es", "it", "ru", "iw")   # Q1.1: seven corpora, Chinese is a named gap
        self.assertEqual({(x["lang"], x["epoch"]) for x in b if x["rank"] == "1"},
                         {(l, e) for l in langs for e in ("1800", "1850", "1900", "1950", "2000")})
        for x in b:
            self.assertTrue(x["question"].endswith("?") and "_START_" not in x["question"], x)
        c = rows("questions_chats_q1.csv")
        for lang in {x["lang"] for x in c}:
            u = [int(x["users"]) for x in c if x["lang"] == lang]
            self.assertEqual(u, sorted(u, reverse=True))
            top = [x for x in c if x["lang"] == lang and x["rank"] == "1"][0]
            self.assertEqual(top["shown"] == "yes", int(top["users"]) >= 30, lang)   # threshold Q1.1
        s = rows("questions_search_q1.csv")
        self.assertEqual(len(s), 54)
        self.assertEqual(len({x["lang"] for x in s}), 9)
        self.assertTrue(any(x["ambiguous"] == "yes" for x in s))

    def test_page_names_gap_sources_and_no_sum(self):
        js = rd("site", "questions", "q.js")
        self.assertIn("Die größte Lücke: das Gesprochene", js)
        self.assertIn("The biggest gap: the spoken word", js)
        for src in ("Google Books Ngram", "WildChat-1M", "ODC-BY", "Google Trends"):
            self.assertIn(src, js)
        self.assertIn("nichts wird zusammengezählt", js)
        page = rd("site", "questions", "index.html")
        self.assertEqual(len(re.findall(r"<script>", page)), 0)

    def test_nav_on_every_area_page(self):
        for p in ("index.html", "sport/index.html", "economy/index.html", "history/index.html", "questions/index.html"):
            self.assertIn('href="/questions/"', rd("site", *p.split("/")), p)


if __name__ == "__main__":
    unittest.main()
