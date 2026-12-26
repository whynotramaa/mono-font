import argparse
import sys

from octate.build import build_font, save
from octate.checks import milliseconds_per_1000_characters, problems
from octate.settings import ROOT, load
from octate.shaper import Shaper


def main():
    fonts = load("fonts")["fonts"]
    parser = argparse.ArgumentParser(prog="octate", description="Build the Octate fonts")
    parser.add_argument("--font", choices=fonts, action="append", help="build only this font")
    chosen = parser.parse_args().font or fonts
    found = [problem for font_key in chosen for problem in build_one(font_key, fonts[font_key])]
    for problem in found:
        print("Problem:", problem)
    sys.exit(1 if found else 0)


def build_one(font_key, settings):
    build = build_font(font_key)
    ttf = ROOT / "dist" / f"{settings['file']}.ttf"
    woff2 = ttf.with_suffix(".woff2")
    save(build, ttf)
    save(build, woff2, web=True)
    save(build, ROOT / "site" / "fonts" / woff2.name, web=True)
    shaper = Shaper(build, ttf)
    report(settings["family"], build, shaper, woff2)
    return problems(font_key, build, shaper, ttf, woff2)


def report(family, build, shaper, woff2):
    rules = sum(len(sweep.rules) for sweep in build.rules.sweeps)
    print(family)
    print(f"  size    {woff2.stat().st_size / 1000:.0f} KB")
    print(f"  glyphs  {len(build.glyphs.order)}")
    print(f"  sweeps  {len(build.rules.sweeps)}, using {len(build.rules.changes)} small tables")
    print(f"  rules   {rules}")
    print(f"  speed   {milliseconds_per_1000_characters(shaper):.2f} ms per 1000 characters")


if __name__ == "__main__":
    main()
