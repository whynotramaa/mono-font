from functools import cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


@cache
def load(name):
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text())


def groups_for(font_key):
    fonts = load("fonts")
    chosen = fonts["fonts"][font_key]["features"]
    return {group for tag in chosen for group in fonts["features"][tag]["groups"]}
