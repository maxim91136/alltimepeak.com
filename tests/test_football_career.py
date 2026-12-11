import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import football_career_run as fc


class CareerKeys(unittest.TestCase):
    def test_season_league_counts_end_minus_start(self):
        self.assertEqual(len(fc.keys("1987–1995", "S")), 8)
        self.assertEqual(len(fc.keys("1999", "S")), 1)

    def test_calendar_league_counts_both_ends(self):
        self.assertEqual(len(fc.keys("1956–1974", "C")), 19)

    def test_argentina_two_competitions_per_year(self):
        self.assertEqual(len(fc.keys("1976–1981", "A")), 12)

    def test_era_groups(self):
        self.assertEqual(fc.era(1969.5), "–1969")
        self.assertEqual(fc.era(1989.5), "1970–1989")
        self.assertEqual(fc.era(1990), "1990–")


if __name__ == "__main__":
    unittest.main()


class Margins(unittest.TestCase):
    def test_margin_values(self):
        marg, n = fc.margins("data/seasons/football_career_margins_v1.csv")
        # Gerd Müller: 4 recorded seasons (30/23, 38/20, 40/22, 36/28) + 3 shared (0)
        exp = (30 / 23 - 1 + 38 / 20 - 1 + 40 / 22 - 1 + 36 / 28 - 1) / 7
        self.assertAlmostEqual(marg["Gerd Müller"], exp, places=6)
        self.assertEqual(n["Gerd Müller"], 7)
        self.assertNotIn("Pelé", marg)
        marg2, n2 = fc.margins("data/seasons/football_career_margins_v2.csv")
        self.assertAlmostEqual(marg2["Pelé"], (58 / 31 - 1 + 46 / 41 - 1) / 2, places=6)
        self.assertEqual(n2["Diego Maradona"], 6)

    def test_missing_margin_reweights(self):
        car = fc.load()
        T0 = {k: c["titles"] for k, c in car.items()}; G0 = {k: c["goals"] for k, c in car.items()}
        sc, _, _, zt, zg, zm = fc.score(car, T0, G0, fc.WEIGHTS_M, {"Lionel Messi": 0.3, "Pelé": 0.1})
        self.assertAlmostEqual(sc["Gerd Müller"], 0.5 * zt["Gerd Müller"] + 0.5 * zg["Gerd Müller"])
