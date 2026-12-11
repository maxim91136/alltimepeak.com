"""Fields whose data start late must say so in the 'Missing' line (audit #216, finding 5)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import build_site

WINDOWS = {"Tennis": "1968", "Squash": "1976", "MMA": "2001", "Darts": "1978", "Sumo": "1958",
           "Golf": "1934", "Table tennis": "1957", "Alpine skiing": "1967", "Karate": "1980"}


class MissLines(unittest.TestCase):
    def test_late_start_is_named(self):
        owd = os.getcwd()
        os.chdir(os.path.join(os.path.dirname(__file__), ".."))
        try:
            sports = {s["g"]: s for s in build_site.build()}
        finally:
            os.chdir(owd)
        for g, year in WINDOWS.items():
            for lang in (0, 1):
                self.assertTrue(any(year in m[lang] for m in sports[g]["miss"]), f"{g}: start {year} not named ({lang})")


if __name__ == "__main__":
    unittest.main()
