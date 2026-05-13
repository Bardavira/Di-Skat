# engine/trick.py
NULL_ORDER = ["7", "8", "9", "T", "J", "Q", "K", "A"]
TRICK_ORDER = ["7", "8", "9", "Q", "K", "T", "A"]
JACK_ORDER = ["c", "s", "h", "d"]


def resolve_trick(cards, game_type):
    # cards: [c0, c1, c2]
    points = sum(c.value for c in cards)

    # --- NULL ---
    if game_type == "n":
        lead_suit = cards[0].suit
        best_value = NULL_ORDER.index(cards[0].rank)

        best_index = 0

        for i in (1, 2):
            current_value = NULL_ORDER.index(cards[i].rank)
            if cards[i].suit != lead_suit:
                continue
            if current_value > best_value:
                best_index = i
                best_value = current_value

        return best_index, points

    # --- GRAND ---
    if game_type == "g":
        lead_suit = cards[0].suit

        best_index = 0

        # base strength (card 0)
        if cards[0].rank == "J":
            best_strength = (1, JACK_ORDER.index(cards[0].suit))
        else:
            best_strength = (0, TRICK_ORDER.index(cards[0].rank))

        for i in (1, 2):
            c = cards[i]

            if c.rank == "J":
                strength = (1, JACK_ORDER.index(c.suit))
            elif c.suit == lead_suit:
                strength = (0, TRICK_ORDER.index(c.rank))
            else:
                continue  # can’t win

            if strength > best_strength:
                best_strength = strength
                best_index = i

        return best_index, points

    # --- SUIT GAMES ---
    # game_type is "c", "s", "h", or "d"

    trump_suit = game_type
    lead_suit = cards[0].suit

    best_index = 0

    # base strength (card 0)
    if cards[0].rank == "J":
        best_strength = (2, JACK_ORDER.index(cards[0].suit))
    elif cards[0].suit == trump_suit:
        best_strength = (1, TRICK_ORDER.index(cards[0].rank))
    else:
        best_strength = (0, TRICK_ORDER.index(cards[0].rank))

    for i in (1, 2):
        c = cards[i]

        if c.rank == "J":
            strength = (2, JACK_ORDER.index(c.suit))
        elif c.suit == trump_suit:
            strength = (1, TRICK_ORDER.index(c.rank))
        elif c.suit == lead_suit:
            strength = (0, TRICK_ORDER.index(c.rank))
        else:
            continue

        if strength > best_strength:
            best_strength = strength
            best_index = i

    return best_index, points