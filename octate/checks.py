import time

import ots

from octate.colors import contrast
from octate.settings import load

SAMPLE = 'const total = add(12, [3, 4]); // TODO tidy #ff5733 "text" '


def problems(font_key, build, shaper, ttf, woff2):
    return [
        *too_big(font_key, build, woff2),
        *too_slow(shaper),
        *hard_to_read(),
        *rejected_by_browsers(ttf),
    ]


def too_big(font_key, build, woff2):
    limits = load("fonts")["limits"]
    budget = load("fonts")["fonts"][font_key]["max_kilobytes"]
    measured = {
        "glyphs": (len(build.glyphs.order), limits["glyphs"]),
        "sweeps": (len(build.rules.sweeps), limits["sweeps"]),
        "kilobytes": (woff2.stat().st_size / 1000, budget),
    }
    return [
        f"{name}: {value} is over the limit of {limit}"
        for name, (value, limit) in measured.items()
        if value > limit
    ]


def milliseconds_per_1000_characters(shaper, tags=None):
    text = (SAMPLE * 20)[:1000]
    times = []
    for _ in range(5):
        start = time.perf_counter()
        shaper.shape(text, tags)
        times.append((time.perf_counter() - start) * 1000)
    return min(times)


def too_slow(shaper):
    limit = load("fonts")["limits"]["milliseconds_per_1000_characters"]
    spent = milliseconds_per_1000_characters(shaper)
    return [f"shaping took {spent:.1f} ms, over the limit of {limit}"] if spent > limit else []


def hard_to_read():
    settings = load("palettes")
    return [
        f"{palette['name']} {name}: contrast {contrast(color, background):.2f} is under {floor}"
        for index, palette in enumerate(settings["palettes"])
        for name, color in palette["colors"].items()
        for background, floor in readable_on(settings, index, palette, name)
        if contrast(color, background) < floor
    ]


def readable_on(settings, index, palette, name):
    floors, backgrounds = settings["contrast"], settings["backgrounds"]
    floor = floors["quiet"] if name in settings["quiet_colors"] else floors["normal"]
    wanted = [(backgrounds[palette["background"]], floor)]
    if index == 0:
        wanted.append((backgrounds["dark"], floors["first_palette_on_dark"]))
    return wanted


def rejected_by_browsers(path):
    result = ots.sanitize(path, capture_output=True)
    return [] if result.returncode == 0 else [result.stderr.decode()]
