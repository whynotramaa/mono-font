from octate.glyphs import WORD
from octate.rules import TEXT_ONLY, rule, skip
from octate.settings import load

REPEATED = "<=>|"


def add(glyphs, rules):
    smells = load("smells")
    keywords = sorted(smells["notes"] + smells["leftovers"], key=len, reverse=True)
    found = [item for keyword in keywords for item in keyword_rules(glyphs, rules, keyword)]
    rules.sweep("find smells", TEXT_ONLY, found)
    rules.sweep("dim rest of line", TEXT_ONLY, dim_rules(glyphs, rules, smells["notes"]))


def edge(character):
    if character in WORD:
        return WORD
    return character if character in REPEATED else ""


def keyword_rules(glyphs, rules, keyword):
    target = [glyphs.family(character) for character in keyword]
    left, right = edge(keyword[0]), edge(keyword[-1])
    paint = rules.swap(glyphs.painted("smell"))
    name_length = len(keyword.rstrip("("))
    return [
        *([skip(target, before=[glyphs.family(left)])] if left else []),
        *([skip(target, after=[glyphs.family(right)])] if right else []),
        rule(target, {index: paint for index in range(name_length)}),
    ]


def dim_rules(glyphs, rules, notes):
    everything = [glyphs.all_variants()]
    dim = glyphs.with_role("dim")
    swatches = glyphs.with_role("swatch")
    paint = {0: rules.swap(glyphs.painted("dim"))}

    def smelly(keyword):
        return [[f"{name}.as.smell"] for name in glyphs.names(keyword)]

    return [
        rule(everything, paint, [dim]),
        *([rule(everything, paint, [dim, swatches])] if swatches else []),
        *(rule(everything, paint, smelly(keyword)) for keyword in notes),
    ]
