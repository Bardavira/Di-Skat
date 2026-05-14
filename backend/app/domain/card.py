class Card:
    VALUES = {
        "A": 11,
        "T": 10,  # 10 → T
        "K": 4,
        "Q": 3,
        "J": 2,
        "9": 0,
        "8": 0,
        "7": 0,
    }

    def __init__(self, rank: str, suit: str):
        self.rank = rank  # "A", "T", "K", ...
        self.suit = suit  # "c", "s", "h", "d"
        self.value = self.VALUES[rank]

    def __repr__(self):
        return f"{self.rank}{self.suit}"


def from_string(s: str) -> "Card":
    return Card(rank=s[0], suit=s[1])