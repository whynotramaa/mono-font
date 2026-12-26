from sigil.glyphs import CELL, WORD
from sigil.rules import TEXT_ONLY, rule, skip
from sigil.settings import load

DOT = "dot.as.secret"


def add(glyphs, rules):
    glyphs.add_shape(DOT, glyphs.copy_of(glyphs.name("•")), CELL)
    glyphs.roles[DOT] = (glyphs.name("•"), "secret")
    settings = load("secrets")
    token = glyphs.family(WORD + "-")
    word = glyphs.family(WORD)
    hide = {0: rules.swap({name: DOT for name in token})}
    enough = [token] * (settings["shortest_secret"] - 1)

    def after_prefix(prefix):
        before = [glyphs.family(character) for character in prefix]
        return [skip([token], [word, *before]), rule([token], hide, before, enough)]

    prefixes = [item for prefix in settings["prefixes"] for item in after_prefix(prefix)]
    rules.sweep("hide secrets", TEXT_ONLY, [rule([token], hide, [[DOT]]), *prefixes])
