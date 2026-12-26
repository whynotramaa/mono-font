import pytest

from octate.build import build_font, save
from octate.shaper import Shaper


@pytest.fixture(scope="session", params=["mono", "calc"])
def any_font(request, tmp_path_factory):
    return make_shaper(request.param, tmp_path_factory)


@pytest.fixture(scope="session")
def calc(tmp_path_factory):
    return make_shaper("calc", tmp_path_factory)


def make_shaper(font_key, tmp_path_factory):
    path = tmp_path_factory.mktemp(font_key) / "font.ttf"
    build = build_font(font_key)
    save(build, path)
    return Shaper(build, path)
