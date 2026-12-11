import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import football_judgement_run as fj

ROWS = [{"award": "BDO", "year": "1972", "first": "A", "second": "B+C", "third": ""},
        {"award": "FIFA", "year": "1972", "first": "B", "second": "A", "third": "D"},
        {"award": "SA", "year": "1995", "first": "E", "second": "", "third": ""}]


class Judgement(unittest.TestCase):
    def test_best_place_once_per_year(self):
        p = fj.best_place_per_year(ROWS)
        self.assertEqual(p["B"], {1972: 1})
        self.assertEqual(fj.points(p["C"], (3, 2, 1)), 2)

    def test_south_american_award_cut_after_1990(self):
        self.assertIn("E", fj.best_place_per_year(ROWS))
        self.assertNotIn("E", fj.best_place_per_year(ROWS, sa_until=1990))

    def test_coverage(self):
        self.assertFalse(fj.covered("Pelé", 1965))
        self.assertTrue(fj.covered("Pelé", 1973))
        self.assertFalse(fj.covered("Diego Maradona", 1987))
        self.assertTrue(fj.covered("Bobby Charlton", 1960))
        self.assertFalse(fj.covered("Bobby Charlton", 1955))


if __name__ == "__main__":
    unittest.main()
