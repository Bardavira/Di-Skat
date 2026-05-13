from app.domain.card import Card
from app.domain.hand import Hand

RANKS = ["7", "8", "9", "T", "J", "Q", "K", "A"]
SUITS = ["c", "s", "h", "d"]


def decode_card(n: int) -> Card:
    suit = SUITS[n // 8]
    rank = RANKS[n % 8]
    return Card(rank, suit)


def decode_hand(encoded_hand: list[int]) -> Hand:
    return Hand([decode_card(n) for n in encoded_hand])