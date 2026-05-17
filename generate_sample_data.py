"""One-off script: generate and upload sample Skat games to the running backend."""
import json
import random
import urllib.request

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJlM2JjZjg3YS1kY2U3LTQxMWYtOWJlMC0yYWUzNGUyNTUyZWQiLCJlbWFpbCI6ImFkbWluQHRoaXNza2F0LmNvbSIsImV4cCI6MTc3OTA2MTEzNH0.moKiHfVhQ0qYl7vIMm8-z_Dx6e7fNVcqO0qxvy3Tk8E"
BASE_URL = "http://localhost:8001/api/v1"

# All 32 Skat cards (suit*8 + rank)
ALL_CARDS = list(range(32))

# game type → (win_probability, is_null)
TYPES = [
    ("c", 0.65),
    ("s", 0.60),
    ("h", 0.70),
    ("d", 0.55),
    ("g", 0.75),
    ("n", 0.40),
]

def make_hands():
    """Return three non-overlapping 10-card hands from the 32-card deck."""
    deck = ALL_CARDS[:]
    random.shuffle(deck)
    # 2 skat cards are deck[30:] — not dealt
    return [sorted(deck[0:10]), sorted(deck[10:20]), sorted(deck[20:30])]

def make_game(game_id: str, game_type: str, win_prob: float, players: list[str]) -> dict:
    declarer = random.randint(0, 2)
    won = random.random() < win_prob
    hands = make_hands()
    declarer_hand = hands[declarer][:]  # simplified: no skat pickup
    return {
        "game_id": game_id,
        "players": players,
        "declarer": declarer,
        "bids": [18 if i == declarer else 0 for i in range(3)],
        "declarer_hand": declarer_hand,
        "hands": hands,
        "game": {"type": game_type},
        "result": {"won": won},
    }

def upload(games: list[dict]) -> dict:
    body = json.dumps(games).encode()
    req = urllib.request.Request(
        f"{BASE_URL}/games",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"},
        method="POST",
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())

random.seed(42)
players = ["Alice", "Bob", "Carol"]

games = []
for i in range(25):
    game_type, win_prob = random.choice(TYPES)
    games.append(make_game(f"SAMPLE-{i+1:03d}", game_type, win_prob, players))

result = upload(games)
print(f"Loaded: {len(result['loaded'])}  Errors: {len(result['errors'])}")
if result["errors"]:
    for e in result["errors"]:
        print(f"  Game {e['index']}: {e['message']}")
