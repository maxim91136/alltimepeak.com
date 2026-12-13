"""Name search (scripts/search_index.py): the index only points at what the pages show, the box is on every area page,
runs from the site itself and keeps nothing."""
import csv, json, os, re, unittest
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
PAGES = ["site/index.html", "site/sport/index.html", "site/economy/index.html", "site/history/index.html"]


def sport_data():
    s = open(P("site/data.js"), encoding="utf-8").read()
    d = json.JSONDecoder()
    cards, e = d.raw_decode(s, s.index("=") + 1)
    data, _ = d.raw_decode(s, e + 6)
    return cards, data


class SearchIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix = json.load(open(P("site/search.json"), encoding="utf-8"))
        cls.g, cls.e = cls.ix["g"], cls.ix["e"]

    def find(self, name):
        return [e for e in self.e if e[0] == name or e[1] == name]

    def test_known_names(self):
        self.assertTrue(any(self.g[e[2]][2].startswith("/sport/") and e[3] == 1 for e in self.find("Pelé")))
        self.assertTrue(any(self.g[e[2]][2] == "/sport/#a=" for e in self.find("Wayne Gretzky")))
        newton = self.find("Isaac Newton")
        self.assertTrue(any(e[4] == "Q935" and "f=physics" in self.g[e[2]][2] for e in newton))
        self.assertTrue(any("f=mathematics" in self.g[e[2]][2] for e in newton))
        self.assertTrue(self.find("Bode Miller"))   # only in a list of the sport, no card
        self.assertTrue(any("f=breadth" in self.g[e[2]][2] for e in self.find("Leonardo da Vinci")))

    def test_sport_targets_exist(self):
        cards, data = sport_data()
        by_g = {quote(x["g"], safe=""): x for x in data}
        n_card = 0
        for e in self.e:
            pre = self.g[e[2]][2]
            if pre == "/sport/#a=":
                self.assertIn(e[4], cards)
                n_card += 1
            elif pre.startswith("/sport/#s="):
                m = re.fullmatch(r"/sport/#s=([^&]+)&l=(\d+)&n=", pre)
                self.assertTrue(m, pre)
                x = by_g[m.group(1)]
                l = x["lists"][int(m.group(2))]
                self.assertTrue(any(e[4] in r for r in l["r"]), (e[4], x["g"]))
                self.assertNotIn(e[4], cards)   # someone with a card is found at the card
        self.assertEqual(n_card, len(cards))

    def test_history_targets_exist(self):
        rows = {}
        for f in ("physics", "mathematics", "painting", "breadth"):
            for r in csv.DictReader(open(P("results", f"hist_{f}_v1.csv"), encoding="utf-8")):
                rows[(f, r["id"])] = r
            ip = P("results", f"hist_{f}_idea_v1.csv")
            if os.path.exists(ip):
                for r in csv.DictReader(open(ip, encoding="utf-8")):
                    rows[(f + "-idea", r["id"])] = r
        for e in self.e:
            pre = self.g[e[2]][2]
            if not pre.startswith("/history/"):
                continue
            m = re.fullmatch(r"/history/#f=(\w+)(&p=3)?&c=(-?\d+)&q=", pre)
            self.assertTrue(m, pre)
            r = rows.get((m.group(1) + ("-idea" if m.group(2) else ""), e[4]))
            self.assertIsNotNone(r, (pre, e))
            self.assertEqual(int(r["century"]), int(m.group(3)))
            self.assertFalse(re.fullmatch(r"Q\d+", e[0]))   # nothing to type for a person without a name

    def test_versions_match(self):
        js = open(P("site/search.js"), encoding="utf-8").read()
        import hashlib
        v = hashlib.sha256(open(P("site/search.json"), encoding="utf-8").read().encode()).hexdigest()[:10]
        self.assertIn("/search.json?v=" + v, js)
        jv = hashlib.sha256(js.encode()).hexdigest()[:10]
        for fn in PAGES:
            self.assertIn(f'<script src="/search.js?v={jv}" defer></script>', open(P(fn), encoding="utf-8").read(), fn)


class SearchBox(unittest.TestCase):
    def test_button_on_every_area_page(self):
        for fn in PAGES:
            s = open(P(fn), encoding="utf-8").read()
            self.assertEqual(s.count('id="atpS"'), 1, fn)
            self.assertLess(s.index('id="atpS"'), s.index('data-l="de"'), fn)

    def test_static_private_and_plain(self):
        js = open(P("site/search.js"), encoding="utf-8").read()
        for bad in ("localStorage", "sessionStorage", "document.cookie", "http://", "https://", "eval(", "new Function", "innerHTML=q"):
            self.assertNotIn(bad, js)
        self.assertIn("credentials:'omit'", js)
        self.assertNotIn("GOAT", js)
        self.assertNotIn("goat", js.lower().replace("goatee", ""))

    def test_pages_jump_to_the_place(self):
        app = open(P("site/app.js"), encoding="utf-8").read()
        self.assertIn("function seekRow(", app)
        self.assertIn("location.hash.match(/^#s=([^&]+)/)", app)
        hist = open(P("site/history/hist.js"), encoding="utf-8").read()
        self.assertIn("function seek(", hist)
        self.assertIn("addEventListener('hashchange'", hist)


if __name__ == "__main__":
    unittest.main()
