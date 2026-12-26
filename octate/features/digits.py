from octate.glyphs import DIGITS, GROUPS, WORD
from octate.rules import TEXT_ONLY, rule, skip

SHORTEST = 5


def add(glyphs, rules):
    rules.sweep("find long numbers", TEXT_ONLY, find_rules(glyphs, rules))
    rules.sweep_backward("count from the right", TEXT_ONLY, count_rules(glyphs))


def find_rules(glyphs, rules):
    digits = glyphs.names(DIGITS)
    blocked = [*glyphs.family(WORD + ".#"), *glyphs.with_role("swatch")]
    mark = {0: rules.swap({name: f"{name}.as.number" for name in digits})}
    return [
        rule([digits], mark, [glyphs.with_role("number")]),
        skip([digits], [blocked]),
        rule([digits], mark, after=[digits] * (SHORTEST - 1)),
    ]


def count_rules(glyphs):
    digits = glyphs.names(DIGITS)

    def become(role):
        return {f"{name}.as.number": f"{name}.as.{role}" for name in digits}

    def after_group(position):
        neighbor = glyphs.with_role(GROUPS[position])
        following = GROUPS[(position + 1) % len(GROUPS)]
        return rule([glyphs.with_role("number")], become(following), after=[neighbor])

    counted = [after_group(position) for position in range(len(GROUPS))]
    return [*counted, rule([glyphs.with_role("number")], become(GROUPS[0]))]
