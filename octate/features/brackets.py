from octate.features.lexer import DEEPEST, STRAY, state_name
from octate.glyphs import BRACKET_COLORS, CLOSERS, OPENERS
from octate.rules import rule, text_with


def add(glyphs, rules):
    openers = [glyphs.names(OPENERS)]
    closers = [glyphs.names(CLOSERS)]

    def paint(role):
        return {0: rules.swap(glyphs.painted(role))}

    found = [rule(closers, paint("stray"), after=[[STRAY]])]
    for color in range(BRACKET_COLORS):
        role = paint(f"depth{color + 1}")
        depths = [depth for depth in range(1, DEEPEST + 1) if (depth - 1) % BRACKET_COLORS == color]
        opened = [state_name("code", depth) for depth in depths]
        closed = [state_name("code", depth - 1) for depth in depths]
        found += [rule(openers, role, after=[opened]), rule(closers, role, after=[closed])]
    rules.sweep("paint brackets", text_with("lexer"), found)
