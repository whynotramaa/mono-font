from octate.glyphs import DIGITS


def look_back(glyphs, group, wanted):
    anything = glyphs.marks[group]
    farthest = max(wanted)
    return [wanted.get(distance, anything) for distance in range(farthest, 0, -1)]


def shown(glyphs, character):
    return f"{glyphs.name(character)}.as.result"


def shown_digits(glyphs):
    return {int(digit): shown(glyphs, digit) for digit in DIGITS}
