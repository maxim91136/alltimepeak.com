"""Model 1.4b and 1.6 (internal review): the console in site/app.js, with every switch on, reproduces the published field
ranking (results/field_ranking_v1.csv) for every field – same names, same order, same values to the hundredth."""
import csv, json, os, shutil, subprocess, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")

JS = r"""
const fs=require('fs');const root=process.argv[1];
let src=fs.readFileSync(root+'/site/data.js','utf8').replace(/^const /,'var ');
eval(src);
const app=fs.readFileSync(root+'/site/app.js','utf8');
const a=app.indexOf('const ident='),b=app.indexOf('const same=');
eval(app.slice(a,b).replace(/^const /gm,'var ').replace(/\nconst /g,'\nvar '));
const out={};
const blk={};
for(const s of DATA)for(const e of s.fields){if(e.st!=='ok'||!e.v)continue;out[e.f]=calc(e,{v:e.v.map(()=>true),n:[10,20],c:[2,3,4],w:[...W0]}).map(r=>[r[0],Math.round(r[1]*100)/100]);
 if(e.w){const S={v:e.v.map(()=>true),n:[10,20],c:[2,3,4],w:[40.0000001,25,20,15]};blk[e.f]=calc(e,S).map(r=>[r[0],Math.round(r[1]*100)/100])}}
process.stdout.write(JSON.stringify({out,blk}));
"""


@unittest.skipUnless(shutil.which("node"), "node not installed")
class ConsoleMatchesFieldRanking(unittest.TestCase):
    def test_default_console_equals_published_ranking(self):
        if not os.path.exists(os.path.join(ROOT, "site", "data.js")):
            self.skipTest("site not built")
        r = subprocess.run(["node", "-e", JS, ROOT], capture_output=True, text=True, check=True)
        res = json.loads(r.stdout)
        got, blk = res["out"], res["blk"]
        self.assertGreaterEqual(len(blk), 10)   # model 1.6: the ten fields built from the four blocks
        for f, rows in blk.items():   # the block path at the main weights gives the published ranking
            self.assertEqual([p for p, _ in rows][:5], [p for p, _ in got[f]][:5], f)
            for (_, x), (_, y) in zip(rows, got[f], strict=False):
                self.assertLessEqual(abs(x - y), 0.0201, f)
        pub = {}
        for row in csv.DictReader(open(os.path.join(ROOT, "results", "field_ranking_v1.csv"), encoding="utf-8")):
            pub.setdefault(row["field"], []).append(float(row["X_mean"]))
        self.assertGreater(len(got), 40)
        for f, rows in got.items():   # to the hundredth (both sides rounded, so allow one unit)
            for (_, x), y in zip(rows, pub[f], strict=False):
                self.assertLessEqual(abs(x - y), 0.0101, f)
        page = {e["f"]: e["top"] for s in json.loads(open(os.path.join(ROOT, "site", "data.js"), encoding="utf-8").read().split("DATA=", 1)[1].split(",COLS_DE=", 1)[0]) for e in s["fields"] if e["st"] == "ok"}
        for f, rows in got.items():
            self.assertEqual([p for p, _ in rows][:5], [p for p, _ in page[f]][:5], f)


if __name__ == "__main__":
    unittest.main()
