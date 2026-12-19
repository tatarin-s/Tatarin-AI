"""Heuristic move advisor for Tatar AI / Belka HD Helper.

The advisor uses only the player's entered hand and cards already seen.
It never claims to know hidden cards. Recommendations are estimates,
not guaranteed optimal play.
"""
from .rules import (
    make_deck,
    is_valid_card,
    card_points,
    SUITS,
    RANK_STRENGTH,
    JACK_STRENGTH,
)


def _rank(card):
    return card[1:]


def _suit(card):
    return card[0]


def _validate_trick(trick, deck):
    """Validate a sequence of (seat, card) pairs."""
    for item in trick:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError("Взятка должна содержать пары (место, карта)")
        seat, card = item
        if not isinstance(seat, int) or isinstance(seat, bool) or seat not in range(4):
            raise ValueError("Место игрока должно быть числом от 0 до 3")
        if not is_valid_card(card) or card not in deck:
            raise ValueError(f"Некорректная карта во взятке: {card}")
    cards = [card for _, card in trick]
    if len(cards) != len(set(cards)):
        raise ValueError("Во взятке обнаружены повторяющиеся карты")
    if len(trick) > 4:
        raise ValueError("Во взятке не может быть больше четырёх карт")


def card_beats(candidate, incumbent, lead_suit, trump_suit):
    """Return whether candidate beats incumbent in the current trick.

    All four jacks are permanent trumps; their order is CJ > SJ > HJ > DJ.
    Other cards of the selected trump suit beat cards of non-trump suits.
    """
    if not is_valid_card(candidate) or not is_valid_card(incumbent):
        raise ValueError("Для сравнения переданы некорректные карты")
    if lead_suit not in SUITS or trump_suit not in SUITS:
        raise ValueError("Масти должны быть C, S, H или D")

    candidate_jack = _rank(candidate) == "J"
    incumbent_jack = _rank(incumbent) == "J"

    if candidate_jack:
        if not incumbent_jack:
            return True
        return JACK_STRENGTH[_suit(candidate)] > JACK_STRENGTH[_suit(incumbent)]

    if incumbent_jack:
        return False

    candidate_trump = _suit(candidate) == trump_suit
    incumbent_trump = _suit(incumbent) == trump_suit
    if candidate_trump != incumbent_trump:
        return candidate_trump

    if candidate_trump:
        return RANK_STRENGTH[_rank(candidate)] > RANK_STRENGTH[_rank(incumbent)]

    candidate_led = _suit(candidate) == lead_suit
    incumbent_led = _suit(incumbent) == lead_suit
    if candidate_led != incumbent_led:
        return candidate_led
    if not candidate_led:
        return False
    return RANK_STRENGTH[_rank(candidate)] > RANK_STRENGTH[_rank(incumbent)]


def trick_winner(trick, trump_suit):
    """Return the winning seat for [(seat, card), ...], or None if empty."""
    trick = list(trick)
    if not trick:
        return None
    if trump_suit not in SUITS:
        raise ValueError("Сначала укажи козырную масть")
    deck = set(make_deck())
    _validate_trick(trick, deck)
    lead_suit = _suit(trick[0][1])
    winning_seat, winning_card = trick[0]
    for seat, card in trick[1:]:
        if card_beats(card, winning_card, lead_suit, trump_suit):
            winning_seat, winning_card = seat, card
    return winning_seat


