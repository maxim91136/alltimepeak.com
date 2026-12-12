"""Economy E1.0: shares are shares, smoothing and peak follow the rule, the result reproduces from the raw files."""
import csv, os, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))


class Economy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.chdir(ROOT)
        if not os.path.exists("data/raw/worldbank/NY.GDP.MKTP.CD.json"):
            raise unittest.SkipTest("raw data missing")
        import economy_peak as ep
        cls.ep = ep
        cls.res, cls.series, cls.leaders = ep.compute()

    def test_smooth_and_peak(self):
        s = self.ep.smooth({2000: 1.0, 2001: 2.0, 2002: 3.0, 2004: 9.0})
        self.assertEqual(s, {2002: 2.0})
        self.assertEqual(self.ep.peak({1: 2.0, 2: 2.0, 3: 1.0}), (1, 2.0))

    def test_shares_add_up_below_world(self):
        by = {}
        for r in self.series:
            by[(r["view"], r["year"])] = by.get((r["view"], r["year"]), 0) + r["weight"]
        self.assertTrue(all(v <= 100.0001 for v in by.values()))
        self.assertGreater(min(v for (view, y), v in by.items() if view == "ppp" and y >= 1995), 60)

    def test_status_and_selection(self):
        for r in self.res:
            self.assertLessEqual(float(r["weight_status"]), 100.0)
        best = {}
        for r in self.res:
            best[r["iso3"]] = max(best.get(r["iso3"], 0), float(r["weight_peak"]))
        self.assertTrue(all(v >= 1.0 for v in best.values()))   # 1 % in either view (E1.0 point 5)
        names = {r["iso3"] for r in self.res}
        for c in ("USA", "CHN", "DEU", "JPN", "IND"):
            self.assertIn(c, names)

    def test_published_file_matches(self):
        pub = list(csv.DictReader(open("results/economy_v1.csv", encoding="utf-8")))
        self.assertEqual(len(pub), len(self.res))
        for a, b in zip(pub, self.res, strict=False):
            self.assertEqual(a["iso3"], b["iso3"]); self.assertAlmostEqual(float(a["weight_today"]), b["weight_today"], places=4)


if __name__ == "__main__":
    unittest.main()


import shutil, subprocess, json as _json

JS = r"""
const fs=require('fs');const root=process.argv[1];
eval(fs.readFileSync(root+'/site/economy/eco-data.js','utf8').replace(/^const /,'var '));
const app=fs.readFileSync(root+'/site/economy/eco.js','utf8');const a=app.indexOf('function series'),b=app.indexOf('function fmtV');
var view='ppp',A=1;eval(app.slice(a,b));const out={};
for(const v of ['ppp','usd']){view=v;out[v]={};for(const s of all())out[v][s.c]=[s.py,Math.round(s.pv*1e4)/1e4,Math.round(s.st*10)/10]}
process.stdout.write(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "node not installed")
class EconomyPage(unittest.TestCase):
    def test_page_reproduces_results(self):
        if not os.path.exists(os.path.join(ROOT, "site", "economy", "eco.js")):
            self.skipTest("page not built")
        got = _json.loads(subprocess.run(["node", "-e", JS, ROOT], capture_output=True, text=True, check=True).stdout)
        for r in csv.DictReader(open(os.path.join(ROOT, "results", "economy_v1.csv"), encoding="utf-8")):
            py, pv, st = got[r["view"]][r["iso3"]]
            self.assertEqual(py, int(r["weight_peak_year"]), r["iso3"])
            self.assertAlmostEqual(pv, float(r["weight_peak"]), places=3)
            self.assertAlmostEqual(st, float(r["weight_status"]), delta=0.11)
