from app.domain.card import Card, from_string


class Hand:
    SUIT_ORDER = {"c": 0, "s": 1, "h": 2, "d": 3}
    RANK_ORDER = {"A": 0, "T": 1, "K": 2, "Q": 3, "9": 4, "8": 5, "7": 6}
    JACK_ORDER = {"c": 0, "s": 1, "h": 2, "d": 3}

    def __init__(self, cards: list[Card]):
        self.cards = sorted(cards, key=self._sort_key)

    @classmethod
    def from_strings(cls, card_list: list[str]):
        return cls([from_string(c) for c in card_list])

    def _sort_key(self, card: Card):
        if card.rank == "J":
            return (0, self.JACK_ORDER[card.suit])
        return (1, self.SUIT_ORDER[card.suit], self.RANK_ORDER[card.rank])

    # --- Helpers ---

    def get_jacks(self):
        return [c for c in self.cards if c.rank == "J"]

    def get_suit(self, suit: str):
        return [c for c in self.cards if c.suit == suit and c.rank != "J"]

    def count_jacks(self):
        return len(self.get_jacks())

    def count_suit(self, suit: str):
        return len(self.get_suit(suit))

    def has_card(self, rank: str, suit: str):
        return any(c.rank == rank and c.suit == suit for c in self.cards)

    # --- Evaluation placeholder ---

    def evaluate(self):
        return {
            "clubs": evaluate_clubs(self),
            "spades": evaluate_spades(self),
            "hearts": evaluate_hearts(self),
            "diamonds": evaluate_diamonds(self),
            "grand": evaluate_grand(self),
            "null": evaluate_null(self),
        }

    def __repr__(self):
        return f"Hand({self.cards})"