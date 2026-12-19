import unittest

from belka.strategy import StrategyAdvisor, card_beats, trick_winner


class StrategyTests(unittest.TestCase):
    def test_jack_order_clubs_beats_spades(self):
        self.assertTrue(card_beats("CJ", "SJ", "H", "H"))

    def test_jack_order_spades_beats_hearts(self):
        self.assertTrue(card_beats("SJ", "HJ", "H", "H"))

    def test_diamond_jack_does_not_beat_club_jack(self):
        self.assertFalse(card_beats("DJ", "CJ", "H", "H"))

    def test_any_jack_beats_non_jack(self):
        self.assertTrue(card_beats("DJ", "CA", "C", "H"))

    def test_trump_beats_led_suit(self):
        self.assertTrue(card_beats("HA", "CA", "C", "H"))

    def test_higher_card_of_led_suit_wins(self):
        self.assertTrue(card_beats("CA", "C10", "C", "H"))

    def test_non_led_non_trump_does_not_win(self):
        self.assertFalse(card_beats("SA", "C7", "C", "H"))

    def test_follow_suit_is_required(self):
        advisor = StrategyAdvisor("H")
        hand = {"CA", "C7", "HA", "DJ"}
        self.assertEqual(
            set(advisor.legal_moves(hand, [(0, "C9")])),
            {"CA", "C7"},
        )

    def test_ace_restriction_blocks_unled_suit_discard(self):
        advisor = StrategyAdvisor("H", ace_lead_restriction=True)
        hand = {"HA", "DA", "S7", "DJ"}
        moves = set(advisor.legal_moves(hand, [(0, "C9")]))
        self.assertNotIn("HA", moves)
        self.assertNotIn("DA", moves)
        self.assertIn("S7", moves)
        self.assertIn("DJ", moves)

    def test_marked_suit_ace_can_be_discarded(self):
        advisor = StrategyAdvisor("H")
        advisor.mark_lead("H")
        self.assertIn("HA", advisor.legal_moves({"HA", "S7"}, [(0, "C9")]))

    def test_duplicate_cards_in_hand_are_rejected(self):
        advisor = StrategyAdvisor("H")
        with self.assertRaises(ValueError):
            advisor.set_known_hand(["CA", "CA"])

    def test_28_card_deck_rejects_sevens(self):
        advisor = StrategyAdvisor("H", deck_size=28)
        with self.assertRaises(ValueError):
            advisor.set_known_hand(["C7"])

    def test_trick_winner_uses_jack_order(self):
        trick = [(0, "DJ"), (1, "HJ"), (2, "SJ"), (3, "CJ")]
        self.assertEqual(trick_winner(trick, "H"), 3)

    def test_trick_winner_uses_trump(self):
        trick = [(0, "CA"), (1, "H7"), (2, "C10")]
        self.assertEqual(trick_winner(trick, "H"), 1)

    def test_recommendation_returns_card_and_explanation(self):
        advisor = StrategyAdvisor("H")
        advisor.set_known_hand(["C7", "CA", "H7", "HJ"])
        result = advisor.recommend_move(
            trick=[(0, "C9"), (1, "C10")],
            my_seat=2,
        )
        self.assertIn(result["card"], {"C7", "CA"})
        self.assertTrue(result["reason"])
        self.assertTrue(result["confidence"])


if __name__ == "__main__":
    unittest.main()
