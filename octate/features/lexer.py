from octate.glyphs import LETTERS, WORD
from octate.rules import TEXT_ONLY, only, rule, skip

DEEPEST = 15
QUOTES = {'"': "double", "'": "single", "`": "template"}
STRING_MODES = list(QUOTES.values())
COMMENT_MODES = ["line", "block"]
TAGS = ["open", "close", *STRING_MODES, "line", "block_open", "block_close"]
STRAY = "state.stray"


def state_name(mode, depth):
    return f"state.{mode}.{depth}"


def states(modes):
    return [state_name(mode, depth) for mode in modes for depth in range(DEEPEST + 1)]


def add(glyphs, rules):
    for tag in TAGS:
        glyphs.add_mark(f"tag.{tag}", "lexer")
    for state in [STRAY, *states(["code", *STRING_MODES, *COMMENT_MODES])]:
        glyphs.add_mark(state, "lexer")
    rules.sweep("tag tokens", TEXT_ONLY, tag_rules(glyphs, rules))
    rules.sweep("follow state", only("lexer"), state_rules(rules))


def tag_rules(glyphs, rules):
    def tagged(text, tag, before="", after=""):
        target = [glyphs.names(character) for character in text]
        last = target[-1][0]
        change = rules.expand({last: [last, f"tag.{tag}"]})
        return rule(target, {len(text) - 1: change}, sets(before), sets(after))

    def sets(characters):
        return [glyphs.names(characters)] if characters else []

    def ignored(text, before):
        return skip([glyphs.names(character) for character in text], [glyphs.names(before)])

    letters = glyphs.names(LETTERS)
    apostrophe = [glyphs.names("'")]
    special = glyphs.names("([{)]}\\/*#-" + "".join(QUOTES))
    return [
        skip([glyphs.names("\\"), special]),
        skip(apostrophe, [letters, letters], [letters]),
        skip(apostrophe, [glyphs.names("I")], [letters]),
        ignored("//", ":"),
        ignored("--", WORD),
        ignored("#", WORD),
        tagged("//", "line"),
        tagged("--", "line", after=" "),
        tagged("#", "line", after=" !#"),
        tagged("/*", "block_open"),
        tagged("*/", "block_close"),
        *(tagged(character, "open") for character in "([{"),
        *(tagged(character, "close") for character in ")]}"),
        *(tagged(quote, mode) for quote, mode in QUOTES.items()),
    ]


def state_rules(rules):
    every_tag = [[f"tag.{tag}" for tag in TAGS]]

    def after_state(mode, depth):
        return rules.swap({f"tag.{tag}": next_state(mode, depth, tag) for tag in TAGS})

    known = [(mode, depth) for mode in transitions() for depth in range(DEEPEST + 1)]
    return [
        *(
            rule(every_tag, {0: after_state(mode, depth)}, [[state_name(mode, depth)]])
            for mode, depth in known
        ),
        rule(every_tag, {0: after_state("code", 0)}),
    ]


def transitions():
    from_code = {mode: mode for mode in STRING_MODES} | {"line": "line", "block_open": "block"}
    from_strings = {mode: {mode: "code"} for mode in STRING_MODES}
    return {"code": from_code, **from_strings, "line": {}, "block": {"block_close": "code"}}


def next_state(mode, depth, tag):
    if mode == "code" and tag in ("open", "close"):
        return state_after_bracket(depth, tag)
    return state_name(transitions()[mode].get(tag, mode), depth)


def state_after_bracket(depth, tag):
    if tag == "open":
        return state_name("code", min(depth + 1, DEEPEST))
    return state_name("code", depth - 1) if depth else STRAY
