"""Area Books (RULES B1.0): Wikipedia language editions, two lists (single book, series with volumes), lead within an epoch."""
import csv, os, re, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def rd(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


ROWS = list(csv.DictReader(open(os.path.join(ROOT, "results", "books_b1.csv"), encoding="utf-8")))


class Books(unittest.TestCase):
    def test_rule_fixed_before_computing(self):
        r = rd("RULES.md")
        self.assertIn("# Books (/books/): B1.0", r)
        for k in ("## B1", "## B2", "## B3"):
            self.assertIn(k, r)

    def test_two_lists_and_series_have_volumes(self):
        self.assertEqual({x["list"] for x in ROWS}, {"single", "series"})
        for x in ROWS:
            if x["list"] == "series":
                self.assertTrue(x["volumes"].isdigit() and int(x["volumes"]) >= 2, x)

    def test_bible_is_one_work_and_parts_are_folded(self):
        bible = [x for x in ROWS if x["id"] == "Q1845"][0]
        self.assertEqual(bible["list"], "single")
        self.assertEqual(bible["folded_into"], "")
        for x in ROWS:
            if x["folded_into"]:
                self.assertEqual(x["rank"], "", x)   # a part never ranks on its own

    def test_ranks_per_epoch_and_list_follow_wikipedias(self):
        groups = {}
        for x in ROWS:
            if x["rank"]:
                groups.setdefault((x["epoch"], x["list"]), []).append(x)
        for k, g in groups.items():
            g.sort(key=lambda x: int(x["rank"]))
            w = [int(x["wikipedias"]) for x in g]
            self.assertEqual(w, sorted(w, reverse=True), k)
            self.assertEqual(int(g[0]["rank"]), 1, k)

    def test_page_names_gap_sources_and_two_lists(self):
        js = rd("site", "books", "b.js")
        self.assertIn("Die größte Lücke: die Verkaufszahlen", js)
        self.assertIn("The biggest gap: sales", js)
        for src in ("Wikidata", "CC0", "CC BY-SA", "B1.0"):
            self.assertIn(src, js)
        for k in ("Einzelb", "Reihe", "Bände", "volumes"):
            self.assertIn(k, js)
        page = rd("site", "books", "index.html")
        self.assertEqual(len(re.findall(r"<script>", page)), 0)
        self.assertNotIn("GOAT", js)

    def test_nav_on_every_area_page(self):
        for p in ("index.html", "sport/index.html", "economy/index.html", "history/index.html", "questions/index.html", "books/index.html"):
            self.assertIn('href="/books/"', rd("site", *p.split("/")), p)


if __name__ == "__main__":
    unittest.main()
