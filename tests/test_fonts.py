from hashlib import sha256
from itertools import combinations

import pytest

from octate.build import build_font, save
from octate.checks import problems
from octate.settings import load
from octate.shaper import Shaper

TEXT = 'f(a[1]) "x(" // TODO #ff5733 1048576 12*7= ghp_abcdefghijklmnop12 '
KEEPS_WIDTH = ["ss12", "ss13", "ss14", "ss15", "ss16", "ss17", "ss20"]


@pytest.mark.parametrize("font_key", load("fonts")["fonts"])
def test_font_passes_every_check(font_key, tmp_path):
    build = build_font(font_key)
    ttf, woff2 = tmp_path / "font.ttf", tmp_path / "font.woff2"
    save(build, ttf)
    save(build, woff2, web=True)
    assert problems(font_key, build, Shaper(build, ttf), ttf, woff2) == []


def test_default_look_matches_the_default_features(any_font):
    assert any_font.look(TEXT) == any_font.look(TEXT, load("fonts")["on_by_default"])


@pytest.mark.parametrize("tag", KEEPS_WIDTH)
def test_width_never_changes(any_font, tag):
    assert any_font.width(TEXT, [tag]) == any_font.width(TEXT, [])


def test_nothing_changes_when_everything_is_off(any_font):
    assert {role for _, role in any_font.look(TEXT, [])} == {"plain"}


@pytest.mark.parametrize("pair", list(combinations(load("fonts")["features"], 2)), ids="+".join)
def test_features_do_not_disturb_answers(calc, pair):
    both = calc.look("1766680000 12*7=", ["ss18", "ss19", *pair])
    shown = "".join(character for character, _ in both)
    assert shown == "1766680000 · 2025-12-25 16:26Z 12*7=84"


def test_same_input_gives_the_same_file(tmp_path):
    hashes = set()
    for name in ("one", "two"):
        save(build_font("mono"), tmp_path / name)
        hashes.add(sha256((tmp_path / name).read_bytes()).hexdigest())
    assert len(hashes) == 1
