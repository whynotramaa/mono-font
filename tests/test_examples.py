from pathlib import Path

import pytest
import yaml

GOLDEN = Path(__file__).parent / "golden"
CODE = yaml.safe_load((GOLDEN / "code.yaml").read_text())
ANSWERS = yaml.safe_load((GOLDEN / "answers.yaml").read_text())


def typed(shaper, text, tag):
    return "".join(character for character, _ in shaper.look(text, [tag]))


@pytest.mark.parametrize("case", CODE["cases"], ids=lambda case: case["name"])
def test_code(any_font, case):
    expected = [CODE["legend"][symbol] for symbol in case["look"]]
    assert [role for _, role in any_font.look(case["text"], case["tags"])] == expected


@pytest.mark.parametrize("text", ANSWERS["math"])
def test_math(calc, text):
    assert typed(calc, text, "ss18") == ANSWERS["math"][text]


@pytest.mark.parametrize("text", ANSWERS["dates"])
def test_dates(calc, text):
    assert typed(calc, text, "ss19") == ANSWERS["dates"][text]


def test_two_dates_on_one_line(calc):
    shown = typed(calc, "1766680000 1000000000", "ss19")
    assert shown == "1766680000 · 2025-12-25 16:26Z 1000000000 · 2001-09-09 01:46Z"


def test_answer_inside_a_comment(calc):
    look = calc.look("// 12*7= ok", ["ss13", "ss18"])
    assert look[8:] == [
        ("8", "result"),
        ("4", "result"),
        (" ", "comment"),
        ("o", "comment"),
        ("k", "comment"),
    ]


def test_text_after_a_swatch_keeps_its_color(any_font):
    look = any_font.look("// TODO #fff now", ["ss13", "ss14", "ss15"])
    assert look[8] == ("#", "swatch.fff")
    assert {role for _, role in look[9:]} == {"dim"}
