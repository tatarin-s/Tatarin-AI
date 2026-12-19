"""Тесты основных правил, стратегии и анализатора Tatarin-AI."""

import unittest
from rules import make_deck, card_points, jack_strength, classify_score
from strategy import legal_cards, trick_winner, recommend_move
from game_analyzer import GameAnalyzer


class TatarinTests(unittest.TestCase):
    def test_deck_sizes(self):
        self.assertEqual(len(make_deck()), 32)
        self.assertEqual(len(make_deck(False)), 28)
        self.assertFalse(any(c.endswith("7") for c in make_deck(False)))

    def test_total_points(self):
        self.assertEqual(sum(card_points(c) for c in make_deck()), 120)

    def test_card_points(self):
        self.assertEqual(card_points("CA"), 11)
        self.assertEqual(card_points("H10"), 10)
        self.assertEqual(card_points("SJ"), 2)
        self.assertEqual(card_points("D8"), 0)

    def test_jack_order(self):
        self.assertGreater(jack_strength("CJ"), jack_strength("SJ"))
        self.assertGreater(jack_strength("SJ"), jack_strength("HJ"))
        self.assertGreater(jack_strength("HJ"), jack_strength("DJ"))

    def test_follow_suit(self):
        self.assertEqual(set(legal_cards(["C7", "CA", "S7"], "C")), {"C7", "CA"})

    def test_void_can_discard(self):
        self.assertEqual(legal_cards(["S7", "H8"], "C"), ["S7", "H8"])

    def test_trick_winner_by_jack(self):
        plays = [(0, "CA"), (1, "DJ"), (2, "SJ"), (3, "H10")]
        self.assertEqual(trick_winner(plays, "C"), 2)

    def test_recommendation_is_legal(self):
        result = recommend_move(["C7", "CA", "S7"], "C")
        self.assertIn(result["card"], ["C7", "CA"])

    def test_analyzer_unknown_cards(self):
        analyzer = GameAnalyzer(["CA", "S7"], ["CJ"], deck_size=32)
        self.assertEqual(len(analyzer.unknown_cards()), 29)
        self.assertEqual(analyzer.summary()["hand_points"], 11)

    def test_analyzer_probability_bounds(self):
        analyzer = GameAnalyzer(["CA"], [], opponent_hand_size=8)
        self.assertGreaterEqual(analyzer.probability_any_jack(), 0.0)
        self.assertLessEqual(analyzer.probability_any_jack(), 1.0)

    def test_eggs_award(self):
        self.assertEqual(classify_score(60, 60, 2)["party_points"], 2)
        self.assertEqual(classify_score(60, 60, 4)["party_points"], 4)

    def test_belka(self):
        self.assertEqual(classify_score(120, 0)["result"], "Белка")


if __name__ == "__main__":
    unittest.main()
