"""The long runs (football, World Cup, ice hockey, basketball, boxing) give the committed lists. test_rebuild.py leaves them out, because the
error bars are drawn a thousand times; here they are drawn twice only, and every column that does not depend on the draws is compared."""
import contextlib
import csv
import importlib.util
import io
import os
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
DRAWN = {"rank_p5", "rank_p95", "tier"}


def rows(folder, name):
    with open(os.path.join(folder, "results", name + ".csv"), encoding="utf-8") as f:
        return [{k: v for k, v in r.items() if k not in DRAWN} for r in csv.DictReader(f)]


@unittest.skipUnless(all(importlib.util.find_spec(x) for x in ("numpy", "pandas", "pyarrow")), "numpy, pandas or pyarrow not installed")
class LongRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        os.symlink(os.path.join(ROOT, "scripts"), os.path.join(cls.tmp.name, "scripts"))
        os.symlink(os.path.join(ROOT, "data", "raw"), os.path.join(cls.tmp.name, "raw"))
        os.mkdir(os.path.join(cls.tmp.name, "data"))
        os.rename(os.path.join(cls.tmp.name, "raw"), os.path.join(cls.tmp.name, "data", "raw"))
        shutil.copytree(os.path.join(ROOT, "data", "seasons"), os.path.join(cls.tmp.name, "data", "seasons"))
        shutil.copytree(os.path.join(ROOT, "results"), os.path.join(cls.tmp.name, "results"))

    def run_step(self, script, *args, lists):
        from alltimepeak import model
        draw = model.bootstrap
        for name in lists:
            os.remove(os.path.join(self.tmp.name, "results", name + ".csv"))   # the run has to write it itself
        cwd = os.getcwd()
        try:
            os.chdir(self.tmp.name)
            with mock.patch.object(model, "bootstrap", lambda *a, **k: draw(*a, **{**k, "n": 2})), \
                 mock.patch.object(sys, "argv", [script, *args]), contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(os.path.join(ROOT, "scripts", script), run_name="__main__")
        finally:
            os.chdir(cwd)
        for name in lists:
            self.assertEqual(rows(self.tmp.name, name), rows(ROOT, name), f"{script}: results/{name}.csv is not what the script gives")

    def test_football_goals(self):
        self.run_step("football_run5.py", lists=["football_v5"])

    def test_football_goals_and_assists(self):
        self.run_step("football_run6.py", lists=["football_v6", "football_creators_v1"])

    def test_football_best_measure(self):
        self.run_step("football_run7.py", lists=["football_v7"])

    def test_ice_hockey(self):
        self.run_step("nhl_run2.py", lists=["nhl_v2", "nhl_forwards_v1", "nhl_defence_v1", "nhl_goalies_v1"])

    def test_basketball(self):
        self.run_step("nba_raptor_run.py", lists=["nba_raptor_v2"])

    def test_world_cup(self):
        self.run_step("worldcup_peak.py", lists=[f"worldcup_peak_{x}_v1" for x in ("gk", "df", "mf", "fw")])

    def test_boxing(self):
        self.run_step("boxing_wiki_elo_run.py", lists=["boxing_wiki_elo_main"])


if __name__ == "__main__":
    unittest.main()
