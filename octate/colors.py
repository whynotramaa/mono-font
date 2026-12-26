from itertools import product

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib.tables.C_P_A_L_ import Color

from octate.features.swatches import HEX
from octate.glyphs import DRAWS_ITSELF
from octate.settings import load

WHITE = "#FFFFFF"
SWATCH_DARK_INK = "#111111"
PALE = 0.5


def color_name(role):
    aliases = {"group3": "group", "group4": "group", "group5": "group"}
    return aliases.get(role, role)


def add_colors(font, glyphs):
    settings = load("palettes")
    swatches = bool(glyphs.with_role("swatch"))
    names = list(settings["palettes"][0]["colors"])
    font["COLR"] = buildCOLR(color_layers(glyphs, names), version=0)
    font["CPAL"] = build_palettes(font, settings["palettes"], names, swatches)


def color_layers(glyphs, names):
    layers = {}
    for glyph, (base, role) in glyphs.roles.items():
        if role == "swatch":
            layers[glyph] = swatch_layers(glyph, len(names))
        elif color_name(role) in names and base != "space":
            layers[glyph] = [(outline(glyph, base), names.index(color_name(role)))]
    return layers


def outline(glyph, base):
    return glyph if base in DRAWS_ITSELF else base


def swatch_layers(glyph, first):
    levels = glyph.removeprefix("swatch.")
    ink = first + (1 if luminance(full_color(levels)) > PALE else 0)
    return [("square", first + 2 + int(levels, 16)), ("numbersign", ink)]


def full_color(levels):
    return "#" + "".join(level * 2 for level in levels)


def build_palettes(font, palettes, names, swatches):
    extra = [WHITE, SWATCH_DARK_INK, *map(full_color, product(HEX, repeat=3))] if swatches else []
    colors = [[palette["colors"][name] for name in names] + extra for palette in palettes]
    return buildCPAL(
        [
            [tuple(part / 255 for part in channels(color)) + (1.0,) for color in row]
            for row in colors
        ],
        paletteTypes=[1 if palette["background"] == "light" else 2 for palette in palettes],
        paletteLabels=[palette["name"] for palette in palettes],
        nameTable=font["name"],
    )


def channels(color):
    parsed = Color.fromHex(color)
    return parsed.red, parsed.green, parsed.blue


def luminance(color):
    red, green, blue = (linear(part / 255) for part in channels(color))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def linear(value):
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def contrast(first, second):
    lighter, darker = sorted((luminance(first), luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)
