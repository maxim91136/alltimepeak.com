"""The committed results and pages are what the scripts produce (README: "Build"). The quick steps of scripts/rebuild_all.py run in a
scratch copy and are compared with the repository, so a result file or a page edited by hand, or a script changed without a new run, is found.
Not run here: the steps that take longer than a few seconds (SLOW) and the preview pictures; rebuild_all.py runs everything."""
import contextlib
import filecmp
import importlib.util
import io
import os
import runpy
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import rebuild_all  # noqa: E402

SLOW = {"nhl_run2.py", "football_run5.py", "football_run6.py", "football_run7.py", "boxing_wiki_elo_run.py", "nba_raptor_run.py", "og_images.py"}
PILLOW = {"history_coins.py"}
# The random draws of the cross-sport runs follow the order of Python sets, which only PYTHONHASHSEED=0 fixes (as rebuild_all.py does).
DRAWS = ("results/cross_sport_", "results/goat_", "results/king_A_")


def installed(name):
    return importlib.util.find_spec(name) is not None


def differences(name, scratch):
    """Files under name/ that differ between the scratch copy and the repository (new and missing ones included)."""
    out = []
    for base, other in ((scratch, ROOT), (ROOT, scratch)):
        for folder, _, files in os.walk(os.path.join(base, name)):
            for f in files:
                rel = os.path.relpath(os.path.join(folder, f), base)
                a, b = os.path.join(base, rel), os.path.join(other, rel)
                if not os.path.exists(b) or not filecmp.cmp(a, b, shallow=False):
                    out.append(rel)
    return sorted(set(out))


@unittest.skipUnless(installed("numpy"), "numpy not installed")
class Rebuild(unittest.TestCase):
    def test_quick_steps_give_the_committed_files(self):
        cwd, argv = os.getcwd(), sys.argv
        with tempfile.TemporaryDirectory() as scratch:
            for name in ("data", "assets", "scripts", "docs"):
                os.symlink(os.path.join(ROOT, name), os.path.join(scratch, name))
            for name in ("results", "site", "profiles"):
                shutil.copytree(os.path.join(ROOT, name), os.path.join(scratch, name))
            for name in ("RULES.md", "STATUS.md"):
                shutil.copy(os.path.join(ROOT, name), scratch)
            try:
                os.chdir(scratch)
                for step in rebuild_all.STEPS:
                    script, *args = step.split()
                    if script in SLOW or (script in PILLOW and not installed("PIL")):
                        continue
                    sys.argv = [script, *args]
                    with contextlib.redirect_stdout(io.StringIO()):
                        try:
                            runpy.run_path(os.path.join(ROOT, "scripts", script), run_name="__main__")
                        except SystemExit as e:   # some scripts end with sys.exit(number of findings)
                            self.assertFalse(e.code, step)
            finally:
                os.chdir(cwd)
                sys.argv = argv
            fixed = os.environ.get("PYTHONHASHSEED") == "0"
            for name in ("results", "site"):
                found = [f for f in differences(name, scratch) if fixed or not f.startswith(DRAWS)]
                self.assertEqual(found, [], name + ": rebuild and commit the files, or undo the manual change")


if __name__ == "__main__":
    unittest.main()
