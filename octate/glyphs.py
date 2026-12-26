from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import Glyph

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
DIGITS = "0123456789"
WORD = LETTERS + DIGITS + "_"
OPENERS = "([{"
CLOSERS = ")]}"
HIDDEN = (
    "\u00ad\u200b\u200e\u200f\u2060\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\ufeff"
)

HIDDEN_NAME = "hidden"
HIDDEN_WARNING = "hidden.as.warning"
REDACTED = "redacted"
DRAWS_ITSELF = [HIDDEN_NAME, REDACTED]

BRACKET_COLORS = 6
CELL = 612
MARK_CLASS = 3
BASE_CLASS = 1

DEPTHS = [f"depth{number}" for number in range(1, BRACKET_COLORS + 1)]
GROUPS = [f"group{number}" for number in range(6)]
TEXT_ROLES = ["string", "comment", "smell", "dim"]
RESULT_CHARACTERS = DIGITS + "-: ·rZ"


class GlyphBook:
    def __init__(self, font):
        self.font = font
        self.by_character = font.getBestCmap()
        self.classes = font["GDEF"].table.GlyphClassDef.classDefs
        self.order = list(font.getGlyphOrder())
        self.roles = {}
        self.families = {}
        self.marks = {}
        self.shapes = {}
        self.widths = {}
        self._add_hidden_character()
        self.text = [name for name in self.order if self._is_text(name)]
        self._add_all_roles()

    def _is_text(self, name):
        return name != ".notdef" and self.classes.get(name) != MARK_CLASS

    def _add_hidden_character(self):
        self.add_shape(HIDDEN_NAME, Glyph(), 0)
        for table in self.font["cmap"].tables:
            if table.isUnicode():
                table.cmap.update({ord(character): HIDDEN_NAME for character in HIDDEN})
        self.by_character = self.font.getBestCmap()

    def _add_all_roles(self):
        for role in TEXT_ROLES:
            self.add_roles(self.text, role)
        for role in [*DEPTHS, "stray"]:
            self.add_roles(self.names(OPENERS + CLOSERS), role)
        for role in ["number", *GROUPS]:
            self.add_roles(self.names(DIGITS), role)
        self._add_hidden_warning()
        self.add_roles(self.names(RESULT_CHARACTERS), "result")
        self.add_roles(self.names("?"), "error")

    def _add_hidden_warning(self):
        self.add_shape(HIDDEN_WARNING, rectangle(-30, -120, 30, 800), 0)
        self.roles[HIDDEN_WARNING] = (HIDDEN_NAME, "warning")

    def add_shape(self, name, shape, width):
        self.order.append(name)
        self.shapes[name] = shape
        self.widths[name] = width
        self.classes[name] = BASE_CLASS

    def add_roles(self, names, role):
        for base in names:
            variant = f"{base}.as.{role}"
            self.add_shape(variant, self.copy_of(base), self.width_of(base))
            self.roles[variant] = (base, role)
            self.families.setdefault(base, [base]).append(variant)

    def add_mark(self, name, *groups):
        self.add_shape(name, Glyph(), 0)
        self.classes[name] = MARK_CLASS
        for group in groups:
            self.marks.setdefault(group, []).append(name)

    def width_of(self, name):
        return self.widths.get(name) if name in self.widths else self.font["hmtx"][name][0]

    def copy_of(self, base):
        if base in self.shapes or self.font["glyf"][base].numberOfContours == 0:
            return Glyph()
        pen = TTGlyphPen({base: None})
        pen.addComponent(base, (1, 0, 0, 1, 0, 0))
        return pen.glyph()

    def name(self, character):
        return self.by_character[ord(character)]

    def names(self, characters):
        return [self.name(character) for character in characters]

    def family(self, characters):
        return [variant for name in self.names(characters) for variant in self.variants(name)]

    def variants(self, name):
        return self.families.get(name, [name])

    def all_variants(self):
        return [variant for name in self.text for variant in self.variants(name)]

    def with_role(self, role):
        return [name for name, (_, given) in self.roles.items() if given == role]

    def painted(self, role):
        return {
            variant: f"{base}.as.{role}"
            for base in self.text
            if f"{base}.as.{role}" in self.roles
            for variant in self.variants(base)
        }

    def install(self):
        self.font.setGlyphOrder(self.order)
        for name, shape in self.shapes.items():
            self.font["glyf"].glyphs[name] = shape
            self.font["hmtx"].metrics[name] = (self.widths[name], 0)
        for name in self.text:
            self.classes.setdefault(name, BASE_CLASS)
        self.font["glyf"].glyphOrder = self.order


def rectangle(left, bottom, right, top):
    pen = TTGlyphPen(None)
    pen.moveTo((left, bottom))
    pen.lineTo((left, top))
    pen.lineTo((right, top))
    pen.lineTo((right, bottom))
    pen.closePath()
    return pen.glyph()


def rounded_square(left, bottom, right, top, radius):
    pen = TTGlyphPen(None)
    pen.moveTo((left, bottom + radius))
    pen.lineTo((left, top - radius))
    pen.qCurveTo((left, top), (left + radius, top))
    pen.lineTo((right - radius, top))
    pen.qCurveTo((right, top), (right, top - radius))
    pen.lineTo((right, bottom + radius))
    pen.qCurveTo((right, bottom), (right - radius, bottom))
    pen.lineTo((left + radius, bottom))
    pen.qCurveTo((left, bottom), (left, bottom + radius))
    pen.closePath()
    return pen.glyph()
