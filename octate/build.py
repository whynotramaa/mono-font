import os
from dataclasses import dataclass
from importlib import import_module

from fontTools.ttLib import TTFont

from octate.colors import add_colors
from octate.glyphs import GlyphBook
from octate.rules import RuleBook
from octate.settings import ROOT, groups_for, load
from octate.tables import add_features, add_lookups

ORDER = [
    "swatches",
    "lexer",
    "ink",
    "brackets",
    "smells",
    "hidden",
    "secrets",
    "digits",
    "math",
    "dates",
]
FIXED_TIME = 1766620800
SECONDS_FROM_1904_TO_1970 = 2082844800


@dataclass
class Build:
    font: TTFont
    glyphs: GlyphBook
    rules: RuleBook


def build_font(font_key):
    font = TTFont(ROOT / load("fonts")["source"], recalcTimestamp=False)
    glyphs, rules = GlyphBook(font), RuleBook()
    wanted = groups_for(font_key)
    for group in filter(wanted.__contains__, ORDER):
        rules.group = group
        import_module(f"octate.features.{group}").add(glyphs, rules)
    glyphs.install()
    sweeps = add_lookups(font, glyphs, rules)
    register_features(font, font_key, rules, sweeps)
    add_colors(font, glyphs)
    set_names(font, load("fonts")["fonts"][font_key])
    return Build(font, glyphs, rules)


def register_features(font, font_key, rules, sweeps):
    settings = load("fonts")
    known = settings["features"]

    def lookups(tags):
        groups = {group for tag in tags for group in known[tag]["groups"]}
        return [
            index
            for index, sweep in zip(sweeps, rules.sweeps, strict=True)
            if sweep.group in groups
        ]

    chosen = settings["fonts"][font_key]["features"]
    by_tag = {tag: lookups([tag]) for tag in chosen}
    by_tag["calt"] = lookups(settings["on_by_default"])
    add_features(font, by_tag, {tag: known[tag]["name"] for tag in chosen})


def set_names(font, settings):
    version = load("fonts")["version"]
    names = font["name"]
    copyright_line = (
        f"{names.getDebugName(0)}. Copyright 2026 whynotramaa, for the Octate additions."
    )
    replacements = {
        0: copyright_line,
        1: settings["family"],
        3: f"{version};{settings['file']}",
        4: f"{settings['family']} Regular",
        5: f"Version {version}",
        6: settings["file"],
    }
    for name_id, text in replacements.items():
        names.removeNames(nameID=name_id)
        names.setName(text, name_id, 3, 1, 0x409)
    font["head"].fontRevision = float(version)
    font["head"].created = font["head"].modified = build_time() + SECONDS_FROM_1904_TO_1970


def build_time():
    return int(os.environ.get("SOURCE_DATE_EPOCH", FIXED_TIME))


def save(build, path, web=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    build.font["post"].formatType = 3.0
    build.font.flavor = "woff2" if web else None
    build.font.save(path, reorderTables=True)
    build.font.flavor = None
