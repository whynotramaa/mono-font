from sigil.glyphs import HIDDEN_NAME, HIDDEN_WARNING
from sigil.rules import TEXT_ONLY, rule


def add(glyphs, rules):
    reveal = rules.swap({HIDDEN_NAME: HIDDEN_WARNING})
    rules.sweep("reveal hidden characters", TEXT_ONLY, [rule([[HIDDEN_NAME]], {0: reveal})])
