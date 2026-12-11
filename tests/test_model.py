import unittest
from alltimepeak import model as m


class TestBlocks(unittest.TestCase):
    def test_season_d_hand_checked(self):
        # field 1..12: top 10 = 3..12
        field = list(range(1, 13))
        top = sorted(field, reverse=True)[:10]
        self.assertEqual(top[0], 12)
        d = m.season_d(12, field, start=1)
        mu = sum(range(3, 13)) / 10  # 7.5
        sd = (sum((x - mu) ** 2 for x in range(3, 13)) / 10) ** 0.5
        self.assertAlmostEqual(d, (12 - mu) / sd)

    def test_season_d_top_group_hand_checked(self):
        # RULES v1.45: field 1..15; centre = places 4..13 = 12..3 -> mean 7.5; scale = SD of places 1..10 = 15..6
        field = list(range(1, 16))
        d = m.season_d(15, field)
        mu = sum(range(3, 13)) / 10
        sd = (sum((x - 10.5) ** 2 for x in range(6, 16)) / 10) ** 0.5
        self.assertAlmostEqual(d, (15 - mu) / sd)

    def test_D_needs_five(self):
        self.assertIsNone(m.block_D([1, 2, 3, 4]))
        self.assertAlmostEqual(m.block_D([1, 2, 3, 4, 5, 6]), 4.0)

    def test_P_consecutive_skips_missing(self):
        # missing season (None) is skipped, not zero
        self.assertAlmostEqual(m.block_P([0, 3, None, 3, 3, 0]), 3.0)

    def test_L_threshold_and_cap(self):
        self.assertEqual(m.block_L([1.0, 0.99, 2, None]), 2)
        self.assertEqual(m.block_L([2] * 20), 15)

    def test_T(self):
        self.assertIsNone(m.block_T(1, 0))
        self.assertEqual(m.block_T(2, 4), 0.5)

    def test_composite_and_gap(self):
        pop = {"a": {"D": 2, "P": 2, "L": 2, "T": 1}, "b": {"D": 0, "P": 0, "L": 0, "T": 0},
               "gap": {"D": None, "P": 1, "L": 1, "T": 1}}
        sc = m.composite(pop)
        self.assertNotIn("gap", sc)
        self.assertAlmostEqual(sc["a"], 1.0)
        self.assertAlmostEqual(sc["b"], -1.0)

    def test_relevant_reference(self):
        self.assertEqual(m.relevant({"a": [-1, 0.0], "b": [-2, -1], "c": [None, 1]}), {"a", "c"})
        pop = {"a": {"D": 2, "P": 2, "L": 2, "T": 1}, "b": {"D": 0, "P": 0, "L": 0, "T": 0},
               "z": {"D": -10, "P": -10, "L": 0, "T": 0}}
        sc = m.composite(pop, ref={"a", "b"})
        self.assertAlmostEqual(sc["a"], 1.0)
        self.assertIn("z", sc)

    def test_weight_variants_sum_to_one(self):
        for _, w in m.weight_variants():
            self.assertAlmostEqual(sum(w.values()), 1.0)

    def test_bootstrap_reproducible(self):
        seasons = {"a": [3, 3, 2, 2, 1, 1], "b": [0, 0, 1, 0, 1, 0], "c": [1, 1, 1, 1, 1, 1]}
        titles = {"a": (3, 6), "b": (0, 6), "c": (1, 6)}
        r1 = m.bootstrap(seasons, titles, n=50)
        r2 = m.bootstrap(seasons, titles, n=50)
        self.assertEqual(r1, r2)
        self.assertEqual(r1[1]["a"][0], 1)

    def test_tiers(self):
        self.assertEqual(m.tiers({"a": (1, 2), "b": (1, 3), "c": (4, 5)}), [["a", "b"], ["c"]])


if __name__ == "__main__":
    unittest.main()


class TennisElo(unittest.TestCase):
    def test_k_factor(self):
        import importlib.util, os
        spec = importlib.util.spec_from_file_location("tennis_run", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "tennis_run.py"))
        tr = importlib.util.module_from_spec(spec); spec.loader.exec_module(tr)
        self.assertAlmostEqual(tr.k_factor(0), 250 / 5 ** 0.4)
        self.assertTrue(tr.k_factor(100) < tr.k_factor(10))


class ChessNames(unittest.TestCase):
    def test_keys_match_across_sources(self):
        import importlib.util, os
        spec = importlib.util.spec_from_file_location("chess_run", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "chess_run.py"))
        cr = importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
        self.assertEqual(cr.key("Kasparov, Garry"), cr.key("Garry Kasparov"))
        self.assertEqual(cr.key("Ivanchuk, Vassily"), cr.key("Vasyl Ivanchuk"))
        self.assertEqual(cr.key("Kortschnoj, Viktor"), cr.key("Korchnoi, Viktor"))
        self.assertEqual(cr.key("Polgar, Judit"), cr.key("Judit Polgár"))
        self.assertEqual(cr.key("Ding Liren").split()[0], "ding")


