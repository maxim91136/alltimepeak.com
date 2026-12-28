"""Cross-page consistency (Steve 09.12.2026: numbers must agree on every page): the start page's counts are the counts of
/sport/ and /economy/, and every economy country of the results is on the economy page."""
import csv, json, os, re, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def rd(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


class CrossPage(unittest.TestCase):
    def setUp(self):
        for p in (("site", "hub.js"), ("site", "data.js"), ("site", "economy", "eco-data.js")):
            if not os.path.exists(os.path.join(ROOT, *p)):
                self.skipTest("site not built")

    def test_counts_agree(self):
        hub = json.loads(re.search(r"H=(\{.*?\});\n", rd("site", "hub.js"), re.S).group(1))
        data = json.loads(rd("site", "data.js").split("DATA=", 1)[1].split(",COLS_DE=", 1)[0])
        self.assertEqual(hub["sport"]["n"], sum(len(x["fields"]) for x in data))
        eco = json.loads(rd("site", "economy", "eco-data.js")[len("const ECO="):].rstrip().rstrip(";"))
        res = {r["iso3"] for r in csv.DictReader(open(os.path.join(ROOT, "results", "economy_v1.csv"), encoding="utf-8"))}
        self.assertEqual(hub["eco"]["n"], len(eco["s"]["ppp"]))
        self.assertEqual(set(eco["s"]["ppp"]), res)

    def test_doors_have_no_names(self):
        # names stand only in the question of the day (RULES S1.0, Steve 2026-12-28), never on the doors
        js = re.sub(r'"quiz": \[.*?\], "ranked"', '"ranked"', rd("site", "hub.js"), flags=re.S)
        for n in ("Messi", "Jordan", "Gretzky", "Phelps"):
            self.assertNotIn(n, js)


if __name__ == "__main__":
    unittest.main()


class SourceList(unittest.TestCase):
    """RULES model 1.6a: the sources of the published fields are named with credit and licence at the foot of the page."""
    def test_sources_named_with_licence(self):
        app = rd("site", "app.js")
        for name, lic in [("Jeff Sackmann", "CC BY-NC-SA 4.0"), ("Jolpica-F1", "CC BY-NC-SA 4.0"),
                          ("David Schoch", "Open Data Commons Attribution 1.0"), ("English Wikipedia", "CC BY-SA 4.0"),
                          ("Hockey Databank", "Hockey Databank project"), ("FiveThirtyEight", "CC BY 4.0"),
                          ("nflverse", "CC BY 4.0"), ("Baseball Databank", "CC BY-SA 3.0"), ("Wikidata", "CC0 1.0")]:
            self.assertIn(name, app)
            self.assertIn(lic, app)

    def test_sources_in_footer_and_unused_absent(self):
        app = rd("site", "app.js")
        self.assertIn("sourcesHTML()+'<p>'", app)
        for gone in ["OlimpBase", "Chessmetrics", "open-boxing", "Olympedia"]:
            self.assertNotIn(gone, app)

    def test_legal_review_december(self):
        """Legal review 2026-12-11 (RULES v1.81): sources that carry numbers are named with licence links; wording asked by the author;
        independence notice; 'A Dreier Labs™ project'; no NBA.com values."""
        app = rd("site", "app.js")
        for must in ["Tennis databases, files, and algorithms by Jeff Sackmann / Tennis Abstract", "RSSSF", "Ipsos", "https://creativecommons.org/licenses/by-sa/3.0/", "Independent hobby project", "endorsed or sponsored",
                     "A Dreier Labs™ project"]:
            self.assertIn(must, app, must)
        self.assertNotIn("NBA.com", app)
        self.assertNotIn("engsoccerdata", app)
        for page in (("site", "index.html"), ("site", "economy", "index.html")):
            self.assertIn("A Dreier Labs™ project", rd(*page), page)
        for page in (("site", "index.html"), ("site", "economy", "index.html")):
            for link in ("\"/impressum\"", "\"/datenschutz\""):
                self.assertIn(link, rd(*page), page)
        for link in ("'impressum'", "'datenschutz'", "en/legal", "en/privacy"):   # sport page: footer links are built in app.js
            self.assertIn(link, app, link)
