from app.domain.hand import Hand
from app.domain.card import Card
from app.utils.decoder import decode_hand

RANKS = ["7", "8", "9", "T", "J", "Q", "K", "A"]
SUITS = ["c", "s", "h", "d"]


def decode_card(n: int):
    suit = SUITS[n // 8]
    rank = RANKS[n % 8]
    return Card(rank, suit)


def decode_hand(encoded_hand: list[int]) -> Hand:
    return Hand([decode_card(n) for n in encoded_hand])


class Game:
    def __init__(self, data: dict):
        self.id = data["game_id"]
        self.players = data["players"]
        self.declarer = data["declarer"]

        self.bids = data["bids"]

        # decode all hands
        self.hands = [decode_hand(h) for h in data["hands"]]

        # declarer final hand (after skat / announce)
        self.declarer_hand = decode_hand(data["declarer_hand"])

        self.game = data["game"]
        self.result = data["result"]

    # --- helpers ---

    def get_declarer_hand(self) -> Hand:
        return self.declarer_hand

    def get_player_hand(self, idx: int) -> Hand:
        return self.hands[idx]

    def is_null(self):
        return self.game["type"] == "null"

    def declarer_won(self):
        return self.result["won"]

    def __repr__(self):
        return f"Game(id={self.id}, type={self.game['type']})"