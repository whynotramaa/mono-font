from octate.features.lexer import COMMENT_MODES, QUOTES, STRING_MODES, states
from octate.rules import rule, text_with


def add(glyphs, rules):
    found = [
        *keep_going(glyphs, rules, "string", STRING_MODES),
        *keep_going(glyphs, rules, "comment", COMMENT_MODES),
        *start_strings(glyphs, rules),
        *start_comments(glyphs, rules),
    ]
    rules.sweep("ink strings and comments", text_with("lexer"), found)


def paint(glyphs, rules, role):
    return {0: rules.swap(glyphs.painted(role))}


def keep_going(glyphs, rules, role, modes):
    inside = [*states(modes), *glyphs.with_role(role)]
    action = paint(glyphs, rules, role)
    swatches = glyphs.with_role("swatch")
    return [
        rule([glyphs.text], action, [inside]),
        *([rule([glyphs.text], action, [inside, swatches])] if swatches else []),
    ]


def start_strings(glyphs, rules):
    action = paint(glyphs, rules, "string")
    return [rule([glyphs.names("".join(QUOTES))], action, after=[states(STRING_MODES)])]


def start_comments(glyphs, rules):
    action = paint(glyphs, rules, "comment")
    line, block = states(["line"]), states(["block"])
    return [
        rule([glyphs.names("/")], action, after=[glyphs.names("/"), line]),
        rule([glyphs.names("-")], action, after=[glyphs.names("-"), line]),
        rule([glyphs.names("#")], action, after=[line]),
        rule([glyphs.names("/")], action, after=[glyphs.names("*"), block]),
    ]
