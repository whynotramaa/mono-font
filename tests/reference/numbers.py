import re
from datetime import UTC, datetime

EXPRESSION = re.compile(
    r"(?<![A-Za-z0-9_.,^%+\-−*×/÷])"
    r"(?<![A-Za-z0-9_)\]][+\-−*×/÷] )(?<![A-Za-z0-9_)\]] [+\-−*×/÷] )"
    r"([0-9]{1,4}) ?([+\-−*×/÷]) ?([0-9]{1,4}) ?=(?=$| (?![0-9]))"
)
STAMP = re.compile(r"(?<![A-Za-z0-9_.,+])([0-9]{10})([0-9]{3})?(?![A-Za-z0-9_])")
FIRST, LAST = 1_000_000_000, 4_102_444_799


def plain(text):
    return [(character, "plain") for character in text]


def insert(text, pattern, answer):
    found, position = [], 0
    for match in pattern.finditer(text):
        found += plain(text[position : match.end()]) + answer(match)
        position = match.end()
    return found + plain(text[position:])


def math(text):
    return insert(text, EXPRESSION, solve)


def solve(match):
    first, operator, second = int(match[1]), match[2], int(match[3])
    if operator in "/÷":
        return divide(first, second)
    results = {"+": first + second, "*": first * second, "×": first * second}
    return written(str(results.get(operator, first - second)))


def divide(first, second):
    if second == 0:
        return [("?", "error")]
    if second > 9:
        return []
    quotient, rest = divmod(first, second)
    return written(f"{quotient} r{rest}" if rest else str(quotient))


def written(text):
    return [(character, "result") for character in text]


def dates(text):
    return insert(text, STAMP, as_date)


def as_date(match):
    seconds = int(match[1])
    if not FIRST <= seconds <= LAST:
        return []
    return written(datetime.fromtimestamp(seconds, UTC).strftime(" · %Y-%m-%d %H:%MZ"))
