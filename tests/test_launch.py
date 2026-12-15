"""Public start (Steve 2026-12-11): notice (no beta since 2026-12-15), discoverability files, no forbidden words on the public pages."""
import json, os, re, unittest
import xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(__file__), "..")
PAGES = ("index.html", "sport/index.html", "economy/index.html", "history/index.html", "questions/index.html", "books/index.html", "video-games/index.html")


def rd(*p):
    return open(os.path.join(ROOT, "site", *p), encoding="utf-8").read()


class Launch(unittest.TestCase):
    def test_every_area_page_is_public_with_notice_and_no_beta(self):
        for p in PAGES:
            s = rd(*p.split("/"))
            self.assertNotIn("noindex", s, p)
            self.assertIn('id="hinweis"', s, p)
            self.assertIsNone(re.search(r"\bbeta\b", s, flags=re.I), p)   # Steve 15.12.: nothing published says beta
            self.assertEqual(s.count("mailto:kontakt@alltimepeak.com"), 2, p)   # one per language
            self.assertIn("Regeln und Ergebnisse können sich noch ändern", s, p)
            self.assertIn("Rules and results may still change", s, p)
            self.assertIn('<link rel="canonical" href="https://alltimepeak.com/', s, p)
            self.assertIn('href="/feed.xml"', s, p)
            self.assertNotIn("<form", s, p)
            self.assertNotIn("twitter", s.lower(), p)

    def test_json_ld_parses_and_names_a_person(self):
        for p in PAGES:
            s = rd(*p.split("/"))
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, flags=re.S)
            self.assertEqual(len(blocks), 1, p)
            d = json.loads(blocks[0])
            self.assertEqual(d["publisher"]["@type"], "Person")
            self.assertNotIn("™", blocks[0])
            self.assertNotIn("Organization", blocks[0])
            self.assertEqual(len(re.findall(r"<script>", s)), 0, p)   # no inline script besides the data block

    def test_no_goat_or_all_time_claim_in_page_texts(self):
        texts = "".join(rd(*p.split("/")) for p in PAGES) + rd("hub.js") + rd("economy", "eco.js") + rd("history", "hist.js") + rd("questions", "q.js") + rd("books", "b.js") + rd("video-games", "g.js") \
            + rd("de", "index.html") + rd("en", "index.html") + rd("llms.txt") + rd("feed.xml")
        js = rd("app.js")
        visible = re.sub(r"\b[a-z_]*goat[a-z_0-9]*\b", "", js)   # internal keys (goat_first …) are not text
        for word in ("GOAT", "greatest of all time", "größte aller Zeiten", "größter aller Zeiten", "Größte aller Zeiten"):
            self.assertNotIn(word, texts)
            self.assertNotIn(word, visible)

    def test_robots_sitemap_feed_llms(self):
        r = rd("robots.txt")
        self.assertIn("Allow: /", r)
        self.assertNotIn("Disallow: /\n", r)
        self.assertIn("Sitemap: https://alltimepeak.com/sitemap.xml", r)
        locs = [e.text for e in ET.fromstring(rd("sitemap.xml")).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        for u in ("/", "/sport/", "/economy/", "/history/", "/questions/", "/books/", "/video-games/"):
            self.assertIn("https://alltimepeak.com" + u, locs)
        f = ET.fromstring(rd("feed.xml"))
        self.assertGreaterEqual(len(f.findall("{http://www.w3.org/2005/Atom}entry")), 1)
        self.assertTrue(rd("llms.txt").startswith("# AllTimePeak.com\n\n> "))
        self.assertNotIn("™", rd("llms.txt"))

    def test_text_files_are_served_as_utf8(self):
        h = rd("_headers")
        for f in ("/llms.txt", "/feed.xml", "/sitemap.xml"):
            self.assertRegex(h, f + r"\n  Content-Type: [a-z/+]+; charset=utf-8")

    def test_preview_pictures_exist(self):
        for p in PAGES:
            m = re.search(r'og:image" content="https://alltimepeak.com(/[^"]+)"', rd(*p.split("/")))
            self.assertTrue(m and os.path.exists(os.path.join(ROOT, "site", m.group(1).lstrip("/"))), p)


if __name__ == "__main__":
    unittest.main()


class PullToRefresh(unittest.TestCase):
    """Home-screen app: pulling down at the top reloads, as in the other projects (site/frisch.js)."""

    def test_linked_on_every_area_page(self):
        import os
        js = open("site/frisch.js", encoding="utf-8").read()
        self.assertIn("display-mode: standalone", js)          # does nothing in the normal browser
        self.assertIn("location.reload()", js)
        self.assertTrue(os.path.exists("site/frisch.css"))
        for p in ("site/index.html", "site/sport/index.html", "site/economy/index.html", "site/history/index.html", "site/questions/index.html"):
            self.assertEqual(open(p, encoding="utf-8").read().count('<script src="/frisch.js" defer></script>'), 1, p)


class Dl360Seal(unittest.TestCase):
    """The Dreier Labs 360 seal in the footer, as on every Dreier Labs project: own copy of the picture, no outside request."""
    def test_seal_script_on_every_area_page(self):
        for p in PAGES:
            self.assertEqual(rd(*p.split("/")).count('<script src="/dl360.js" data-domain="alltimepeak.com" defer></script>'), 1, p)
            self.assertIn("<footer", rd(*p.split("/")), p)

    def test_seal_picture_is_a_local_plain_svg(self):
        svg = rd("dl360.svg")
        self.assertTrue(svg.startswith("<svg "))
        self.assertNotRegex(svg.lower(), r"<script|javascript:|on[a-z]+=|<foreignobject")
        js = rd("dl360.js")
        self.assertIn('"/dl360.svg"', js)
        self.assertNotIn("fetch(", js)
