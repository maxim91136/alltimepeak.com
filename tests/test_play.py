"""Play pages /duel/ and /time-travel/ (preview): data from the site's own files, same head and navigation as the other pages."""
import json, os, re, subprocess, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Play(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "scripts/build_play.py"], cwd=ROOT, check=True, capture_output=True)
        s = open(os.path.join(ROOT, "site/play-data.js"), encoding="utf-8").read()
        cls.P = json.loads(s[s.index("const PLAY=") + 11:].rstrip().rstrip(";"))

    def test_data(self):
        self.assertGreater(len(self.P["duel"]), 50)
        self.assertGreater(len(self.P["time"]), 100)
        for e in self.P["duel"]:
            self.assertGreater(e[5], 0)
        for e in self.P["time"]:
            self.assertLessEqual(e[7], e[8])
        self.assertTrue(all(len(w) == 5 for w in self.P["x"]["games"]))

    def test_pages(self):
        for folder, kind in (("duel", "duel"), ("time-travel", "time")):
            s = open(os.path.join(ROOT, "site", folder, "index.html"), encoding="utf-8").read()
            self.assertIn('<body data-page="%s">' % kind, s)
            self.assertIn("https://alltimepeak.com/%s/" % folder, s)
            self.assertNotIn("video-games/g.js", s)
            self.assertNotIn('aria-current="page"', s)
            self.assertNotRegex(s, re.compile("goat|beta", re.I))


if __name__ == "__main__":
    unittest.main()
