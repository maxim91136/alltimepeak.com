"""Area Video games (RULES V1.0): Wikipedia language editions, all-time top 10 first, games and series never mixed, sales as side information only."""
import csv, json, os, re, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def rd(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


Q = json.loads(re.match(r"const Q=(.*);\s*$", rd("site", "video-games", "g-data.js"), re.S).group(1))


class Games(unittest.TestCase):
    def test_rule_fixed(self):
        r = rd("RULES.md")
        self.assertIn("# Video games (/games/): V1.0 · approved", r)
        for k in ("## V1", "## V2", "## V3", "## V4"):
            self.assertIn(k, r)

    def test_all_time_top10_sorted_and_not_mixed(self):
        for k in ("single", "series"):
            l = Q["all"][k]
            self.assertGreaterEqual(len(l), 10)
            self.assertEqual([w[4] for w in l], sorted((w[4] for w in l), reverse=True))
        self.assertTrue(all(w[7] == 0 for w in Q["all"]["single"]))   # single games carry no game count
        self.assertTrue(all(w[7] >= 2 for w in Q["all"]["series"]), "a series has at least two games")

    def test_no_shared_places(self):
        pv = {r["qid"]: int(r["views"]) for r in csv.DictReader(open(os.path.join(ROOT, "data", "raw", "views", "views_2025-12_2026-11.csv")))}
        for l, n in [(Q["all"]["single"], 10), (Q["all"]["series"], 10)] + [(l, 5) for e in Q["ep"].values() for l in e.values()]:
            for a, b in list(zip(l, l[1:], strict=False))[:n]:
                if a[4] == b[4]:
                    self.assertGreater(pv[a[0]], pv[b[0]], (a[2], b[2]))

    def test_epochs_sorted_and_released(self):
        for k, e in Q["ep"].items():
            for l in e.values():
                self.assertEqual([w[4] for w in l], sorted((w[4] for w in l), reverse=True), k)
                self.assertTrue(all(w[3] <= 2026 for w in l))

    def test_sales_side_info_only_with_source(self):
        shown = {w[0] for k in ("single", "series") for w in Q["all"][k]} | {w[0] for e in Q["ep"].values() for l in e.values() for w in l}
        for r in csv.DictReader(open(os.path.join(ROOT, "data", "raw", "games", "sales.csv"), encoding="utf-8")):
            self.assertIn(r["qid"], shown, r)
            if r["count"] != "free":
                self.assertTrue(r["url"].startswith("https://") and r["as_of"] and r["publisher"], r)
                self.assertNotIn("vgchartz", r["url"])
        # sales never change a place: the lists stay ordered by Wikipedia languages (checked above)

    def test_page_texts(self):
        js = rd("site", "video-games", "g.js")
        self.assertNotIn("GOAT", js + rd("site", "video-games", "index.html"))
        self.assertNotIn("<script>", rd("site", "video-games", "index.html"))
        self.assertIn('href="/video-games/"', rd("site", "books", "index.html"))


if __name__ == "__main__":
    unittest.main()