class StrategyAdvisor:
    """Tracks visible cards and ranks legal moves with transparent heuristics.

    Seats are numbered clockwise 0..3. Partners sit opposite: 0/2 and 1/3.
    Card labels use C=clubs, S=spades, H=hearts, D=diamonds.
    """

    def __init__(self, trump_suit=None, deck_size=32,
                 ace_lead_restriction=True):
        if deck_size not in (28, 32):
            raise ValueError("Колода должна содержать 28 или 32 карты")
        self.deck_size = deck_size
        self.trump_suit = None
        self.ace_lead_restriction = bool(ace_lead_restriction)
        self.known_hand = set()
        self.played_cards = set()
        self.led_suits = set()
        if trump_suit is not None:
            self.set_trump(trump_suit)

    def _deck(self):
        deck = make_deck()
        if self.deck_size == 28:
            deck = [card for card in deck if _rank(card) != "7"]
        return set(deck)

    def set_trump(self, suit):
        if suit not in SUITS:
            raise ValueError("Масть должна быть C, S, H или D")
        self.trump_suit = suit

    def set_known_hand(self, cards):
        cards = list(cards)
        if len(cards) != len(set(cards)):
            raise ValueError("В руке обнаружены повторяющиеся карты")
        if any(not is_valid_card(card) or card not in self._deck()
               for card in cards):
            raise ValueError("В руке есть карта, которой нет в выбранной колоде")
        if set(cards) & self.played_cards:
            raise ValueError("Карта не может одновременно быть на руке и сыгранной")
        self.known_hand = set(cards)

    def add_played_card(self, card):
        if not is_valid_card(card) or card not in self._deck():
            raise ValueError(f"Некорректная карта для колоды: {card}")
        if card in self.played_cards:
            return False
        if card in self.known_hand:
            self.known_hand.remove(card)
        self.played_cards.add(card)
        return True

    def mark_lead(self, suit):
        if suit not in SUITS:
            raise ValueError("Неизвестная масть")
        self.led_suits.add(suit)

    def unknown_cards(self):
        return self._deck() - self.known_hand - self.played_cards

    def unknown_jacks(self):
        return sorted(card for card in self.unknown_cards()
                      if _rank(card) == "J")

    def played_points(self):
        return sum(card_points(card) for card in self.played_cards)

    def legal_moves(self, hand=None, trick=None):
        """Return legal cards, applying follow-suit and optional ace rule.

        `trick` is a list of (seat, card) entries already played this trick.
        The ace restriction is configurable because table variants may differ.
        """
        raw_hand = list(self.known_hand if hand is None else hand)
        if len(raw_hand) != len(set(raw_hand)):
            raise ValueError("В руке обнаружены повторяющиеся карты")
        hand = set(raw_hand)
        trick = list(trick or [])
        deck = self._deck()
        if any(not is_valid_card(card) or card not in deck for card in hand):
            raise ValueError("В руке есть некорректная карта")
        if trick:
            _validate_trick(trick, deck)
        if not trick:
            return sorted(hand)

        lead_suit = _suit(trick[0][1])
        following = {card for card in hand if _suit(card) == lead_suit}
        candidates = following if following else set(hand)

        if not following and self.ace_lead_restriction:
            candidates = {
                card for card in candidates
                if not (_rank(card) == "A"
                        and _suit(card) != lead_suit
                        and _suit(card) not in self.led_suits)
            }
        return sorted(candidates or (following if following else hand))

    def recommend_move(self, hand=None, trick=None, my_seat=0):
        """Return card, explanation, alternatives and a confidence note."""
        if self.trump_suit is None:
            raise ValueError("Сначала укажи козырную масть")
        if not isinstance(my_seat, int) or isinstance(my_seat, bool) or my_seat not in range(4):
            raise ValueError("Номер места должен быть от 0 до 3")

        hand = set(self.known_hand if hand is None else hand)
        trick = list(trick or [])
        legal = self.legal_moves(hand, trick)
        if not legal:
            raise ValueError("Нет доступных карт для хода")

        if not trick:
            def lead_score(card):
                rank = _rank(card)
                strength = 10 if rank == "J" else RANK_STRENGTH[rank]
                trump_bonus = 1 if _suit(card) == self.trump_suit else 0
                return strength + trump_bonus, card_points(card), card

            chosen = max(legal, key=lead_score)
            reason = (
                "Начало взятки: выбран сильный старший номинал. "
                "Неизвестные карты могут изменить результат."
            )
            return {
                "card": chosen,
                "reason": reason,
                "alternatives": [card for card in legal if card != chosen],
                "confidence": "низкая — скрытые карты неизвестны",
            }

        lead_suit = _suit(trick[0][1])
        current_winner = trick_winner(trick, self.trump_suit)
        partner_winning = (
            current_winner is not None
            and current_winner % 2 == my_seat % 2
        )
        trick_points = sum(card_points(card) for _, card in trick)
        current_card = next(card for seat, card in trick
                            if seat == current_winner)

        winning = [
            card for card in legal
            if card_beats(card, current_card, lead_suit, self.trump_suit)
        ]
        losing = [card for card in legal if card not in winning]

        def cost(card):
            if _rank(card) == "J":
                return 100 + JACK_STRENGTH[_suit(card)] * 10
            if _suit(card) == self.trump_suit:
                return 30 + RANK_STRENGTH[_rank(card)]
            return RANK_STRENGTH[_rank(card)]

        if partner_winning:
            chosen = min(legal, key=lambda card: (card_points(card), cost(card)))
            reason = (
                "Партнёр пока выигрывает взятку: разумно не перебивать "
                "его без необходимости и сохранить сильную карту."
            )
        elif winning and (trick_points >= 10 or len(trick) == 3):
            chosen = min(winning, key=lambda card: (cost(card), -card_points(card)))
            reason = (
                "Взятка сейчас у соперника и в ней есть ценность либо это "
                "последний ход: выбран самый дешёвый выигрывающий вариант."
            )
        elif losing:
            chosen = min(losing, key=lambda card: (card_points(card), cost(card)))
            reason = (
                "Пока нет достаточной причины тратить сильную карту: "
                "выбран недорогой проигрывающий ход."
            )
        elif winning:
            chosen = min(winning, key=lambda card: (cost(card), -card_points(card)))
            reason = (
                "Другого безопасного варианта нет: выбран самый экономный "
                "ход, который перебивает текущую карту."
            )
        else:
            chosen = min(legal, key=lambda card: (card_points(card), cost(card)))
            reason = "Выбран самый экономный из доступных легальных ходов."

        return {
            "card": chosen,
            "reason": reason,
            "alternatives": [card for card in legal if card != chosen],
            "confidence": "эвристическая оценка — карты соперников скрыты",
        }

    def hints(self):
        unknown = self.unknown_cards()
        lines = [
            f"Известно сыгранных карт: {len(self.played_cards)}.",
            f"Очков в сыгранных картах: {self.played_points()}.",
            f"Неизвестно местонахождение карт: {len(unknown)}.",
            "Неизвестные карты не приписываются конкретному игроку.",
        ]
        if self.trump_suit:
            symbol = {"C": "♣", "S": "♠", "H": "♥", "D": "♦"}[self.trump_suit]
            possible = sum(
                1 for card in unknown
                if _suit(card) == self.trump_suit or _rank(card) == "J"
            )
            lines.append(f"Козырь {symbol}; неизвестных козырей/валетов: {possible}.")
        else:
            lines.append("Козырная масть ещё не указана.")
        jacks = self.unknown_jacks()
        lines.append("Неизвестные валеты: " + (", ".join(jacks) if jacks else "не осталось"))
        return lines

    def reset(self):
        self.trump_suit = None
        self.known_hand.clear()
        self.played_cards.clear()
        self.led_suits.clear()
