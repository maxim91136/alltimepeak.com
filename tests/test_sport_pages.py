"""One page per measured sport and language (scripts/sport_pages.py): values from data.js, own title, language pair, preview picture."""
import html, os, re, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


class SportPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import sport_pages
        cwd = os.getcwd()
        os.chdir(ROOT)
        try:
            cls.sports, cls.m = sport_pages.sports(), sport_pages
        finally:
            os.chdir(cwd)

    def read(self, g, lang):
        with open(ROOT + "/site" + self.m.path(g, lang) + "index.html", encoding="utf-8") as f:
            return f.read()

    def test_every_sport_in_both_languages(self):
        with open(ROOT + "/site/sitemap.xml", encoding="utf-8") as f:
            sitemap = f.read()
        titles = set()
        for d in self.sports:
            for lang in ("de", "en"):
                s, url = self.read(d["g"], lang), self.m.BASE + self.m.path(d["g"], lang)
                self.assertIn(f'<html lang="{lang}"', s)
                self.assertIn(f'<link rel="canonical" href="{url}">', s)
                self.assertIn(f"<loc>{url}</loc>", sitemap)
                self.assertEqual(len(re.findall(r"<h1[ >]", s)), 1)
                for other in ("de", "en"):
                    self.assertIn(f'hreflang="{other}" href="{self.m.BASE + self.m.path(d["g"], other)}"', s)
                self.assertTrue(os.path.exists(f'{ROOT}/site/og/sport/{self.m.slug(d["g"])}-{lang}.jpg'))
                self.assertNotRegex(s, re.compile(r"\bgoat\b|\bbeta\b", re.I))
                titles.add(re.search(r"<title>(.*?)</title>", s).group(1))
        self.assertEqual(len(titles), 2 * len(self.sports))

    def test_names_and_values_are_those_of_the_sport_area(self):
        for d in self.sports:
            s = self.read(d["g"], "en")
            got = [(html.unescape(n), v) for n, v in re.findall(r'<b>([^<]+)</b></span><em>([^<]+)</em>', s)]
            want = [(n, f"{x:.2f}") for f in d["fields"] if f["st"] == "ok" for n, x, *_ in f["top"] if x > 0]
            self.assertEqual(got, want, d["g"])


if __name__ == "__main__":
    unittest.main()
