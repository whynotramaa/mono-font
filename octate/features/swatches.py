from itertools import product

from octate.glyphs import CELL, DIGITS, WORD, rounded_square
from octate.rules import TEXT_ONLY, rule, skip

HEX = "0123456789abcdef"
FORMS = {"short": 1, "long": 2}
CHANNELS = 3


def add(glyphs, rules):
    add_glyphs(glyphs)
    rules.sweep("find colors", TEXT_ONLY, find_rules(glyphs, rules))
    for channel in range(CHANNELS):
        rules.sweep(f"read channel {channel}", TEXT_ONLY, channel_rules(glyphs, rules, channel))


def add_glyphs(glyphs):
    width = glyphs.width_of("numbersign")
    glyphs.add_shape("square", rounded_square(20, -20, CELL - 20, 730, 90), CELL)
    for form in FORMS:
        for length in range(CHANNELS):
            for levels in product(HEX, repeat=length):
                name = hash_name(form, "".join(levels))
                glyphs.add_shape(name, glyphs.copy_of("numbersign"), width)
    for levels in product(HEX, repeat=CHANNELS):
        color = "".join(levels)
        glyphs.add_shape(hash_name(None, color), glyphs.copy_of("numbersign"), width)
        glyphs.roles[hash_name(None, color)] = ("numbersign", "swatch")


def hash_name(form, levels):
    return f"swatch.{levels}" if len(levels) == CHANNELS else f"hash.{form}.{levels}"


def find_rules(glyphs, rules):
    hashes = [glyphs.names("#")]
    digit = glyphs.names(DIGITS)
    hexes = glyphs.names(HEX + "ABCDEF")
    blocker = glyphs.names(WORD + "-")
    introducers = glyphs.names(":(,='\"")

    def find(form):
        return {0: rules.swap({"numbersign": hash_name(form, "")})}

    def of_length(length, form):
        return [
            skip(hashes, after=[hexes] * length + [blocker]),
            rule(hashes, find(form), [introducers], [digit] * length),
            rule(hashes, find(form), [introducers, glyphs.names(" ")], [digit] * length),
            skip(hashes, after=[digit] * length),
            rule(hashes, find(form), after=[hexes] * length),
        ]

    return [
        skip(hashes, [glyphs.names(WORD + "&")]),
        *of_length(8, "long"),
        *of_length(6, "long"),
        *of_length(3, "short"),
    ]


def channel_rules(glyphs, rules, channel):
    anything = glyphs.names(HEX + "ABCDEF")
    found = []
    for form, width in FORMS.items():
        known = ["".join(levels) for levels in product(HEX, repeat=channel)]
        target = [[hash_name(form, levels) for levels in known]]
        for level, digits in digit_patterns(width):
            change = rules.swap(
                {hash_name(form, levels): hash_name(form, levels + level) for levels in known}
            )
            after = [anything] * (channel * width) + [both_cases(glyphs, part) for part in digits]
            found.append(rule(target, {0: change}, after=after))
    return found


def both_cases(glyphs, digits):
    return sorted({name for digit in digits for name in glyphs.names(digit + digit.upper())})


def digit_patterns(width):
    if width == 1:
        return [(digit, [digit]) for digit in HEX]
    found = {}
    for high, low in product(HEX, repeat=2):
        found.setdefault((nearest_level(high + low), high), []).append(low)
    return [(level, [high, "".join(lows)]) for (level, high), lows in found.items()]


def nearest_level(pair):
    return HEX[(int(pair, 16) + 8) // 17]
