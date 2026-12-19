"""Core card and deal rules for Tatar AI / Belka HD Helper.

Cards use C=clubs, S=spades, H=hearts, D=diamonds.
All four jacks are permanent trumps. Jack strength:
CJ > SJ > HJ > DJ.
"""

RANKS = ("7", "8", "9", "J", "Q", "K", "10", "A")
SUITS = ("C", "S", "H", "D")

CARD_POINTS = {
    "7": 0,
    "8": 0,
    "9": 0,
    "J": 2,
    "Q": 3,
    "K": 4,
    "10": 10,
    "A": 11,
}

# Ordered from weakest to strongest.
JACK_ORDER_WEAK_TO_STRONG = ("D", "H", "S", "C")
JACK_STRENGTH = {"D": 1, "H": 2, "S": 3, "C": 4}

# Non-jack rank order used for comparing cards within a suit.
RANK_STRENGTH = {
    "7": 1,
    "8": 2,
    "9": 3,
    "Q": 4,
    "K": 5,
    "10": 6,
    "A": 7,
}


def make_deck():
    """Return the standard 32-card deck."""
    return [f"{suit}{rank}" for suit in SUITS for rank in RANKS]


def make_deck_28():
    """Return the 28-card variant without sevens."""
    return [card for card in make_deck() if card[1:] != "7"]


def is_valid_card(card):
    """Check whether a card label such as 'CA' or 'DJ' is valid."""
    return (
        isinstance(card, str)
        and len(card) >= 2
        and card[0] in SUITS
        and card[1:] in RANKS
    )


def card_points(card):
    """Return the card's deal points."""
    if not is_valid_card(card):
        raise ValueError(f"Некорректная карта: {card}")
    return CARD_POINTS[card[1:]]


def total_card_points(cards):
    """Return the total deal points in an iterable of cards."""
    cards = list(cards)
    if any(not is_valid_card(card) for card in cards):
        raise ValueError("В списке есть некорректная карта")
    if len(cards) != len(set(cards)):
        raise ValueError("В списке есть повторяющиеся карты")
    return sum(card_points(card) for card in cards)


def jack_strength(card):
    """Return strength of a jack; reject non-jack cards."""
    if not is_valid_card(card) or card[1:] != "J":
        raise ValueError("Ожидался валет: CJ, SJ, HJ или DJ")
    return JACK_STRENGTH[card[0]]


def classify_deal(team_a, team_b):
    """Classify a deal where both teams' card points total 120.

    Existing scoring behavior is intentionally preserved:
    60:60 is eggs; 120:0 is Belka; otherwise the winning team
    receives 1 or 2 party points according to the previous rule.
    """
    if (
        not isinstance(team_a, int)
        or isinstance(team_a, bool)
        or not isinstance(team_b, int)
        or isinstance(team_b, bool)
    ):
        raise ValueError("Очки должны быть целыми числами")

    if not (0 <= team_a <= 120 and 0 <= team_b <= 120):
        raise ValueError("Очки каждой команды должны быть от 0 до 120")

    if team_a + team_b != 120:
        raise ValueError("Очки обеих команд должны в сумме составлять 120")

    if team_a == 60 and team_b == 60:
        return {
            "kind": "eggs",
            "winner": None,
            "party_points": 0,
            "message": "Яйца: счёт 60:60. Очки партии не начисляются.",
        }

    if team_a == 120 or team_b == 120:
        winner = "A" if team_a == 120 else "B"
        return {
            "kind": "belka",
            "winner": winner,
            "party_points": None,
            "message": (
                f"Белка: команда {winner} набрала 120 очков. "
                "Завершение или продолжение партии — по договорённости."
            ),
        }

    winner = "A" if team_a > team_b else "B"
    winning_score = max(team_a, team_b)
    party_points = 1 if winning_score <= 90 else 2
    return {
        "kind": "normal",
        "winner": winner,
        "party_points": party_points,
        "message": (
            f"Команда {winner} выиграла раздачу и получает "
            f"{party_points} очко партии."
        ),
    }


def rescue_reached(opponent_points, threshold=30):
    """Check whether opponent points are below the agreed threshold."""
    if threshold not in (30, 31):
        raise ValueError("Порог Спаса должен быть 30 или 31")
    if (
        not isinstance(opponent_points, int)
        or isinstance(opponent_points, bool)
        or not 0 <= opponent_points <= 120
    ):
        raise ValueError("Очки должны быть целым числом от 0 до 120")
    return opponent_points < threshold
