"""Анализ неизвестных карт для Tatarin-AI."""

from math import comb
from rules import make_deck, normalize_card, card_points, JACK_ORDER


class GameAnalyzer:
    """Учитывает свою руку и сыгранные карты; не знает скрытые карты игроков."""

    def __init__(self, hand, played=None, deck_size=32, opponent_hand_size=8):
        if deck_size not in (28, 32):
            raise ValueError("Размер колоды должен быть 28 или 32.")
        self.deck = set(make_deck(include_sevens=(deck_size == 32)))
        self.hand = [normalize_card(c) for c in hand]
        self.played = [normalize_card(c) for c in (played or [])]
        if len(self.hand + self.played) != len(set(self.hand + self.played)):
            raise ValueError("Одна карта указана несколько раз.")
        if any(c not in self.deck for c in self.hand + self.played):
            raise ValueError("Карта не входит в выбранную колоду.")
        self.opponent_hand_size = self._check_size(opponent_hand_size)

    @staticmethod
    def _check_size(size):
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError("Размер руки должен быть целым числом не меньше нуля.")
        return size

    def unknown_cards(self):
        """Возвращает карты, не отмеченные ни в руке, ни среди сыгранных."""
        return sorted(self.deck - set(self.hand) - set(self.played))

    def probability_card_in_hand(self, card, hand_size=None):
        """Оценивает вероятность одной неизвестной карты у одного соперника."""
        card = normalize_card(card)
        unknown = self.unknown_cards()
        size = self._check_size(self.opponent_hand_size if hand_size is None else hand_size)
        if size > len(unknown):
            raise ValueError("Размер руки больше числа неизвестных карт.")
        return size / len(unknown) if card in unknown and unknown else 0.0

    def probability_any_jack(self, hand_size=None):
        """Вероятность хотя бы одного неизвестного валета в случайной руке соперника."""
        unknown = self.unknown_cards()
        size = self._check_size(self.opponent_hand_size if hand_size is None else hand_size)
        if size > len(unknown):
            raise ValueError("Размер руки больше числа неизвестных карт.")
        jacks = set(JACK_ORDER) & set(unknown)
        if not size or not jacks:
            return 0.0
        no_jacks = len(unknown) - len(jacks)
        if size > no_jacks:
            return 1.0
        return 1.0 - comb(no_jacks, size) / comb(len(unknown), size)

    def summary(self):
        """Формирует данные для отображения в приложении."""
        return {
            "deck_size": len(self.deck),
            "hand": list(self.hand),
            "played": list(self.played),
            "unknown": self.unknown_cards(),
            "hand_points": sum(card_points(c) for c in self.hand),
            "probability_any_jack": self.probability_any_jack(),
        }
