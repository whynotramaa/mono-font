import os

import uharfbuzz as hb

from octate.glyphs import HIDDEN_NAME, MARK_CLASS

SHAPERS = list(filter(None, [os.environ.get("OCTATE_SHAPER")])) or None


class Shaper:
    def __init__(self, build, path):
        self.build = build
        self.order = build.glyphs.order
        self.font = hb.Font(hb.Face(path.read_bytes()))
        self.characters = {
            name: chr(code)
            for code, name in sorted(build.glyphs.by_character.items(), reverse=True)
        }
        self.characters[HIDDEN_NAME] = HIDDEN_NAME

    def shape(self, text, tags=None):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        chosen = {} if tags is None else {"calt": False, **dict.fromkeys(tags, True)}
        hb.shape(self.font, buffer, chosen, shapers=SHAPERS)
        return buffer

    def look(self, text, tags=None):
        infos = self.shape(text, tags).glyph_infos
        names = [self.order[info.codepoint] for info in infos]
        return [self.describe(name) for name in names if self.is_visible(name)]

    def is_visible(self, name):
        return self.build.glyphs.classes.get(name) != MARK_CLASS

    def describe(self, name):
        base, role = self.build.glyphs.roles.get(name, (name, "plain"))
        if role == "swatch":
            role = name
        return self.characters.get(base, base), role

    def width(self, text, tags=None):
        return sum(position.x_advance for position in self.shape(text, tags).glyph_positions)
