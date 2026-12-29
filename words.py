
import random

WORD_BANK = {
    "easy": [
        "APPLE", "TIGER", "HOUSE", "WATER",
        "MANGO", "CHAIR", "PLANT", "BREAD"
    ],

    "medium": [
        "PYTHON", "LAPTOP", "GUITAR", "ROCKET",
        "JUNGLE", "CASTLE", "DRAGON", "PLANET"
    ],

    "hard": [
        "MYSTERY", "PHANTOM", "MONSTER", "VAMPIRE",
        "THUNDER", "WARRIOR", "CRYSTAL", "DUNGEON"
    ],

    "nightmare": [
        "NIGHTMARE", "SKELETON", "DARKNESS",
        "POSSESSION", "GRAVEYARD", "BLOODTHIRST"
    ],

    "hell": [
        "ABOMINATION", "CONDEMNATION",
        "RESURRECTION", "SUPERNATURAL",
        "INCARNATION", "IMMORTALITY"
    ]
}


def get_random_word(difficulty):
    difficulty = difficulty.lower()

    words = WORD_BANK.get(difficulty)

    if not words:
        difficulty = "easy"
        words = WORD_BANK[difficulty]

    return random.choice(words)