class EloBlocks(unittest.TestCase):
    def test_strength_uses_best_five(self):
        self.assertEqual(m.block_E([2000, 2100, 2200, 2300, 2400, 1000]), 2200)
        self.assertIsNone(m.block_E([2000, 2100]))

    def test_competition_follows_best_d_seasons(self):
        ds = [3, 2, 1, 0, -1, 5]
        fields = [10, 20, 30, 40, 50, 60]
        # best five by d: 5, 3, 2, 1, 0 -> fields 60, 10, 20, 30, 40
        self.assertEqual(m.block_S(ds, fields), 32)

    def test_blocks_without_elo_unchanged(self):
        self.assertNotIn("E", m.blocks([1, 2, 3, 4, 5], 1, 20))


class BoxingWikiElo(unittest.TestCase):
    def test_close_decisions_count_as_undecided(self):
        import importlib.util, os
        spec = importlib.util.spec_from_file_location("bw", os.path.join(os.path.dirname(__file__), "..", "scripts", "boxing_wiki_elo_run.py"))
        bw = importlib.util.module_from_spec(spec); spec.loader.exec_module(bw)
        self.assertEqual(bw.score_of("1", "S", False), 1.0)
        self.assertEqual(bw.score_of("1", "S", True), 0.5)
        self.assertEqual(bw.score_of("0", "M", True), 0.5)
        self.assertEqual(bw.score_of("0", "-", True), 0.0)
        self.assertEqual(bw.score_of("D", "-", False), 0.5)
        self.assertEqual(bw.class_in([(1990, "Middleweight"), (1995, "Heavyweight")], 1993), "Middleweight")


class SitePage(unittest.TestCase):
    def test_page_is_public_and_self_contained(self):
        import os, re
        s = "".join(open(os.path.join(os.path.dirname(__file__), "..", "site", *x), encoding="utf-8").read() for x in (("index.html",), ("sport", "index.html"), ("economy", "index.html")))
        self.assertNotIn('noindex', s)   # public since Steve's start of 11.12.2026 (build_site.LAUNCH)
        # no external requests, no images; scripts only from the own origin, none inline (CSP script-src 'self')
        for m in re.finditer(r'<(img|link|script)[^>]+(src|href)="([^"]+)"', s):
            if m.group(0).startswith('<link rel="canonical"'):
                continue   # the page's own public address, nothing is loaded from it
            self.assertTrue(m.group(3).startswith("/") and not m.group(3).startswith("//"), m.group(0))
        self.assertNotIn("<script>", s)
        h = open(os.path.join(os.path.dirname(__file__), "..", "site", "_headers"), encoding="utf-8").read()
        self.assertIn("script-src 'self'", h)


class FootballElo(unittest.TestCase):
    def test_promotion_keeps_league_mean_and_gap_season_is_skipped(self):
        import importlib.util, os
        spec = importlib.util.spec_from_file_location("fe", os.path.join(os.path.dirname(__file__), "..", "scripts", "football_elo.py"))
        fe = importlib.util.module_from_spec(spec); spec.loader.exec_module(fe)
        row = lambda d, s, h, v, hg, vg: {"date": d, "competition": "ENG", "season": str(s), "home": h, "visitor": v, "hgoal": str(hg), "vgoal": str(vg)}
        rows = [row("2000-08-01", 2000, "A", "B", 3, 0), row("2000-09-01", 2000, "B", "A", 0, 1),
                row("2002-08-01", 2002, "A", "C", 1, 1)]            # 2001 missing, B left, C enters
        strength, elo = fe.run(rows)
        self.assertAlmostEqual(strength[("ENG", 2000)][0], 1500.0)   # zero-sum inside a league
        self.assertNotIn(("ENG", 2001), strength)
        self.assertAlmostEqual(strength[("ENG", 2002)][0], 1500.0)   # C took B's rating
        self.assertEqual(fe.expected(1500, 1500), 0.5)


class OpenRuns(unittest.TestCase):
    def test_season_ds_and_score(self):
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
        import runlib as rl
        vals = {y: {f"p{i}": float(i + (y % 3)) for i in range(12)} for y in range(2000, 2008)}
        s = rl.season_ds(vals)
        self.assertEqual(len(s["p11"]), 8)
        self.assertGreater(s["p11"][0][1], s["p0"][0][1])
        rows = rl.score(s, {}, {}, n_boot=20)
        self.assertEqual(rows[0]["player"], "p11")
        self.assertTrue(all(r["rank_p5"] <= r["rank_p95"] for r in rows))
