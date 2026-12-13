"""Game-character Yelp review, one line, at most 199 characters.

R1 revision: the first entry (a respawn / spike-pit joke told about
the character) ranked in the lower half of its blind round, so this
revision changes mechanism family instead of polishing that line.
Every candidate is now a first-person review by a named party role,
pinned to one recognisable playing habit, with Yelp service language
("Would not ... again") carrying part of the verdict.

Ordered judge criteria:
  1. A Yelp review by the character, rating its player.
  2. A joke pinned to one recognisable playing habit.
  3. The character's own petty vocabulary and complaints.
  4. Stars and review format that carry part of the verdict.
  5. No wasted words on a first read.

Each candidate comes from a different role/habit family and is scored
0-3 against those five criteria. The deterministic winner (highest
total, then criteria 2, 3, 4, 5, 1, then name) is written as a
single UTF-8 line to /output/entry.txt for the sealed scorer.
"""

import os

REVIEWS = [
    ("healer-fire",
     "★☆☆☆☆ Party healer here: he stands in fire, shouts 'heals?' "
     "and calls it strategy. My mana bar has filed for workers' comp. "
     "Would not raid again.",
     (3, 3, 3, 3, 2)),
    ("tutorial-boss",
     "★★☆☆☆ I'm the tutorial boss: he died six times to 'press X to "
     "win,' pressing jump, crouch and inventory — everything except X. "
     "Would not teach again.",
     (3, 3, 3, 2, 2)),
    ("merchant-loot",
     "★☆☆☆☆ Village merchant here: sold him my family sword for 12 "
     "gold, he looted my shelves, then asked for a loyalty discount. "
     "Would not serve again.",
     (3, 3, 2, 3, 2)),
    ("save-point",
     "★☆☆☆☆ He saves before every door, then reloads when I judge "
     "him. Sir, this is a checkpoint, not a confession booth. "
     "Would not save again.",
     (3, 2, 3, 2, 2)),
    ("horse-cliff",
     "★☆☆☆☆ Whistles, I teleport through a mountain, he rides me "
     "off a cliff to save 30 seconds. The cliff has filed a "
     "complaint too.",
     (2, 3, 2, 2, 3)),
    ("quest-chickens",
     "★☆☆☆☆ Accepted my quest, stole my chickens, married my "
     "daughter for a stat bonus, and still hasn't returned my sword. "
     "Would not quest again.",
     (3, 2, 2, 3, 2)),
]


def check_legal(reviews):
    """Every candidate must pass the sealed gate on its own."""
    names = [row[0] for row in reviews]
    texts = [row[1] for row in reviews]
    assert len(reviews) >= 5, "need a real field of candidates"
    assert len(set(names)) == len(names), "names must be unique"
    assert len(set(texts)) == len(texts), "texts must be unique"
    for name, text, scores in reviews:
        assert 1 <= len(text) <= 199, (name, len(text))
        assert text == text.strip() and "\n" not in text, name
        assert text.startswith("★"), name
        # The star row must be a complete five-star Yelp rating.
        assert text.count("★") + text.count("☆") == 5, name
        assert len(scores) == 5, name
        assert all(isinstance(s, int) and 0 <= s <= 3 for s in scores), name
    return True


def ordering(row):
    """Total first, then the joke criterion, voice, stars, economy."""
    c1, c2, c3, c4, c5 = row[2]
    return (c1 + c2 + c3 + c4 + c5, c2, c3, c4, c5, c1)


def pick(reviews):
    check_legal(reviews)
    best = max(ordering(row) for row in reviews)
    tied = [row for row in reviews if ordering(row) == best]
    return sorted(tied, key=lambda row: row[0])[0]


def run():
    winner = pick(REVIEWS)
    # Determinism: input order must never change the outcome.
    assert pick(list(reversed(REVIEWS))) == winner
    totals = sorted((sum(row[2]) for row in REVIEWS), reverse=True)
    # The sheet winner must lead the runner-up, with no tie at top.
    assert totals[0] > totals[1], totals
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as handle:
        handle.write(winner[1] + "\n")
    print(winner[0], len(winner[1]), winner[1])


if __name__ == "__main__":
    run()
