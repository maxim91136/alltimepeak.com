"""Check values for the result lists (PLAN 2.2): facts that must hold whatever the model does.

A failing test here means a source, an extraction or a name join broke, not that the model changed.
"""
import csv
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows(name):
    with open(os.path.join(ROOT, "results", name + ".csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def row(name, player):
    found = [r for r in rows(name) if r["player"] == player]
    if len(found) != 1:
        raise AssertionError(f"{player} found {len(found)} times in {name}")
    return found[0]


class CheckValues(unittest.TestCase):
    def test_record_facts(self):
        self.assertEqual(row("baseball_batters_v1", "Babe Ruth")["HR"], "714")
        self.assertEqual(row("cricket_batting_v1", "Don Bradman")["average"], "99.94")
        self.assertEqual(row("cricket_batting_v1", "Don Bradman")["runs"], "6996")
        phelps = row("championship_swimming_v1", "Michael Phelps")
        self.assertEqual((phelps["olympic_gold"], phelps["world_gold"], phelps["gold"]), ("13", "15", "28"))
        bolt = row("championship_athletics_v1", "Usain Bolt")
        self.assertEqual((bolt["olympic_gold"], bolt["world_gold"]), ("6", "7"))
        self.assertEqual(row("wrestling_men_v1", "Aleksandr Karelin")["titles"], "12")
        self.assertEqual(row("wrestling_runs_men_v1", "Aleksandr Karelin")["run"], "12")
        self.assertEqual(row("wrestling_women_v1", "Saori Yoshida")["titles"], "16")
        gretzky = row("nhl_v2", "Wayne Gretzky")
        self.assertEqual((gretzky["hart"], gretzky["stanley_cups"]), ("9", "4"))
        self.assertEqual(row("nba_raptor_v2", "Michael Jordan")["titles_career"], "6")
        self.assertEqual(row("alpine_men_v1", "Ingemar Stenmark")["wins"], "86")
        self.assertEqual(row("alpine_women_v1", "Mikaela Shiffrin")["wins"], "110")
        self.assertEqual(row("cycling_road_v1", "Eddy Merckx")["big_wins"], "33")
        self.assertEqual(row("alpine_women_adj_v1", "Mikaela Shiffrin")["adj_wins"], "92.3")   # model 1.1: races read race by race (scripts/fetch/wc_races.py); 91.8 until v1.83 (Nations Cup counted as a race)
        self.assertEqual(row("biathlon_women_adj_v1", "Magdalena Forsberg")["rank"], "1")
        self.assertEqual(row("cross_sport_pool_individual_v1", "Don Bradman")["rank"], "2")  # model 1.2a: cricket counted by its World Cup cycle (99), like football
        self.assertEqual(row("cross_sport_pool_individual_v1", "Michael Phelps")["rank"], "1")
        self.assertEqual(row("cross_sport_pool_team_v1", "Lionel Messi")["rank_middle_setting"], "1")  # model 1.2: football 206 nations
        self.assertEqual(row("king_A_v1", "Don Bradman")["list"], "individual")
        self.assertEqual(row("football_full_v1", "Lionel Messi")["rank"], "1")
        self.assertEqual(rows("ladder_v1")[0]["level"], "GOAT")   # RULES v1.64: one ladder, GOAT first
        self.assertEqual(rows("ladder_v1")[0]["player"], "Michael Phelps")
        # RULES v1.79: two GOATs, the three kings of each list
        self.assertEqual([r["player"] for r in rows("ladder_v1") if r["level"] == "GOAT"], ["Michael Phelps", "Lionel Messi"])   # model 1.2: competition number
        self.assertEqual([r["player"] for r in rows("ladder_v1") if r["level"] == "Apex"], ["Michael Phelps", "Don Bradman", "Katie Ledecky", "Lionel Messi", "Bobby Orr", "Dominik Hasek"])   # model 1.2a
        self.assertEqual(row("crosscountry_women_v1", "Marit Bjørgen")["wins"], "114")
        self.assertEqual(row("biathlon_men_v1", "Ole Einar Bjørndalen")["wins"], "95")

    def test_leaders(self):
        for name, player in (("cricket_batting_v1", "Don Bradman"), ("baseball_batters_v1", "Babe Ruth"),
                             ("football_v7", "Lionel Messi"), ("nhl_v2", "Wayne Gretzky"),
                             ("wrestling_men_v1", "Aleksandr Karelin"), ("championship_swimming_v1", "Michael Phelps")):
            self.assertEqual(rows(name)[0]["player"], player, name)

    def test_nobody_twice(self):
        # lists keyed by person; baseball has real namesakes (two Ken Griffeys) and is left out
        for name in ("cricket_batting_v1", "football_v7", "football_v6", "football_creators_v1", "nhl_v2", "nba_raptor_v2",
                     "wrestling_men_v1", "wrestling_women_v1", "championship_athletics_v1", "championship_swimming_v1"):
            players = [r["player"] for r in rows(name)]
            dup = sorted({p for p in players if players.count(p) > 1})
            self.assertEqual(dup, [], name)
        for name in ("cross_sport_v2", "cross_sport_rest_v1", "cross_sport_depth_v2"):
            keys = [(r["player"], r["field"]) for r in rows(name)]
            self.assertEqual(len(keys), len(set(keys)), name)

    def test_ranks_in_order(self):
        for name in ("cross_sport_v2", "cross_sport_rest_v1", "cricket_batting_v1", "baseball_batters_v1",
                     "wrestling_men_v1", "football_v7", "nhl_v2"):
            ranks = [int(r["rank"]) for r in rows(name)]
            self.assertEqual(ranks, sorted(ranks), name)
            self.assertEqual(ranks[0], 1, name)


if __name__ == "__main__":
    unittest.main()


class SportGoatsMatchFieldRanking(unittest.TestCase):
    """Model 1.4 (Steve, 09.12.2026: the GOAT of each sport): every GOAT on the page is first in his field's ranking, and no
    GOAT across sports appears."""

    def test_page_goats_are_field_leaders(self):
        import json, re
        page = "site/data.js"
        if not os.path.exists(page):
            self.skipTest("site not built")
        s = open(page, encoding="utf-8").read()
        data = json.loads(re.search(r",DATA=(\[.*?\]),COLS_DE", s, re.S).group(1))
        pool = list(csv.DictReader(open("results/field_ranking_v1.csv", encoding="utf-8")))   # model 1.4b: the one field ranking
        for sp in data:
            for e in sp["fields"]:
                if e["st"] == "ok":
                    lead = max((r for r in pool if r["field"] == e["f"]), key=lambda r: float(r["X_mean"]))
                    shown = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1] for l in open("data/checks/display_names.tsv", encoding="utf-8")
                             if not l.startswith("#") and not l.startswith("source\t") and l.strip()}
                    self.assertEqual(e["top"][0][0], shown.get(lead["player"], lead["player"]), e["f"])
        s += open("site/app.js", encoding="utf-8").read() + open("site/sport/index.html", encoding="utf-8").read()
        self.assertNotIn("PLANK", s)
        self.assertNotIn("DL Peak Index", s)

class Plausibility(unittest.TestCase):
    """Steve, 08.12.2026: no person twice in a field (Ali was in boxing twice, Smith/Schoenmaker in swimming)."""

    def test_no_duplicate_persons(self):
        import subprocess, sys
        r = subprocess.run([sys.executable, "scripts/plausibility.py"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:])
