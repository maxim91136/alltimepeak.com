"""Counting errors found in the review of 2026-12-22 (RULES v1.83): titles of the wrong club, races that were none."""
import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
try:
    import football_run5
    import football_run6
    import ski_cycling_run
except ImportError as e:   # numpy or pandas not installed
    raise unittest.SkipTest(str(e)) from e


def value(name, player, column):
    with open(os.path.join(ROOT, "results", name + ".csv"), encoding="utf-8") as f:
        return next(r[column] for r in csv.DictReader(f) if r["player"] == player)


class Clubs(unittest.TestCase):
    def test_different_clubs_with_the_same_beginning(self):
        for champion, club in (("Manchester City", "Manchester United"), ("Manchester United", "Manchester City"), ("FC Barcelona", "Espanyol Barcelona"),
                               ("Borussia Dortmund", "Borussia Mönchengladbach"), ("Marseille", "Olympique Lyon"), ("Marseille", "Nîmes Olympique"),
                               ("Eintracht Frankfurt", "Eintracht Braunschweig"), ("VfB Stuttgart", "Stuttgarter Kickers"), ("Roma", "Lazio Roma"),
                               ("Milan", "Inter Milan"), ("Internazionale", "AC Milan")):
            self.assertFalse(football_run5.same_club(champion, club), (champion, club))

    def test_same_club_spelled_differently(self):
        for champion, club in (("Bayern Munich", "Bayern München"), ("Internazionale", "Inter Mailand"), ("Milan", "AC Mailand"), ("Juventus", "Juventus Turin"),
                               ("Lyon", "Olympique Lyonnais"), ("Marseille", "Olympique Marseille"), ("Lille", "OSC Lille"), ("Napoli", "SSC Neapel"),
                               ("Bor. Mönchengladbach", "Borussia Mönchengladbach"), ("Barcelona", "FC Barcelona"), ("Roma", "AS Rom")):
            self.assertTrue(football_run5.same_club(champion, club), (champion, club))

    def test_unknown_champion_stops_the_run(self):
        with self.assertRaises(ValueError):
            football_run5.same_club("FC Nowhere", "FC Nowhere")
        self.assertFalse(football_run5.same_club("None", "Juventus"))   # Serie A 2004/05, no champion

    def test_known_title_counts(self):
        for player, titles in (("Lionel Messi", 12), ("Cristiano Ronaldo", 7), ("Zlatan Ibrahimović", 10), ("Sergio Agüero", 5), ("Thierry Henry", 5)):
            self.assertEqual(int(value("football_v7", player, "league_titles")), titles, player)


    def test_titles_in_the_period_of_the_main_list(self):   # checked by hand against the players' honours, 2026-12-23
        for player, titles in (("Lionel Messi", 9), ("Robert Lewandowski", 12), ("Cristiano Ronaldo", 4), ("Zlatan Ibrahimović", 7), ("Kylian Mbappé", 7),
                               ("Karim Benzema", 4), ("Thomas Müller", 13), ("Marcus Rashford", 0), ("Marco Reus", 0), ("Neymar", 7)):
            self.assertEqual(int(value("football_full_v1", player, "league_titles")), titles, player)


class SameInitial(unittest.TestCase):
    """RULES v1.84: "Gomez M." in the source can be Mario, Maximiliano or Moi Gómez; the club tells them apart."""
    def test_club_decides(self):
        people = {"gomez m": {"mariogomez": ("Mario Gómez", {("GER", 2010, "bayern")}), "moigomez": ("Moi Gómez", {("ESP", 2014, "villarreal")})}}
        clubs = {"bayern-munchen": "bayern", "villarreal": "villarreal"}
        who = lambda s, club: football_run6.who_is("gomez m", "ESP", s, club, people, clubs)
        self.assertEqual(who(2010, "bayern-munchen"), "gomez m#mariogomez")
        self.assertEqual(who(2020, "villarreal"), "gomez m#moigomez")      # another season at the same club
        self.assertEqual(who(2016, "sporting-gijon"), "gomez m#moigomez")  # by hand, he only assisted there
        self.assertEqual(who(2016, "sporting-gijon2"), "gomez m#?sporting-gijon2")   # unknown: never added to somebody else
        self.assertEqual(football_run6.who_is("messi l", "ESP", 2010, "fc-barcelona", people, clubs), "messi l")

    def test_nobody_is_two_people(self):
        with open(os.path.join(ROOT, "results", "football_full_v1.csv"), encoding="utf-8") as f:
            names = {r["player"] for r in csv.DictReader(f)}
        self.assertFalse(names & {"Gomez M.", "Rodriguez J.", "Torres F.", "Mata J.", "Sane L.", "Costa D.", "Dembele M.", "Garcia R.", "Magico Díaz"})
        self.assertLessEqual({"Mario Gómez", "James Rodríguez", "Leroy Sané", "Juan Mata", "Diego Costa"}, names)


class Races(unittest.TestCase):
    def test_nations_cup_and_legend_are_no_races(self):
        row = lambda cell: ["AL", "M", "1975–76", "PS", "⟨Italy⟩ A", cell]
        self.assertFalse(ski_cycling_run.counts_as_race(row("Nations Cup / Nations Cup / 20 March 1976")))
        self.assertFalse(ski_cycling_run.counts_as_race(row("Silver / 2nd place")))
        self.assertTrue(ski_cycling_run.counts_as_race(row("1 / 1 / 5 January 1967")))
        self.assertTrue(ski_cycling_run.counts_as_race(row("2 / 8 December 1991 / ⟨Canada⟩ Silver Star, BC")))

    def test_wins_match_the_career_lists(self):
        for name, career, player in (("alpine_men_adj_v1", "alpine_men_v1", "Ingemar Stenmark"), ("alpine_men_adj_v1", "alpine_men_v1", "Alberto Tomba"),
                                     ("alpine_women_adj_v1", "alpine_women_v1", "Annemarie Moser-Pröll"), ("alpine_women_adj_v1", "alpine_women_v1", "Vreni Schneider")):
            self.assertEqual(value(name, player, "wins"), value(career, player, "wins"), player)


if __name__ == "__main__":
    unittest.main()
