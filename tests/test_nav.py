"""Area navigation in three groups (Steve 2026-12-15): Menschen (Sport, Geschichte), Werke (Bücher, Videospiele), Welt (Wirtschaft, Fragen).
Every area page carries the same nav from scripts/nav.py; /games/ moved to /video-games/ with a permanent redirect."""
import os, re, sys, unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import nav  # noqa: E402

PAGES = {"/": "index.html", "/sport/": "sport/index.html", "/economy/": "economy/index.html", "/history/": "history/index.html",
         "/questions/": "questions/index.html", "/books/": "books/index.html", "/video-games/": "video-games/index.html"}


def rd(p):
    return open(os.path.join(ROOT, "site", p), encoding="utf-8").read()


class Nav(unittest.TestCase):
    def test_three_groups_of_two(self):
        self.assertEqual([(g[0], g[1]) for g in nav.GROUPS], [("Menschen", "People"), ("Kultur", "Culture"), ("Welt", "World")])
        self.assertTrue(all(len(g[2]) == 2 for g in nav.GROUPS))
        self.assertEqual(sorted(a[0] for a in nav.AREAS), sorted(u for u in PAGES if u != "/"))

    def test_every_page_has_the_one_nav(self):
        for u, p in PAGES.items():
            s = rd(p)
            self.assertEqual(s.count("<!--atp:nav-->"), 1, p)
            self.assertNotIn('<nav class="area"', s, p)
            self.assertIn('<script src="/nav.js" defer></script>', s, p)
            got = re.search(r"<!--atp:nav-->.*?<!--/atp:nav-->", s, re.S).group(0)
            self.assertEqual(got, nav.nav(u), p)
            for _, i, *_ in nav.AREAS:   # page scripts write the area names into these ids
                self.assertEqual(len(re.findall(f'id="{i}"', s)), 1, (p, i))
            cur = re.findall(r'<a href="([^"]+)" aria-current="page"', got)
            self.assertEqual(cur, [] if u == "/" else [u, u], p)   # inline link and panel tile

    def test_video_games_name_everywhere(self):
        for p in list(PAGES.values()) + ["hub.js", "app.js", "books/b.js", "economy/eco.js", "history/hist.js", "questions/q.js", "video-games/g.js"]:
            s = rd(p)
            self.assertNotIn("'Spiele':'Games'", s, p)
            self.assertNotIn(">Spiele<", s, p)
            self.assertNotIn('href="/games/"', s, p)
        self.assertIn("Videospiele", rd("index.html"))

    def test_old_address_redirects(self):
        r = rd("_redirects")
        self.assertIn("/games/* /video-games/:splat 301", r)
        self.assertIn("/games /video-games/ 301", r)
        self.assertFalse(os.path.exists(os.path.join(ROOT, "site", "games")))

    def test_nav_script_is_plain(self):
        js = rd("nav.js")
        for bad in ("fetch(", "localStorage", "cookie", "http"):
            self.assertNotIn(bad, js)


if __name__ == "__main__":
    unittest.main()
