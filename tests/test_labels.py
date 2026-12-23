"""Names of the data columns and the texts on the athlete cards (RULES v1.83).

The page once showed "BDO world titles" for the British Open in squash and card texts that no longer matched the numbers beside them."""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_site_v13  # noqa: E402
import field_labels  # noqa: E402


def site_data():
    with open(os.path.join(ROOT, "site", "data.js"), encoding="utf-8") as f:
        text = f.read()
    cards = json.loads(re.search(r"CARDS=(\{.*?\}),DATA=", text, re.S).group(1))
    data = json.loads(re.search(r"DATA=(\[.*?\]),COLS_DE=", text, re.S).group(1))
    return cards, data


class Labels(unittest.TestCase):
    def test_short_keys_are_named_per_sport(self):
        """Every one- to three-letter lower-case column of a list has a name of its own sport."""
        _, data = site_data()
        for sport in data:
            for lst in sport["lists"]:
                for key in lst["c"]:
                    if re.fullmatch(r"[a-z]{1,3}", key) and key not in field_labels.GENERAL and key not in build_site_v13.COLS_DE:
                        self.assertIn(key, field_labels.SPORT.get(sport["g"], {}), f"{sport['g']}: {lst['t'][0]}")

    def test_every_column_has_a_german_name(self):
        _, data = site_data()
        for sport in data:
            known = set(build_site_v13.COLS_DE) | set(field_labels.GENERAL) | set(field_labels.SPORT.get(sport["g"], {}))
            for lst in sport["lists"]:
                missing = [c for c in lst["c"] if c not in known]
                self.assertEqual(missing, [], f"{sport['g']}: {lst['t'][0]}")

    def test_squash_is_not_darts(self):
        self.assertIn("British Open", field_labels.SPORT["Squash"]["b"][1])
        self.assertIn("BDO", field_labels.SPORT["Darts"]["b"][1])


class CardTexts(unittest.TestCase):
    def test_text_names_the_numbers_of_the_card(self):
        """Each number in the tiles of a card stands in its text too, in both languages, so text and data cannot drift apart."""
        cards, _ = site_data()
        checked = 0
        for name, card in cards.items():
            for text in card["r"]:
                if not text:
                    continue
                digits = re.sub(r"(?<=\d)[.,](?=\d)", "", text)
                for key, value in card["fa"]:
                    if key in ("average", "average_era", "gold", "medals") or float(value) != int(float(value)):
                        value = value.replace(".", "")
                    self.assertRegex(digits, rf"(?<!\d){re.escape(value)}(?!\d)", f"{name}: {key} {value} not in: {text[:90]}")
                    checked += 1
        self.assertGreater(checked, 40)

    def test_both_languages(self):
        cards, _ = site_data()
        for name, card in cards.items():
            self.assertEqual(bool(card["r"][0]), bool(card["r"][1]), name)
            if card["r"][0]:
                self.assertNotEqual(card["r"][0], card["r"][1], name + ": German text missing")


if __name__ == "__main__":
    unittest.main()
