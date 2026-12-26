from octate.glyphs import CELL, REDACTED, WORD, rectangle
from octate.rules import TEXT_ONLY, rule, skip
from octate.settings import load

BAR = "redacted.as.secret"


def add(glyphs, rules):
    glyphs.add_shape(BAR, rectangle(-30, -250, CELL + 30, 780), CELL)
    glyphs.roles[BAR] = (REDACTED, "secret")
    settings = load("secrets")
    token = glyphs.family(WORD + "-")
    word = glyphs.family(WORD)
    hide = {0: rules.swap({name: BAR for name in token})}
    enough = [token] * (settings["shortest_secret"] - 1)

    def after_prefix(prefix):
        before = [glyphs.family(character) for character in prefix]
        return [skip([token], [word, *before]), rule([token], hide, before, enough)]

    prefixes = [item for prefix in settings["prefixes"] for item in after_prefix(prefix)]
    rules.sweep("hide secrets", TEXT_ONLY, [rule([token], hide, [[BAR]]), *prefixes])
