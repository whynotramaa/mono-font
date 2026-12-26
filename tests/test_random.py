import os
import random

import pytest

from tests.reference import code, numbers

CASES = int(os.environ.get("OCTATE_CASES", 20_000))
SEED = int(os.environ.get("OCTATE_SEED", 1))

CODE_PIECES = [*"()[]{}\"'`\\/*#-: aI1;", "//", "/*", "*/", "-- ", "# ", "don't", "https://x"]
SMELL_PIECES = ["TODO", "my", "S", " ", "print(", "print", "console.log", ".", "debugger", "=", "<"]
SMELL_PIECES += ["=======", "<<<<<<<", "@ts-ignore", "@", "# noqa", "dbg!", "é", "BUG", "BUG:"]
COLOR_PIECES = ["#", "f", "0", "3", "aB", "9c", "123", "ffffff", "-", " ", ": ", "(", "&", "g", ";"]
KEY_PIECES = [
    "ghp_",
    "sk-",
    "AKIA",
    "npm_",
    "x",
    "7",
    "_",
    "-",
    " ",
    ".",
    "abcdefgh",
    "AbCdEfGh1234",
]
DIGIT_PIECES = ["0", "12", "345", "6789", "1048576", ".", " ", "#", "x", ",", "-"]
HIDDEN_PIECES = ["a", " ", "\u200b", "(", "\u202e", "1"]


def pieces(options, most):
    return lambda dice: "".join(dice.choices(options, k=dice.randint(1, most)))


def sums(dice):
    def number():
        return str(dice.randrange(10 ** dice.randint(1, 5)))

    def space():
        return dice.choice(["", "", "", " "])

    start = dice.choice(["", "", "x = ", "a", "-", "1+", "1 + ", "// ", "(", "f, "])
    end = dice.choice(["", "", "", " ", " 5", "=", " and 2+2="])
    middle = f"{number()}{space()}{dice.choice('+-*/×÷−x')}{space()}{number()}{space()}="
    return start + middle + end


def stamps(dice):
    edges = [999_999_999, 1_000_000_000, 4_102_444_799, 4_102_444_800, 1_709_164_800]
    seconds = dice.choice([dice.choice(edges), *[dice.randrange(900_000_000, 4_300_000_000)] * 9])
    extra = dice.choice(["", "", "", "123", "12", "x", ".5", " 1766680000", ","])
    return dice.choice(["", "", "t=", "a", "-", "(", "."]) + str(seconds) + extra


CHECKS = {
    "brackets": ("ss12", code.brackets, pieces(CODE_PIECES, 24)),
    "ink": ("ss13", code.ink, pieces(CODE_PIECES, 24)),
    "smells": ("ss14", code.smells, pieces(SMELL_PIECES, 9)),
    "swatches": ("ss15", code.swatches, pieces(COLOR_PIECES, 9)),
    "digits": ("ss16", code.digits, pieces(DIGIT_PIECES, 7)),
    "secrets": ("ss17", code.secrets, pieces(KEY_PIECES, 9)),
    "math": ("ss18", numbers.math, sums),
    "dates": ("ss19", numbers.dates, stamps),
    "hidden": ("ss20", code.hidden, pieces(HIDDEN_PIECES, 9)),
}


@pytest.mark.parametrize("name", CHECKS)
def test_font_matches_plain_python(calc, name):
    tag, expected, make_text = CHECKS[name]
    dice = random.Random(SEED)
    for _ in range(CASES):
        text = make_text(dice)
        assert calc.look(text, [tag]) == expected(text), repr(text)
