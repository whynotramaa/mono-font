from datetime import date, timedelta
from itertools import product

from octate.features import numbers
from octate.glyphs import DIGITS, WORD
from octate.rules import TEXT_ONLY, only, rule, skip

VIEW = only("dates")
LENGTH = 10
MILLISECONDS_LENGTH = 13
LAST_SECOND = "4102444799"
FIRST_DAY = date(1968, 1, 1)
SHIFT = "0063158400"
DIVIDED_DIGITS = 8
DIVISIONS = {"hour": 36, "day": 24, "cycle": 1461}
DAYS_IN_CYCLE = DIVISIONS["cycle"]
LANES = [f"{name}.{kind}" for name in DIVISIONS for kind in ("count", "rest")]
LANE_WIDTH = len(LANES) + 1
SLOTS = [f"when.{index}" for index in range(10)]

ONES, TENS = 1, 2
CYCLE_DAY, CYCLES, HOUR, SECONDS_IN_HOUR = 3, 4, 5, 7
CYCLE_TENS = CYCLES + LANE_WIDTH


def look_back(glyphs, wanted):
    return numbers.look_back(glyphs, "dates", wanted)


def add(glyphs, rules):
    add_marks(glyphs)
    rules.sweep("find timestamps", TEXT_ONLY, find_rules(glyphs, rules))
    rules.sweep("make date room", VIEW, room_rules(glyphs, rules))
    rules.sweep_backward("shift to 1968", VIEW, shift_rules(glyphs))
    source, distance = [shifted([digit]) for digit in range(10)], 1
    for name, divisor in DIVISIONS.items():
        rules.sweep(f"{name}: copy digits", VIEW, copy_rules(glyphs, rules, name, source, distance))
        divide(rules, name, divisor)
        source, distance = [[f"{name}.count.{digit}"] for digit in range(10)], 2
    rules.sweep("fill date", VIEW, answer_rules(glyphs, rules))
    rules.sweep("show date", VIEW, show_rules(glyphs, rules))


def add_marks(glyphs):
    glyphs.add_mark("start", "dates", *DIVISIONS)
    names = [
        *(f"stamp.{index}.{digit}" for index in range(LENGTH) for digit in range(10)),
        *shifted(range(10)),
        "ending",
        *SLOTS,
        *(f"date.{digit}" for digit in range(10)),
    ]
    for name in names:
        glyphs.add_mark(name, "dates")
    for division, divisor in DIVISIONS.items():
        lane = [*count_marks(division), f"{division}.rest", *copied(f"{division}.rest")]
        for name in [*lane, *(f"{division}.rest.{rest}" for rest in range(divisor))]:
            glyphs.add_mark(name, "dates", division)


def copied(lane):
    return [f"{lane}.digit.{digit}" for digit in range(10)]


def count_marks(name):
    lane = f"{name}.count"
    return [lane, *copied(lane), *(f"{lane}.{digit}" for digit in range(10))]


def find_rules(glyphs, rules):
    digits, word = glyphs.family(DIGITS), glyphs.family(WORD)
    target = [digits] * LENGTH
    extra = [digits] * (MILLISECONDS_LENGTH - LENGTH)
    seconds = stamp_actions(glyphs, rules, LENGTH)
    milliseconds = stamp_actions(glyphs, rules, MILLISECONDS_LENGTH)
    accepted = [[glyphs.family(part) for part in parts] for parts in accepted_digits()]
    return [
        skip([digits], [glyphs.family(WORD + ".,+")]),
        skip(target + extra, after=[word]),
        *(rule(parts + extra, milliseconds) for parts in accepted),
        skip(target, after=[word]),
        *(rule(parts, seconds) for parts in accepted),
    ]


def accepted_digits():
    found = [["123"] + [DIGITS] * (LENGTH - 1)]
    for index in range(1, LENGTH):
        smaller = DIGITS[: int(LAST_SECOND[index])]
        if smaller:
            found.append([*LAST_SECOND[:index], smaller, *[DIGITS] * (LENGTH - 1 - index)])
    return [*found, list(LAST_SECOND)]


def stamp_actions(glyphs, rules, length):
    def marks(index, digit):
        stamp = [f"stamp.{index}.{digit}"] if index < LENGTH else []
        ending = ["ending"] if index == length - 1 else []
        return [*stamp, *ending]

    def change(index):
        return rules.expand(
            {
                name: [name, *marks(index, digit)]
                for digit in DIGITS
                for name in glyphs.family(digit)
            }
        )

    return {index: change(index) for index in [*range(LENGTH), length - 1]}


def room_rules(glyphs, rules):
    change = {
        f"stamp.{index}.{digit}": [f"stamp.{index}.{digit}", *LANES]
        for index in range(DIVIDED_DIGITS)
        for digit in range(10)
    }
    change |= {f"stamp.0.{digit}": ["start", f"stamp.0.{digit}", *LANES] for digit in range(10)}
    change["ending"] = date_tail(glyphs)
    return [rule([list(change)], {0: rules.expand(change)})]


def date_tail(glyphs):
    template = " · 20..-..-.. ..:..Z"
    slots = iter(SLOTS)
    return [
        next(slots) if character == "." else numbers.shown(glyphs, character)
        for character in template
    ]


def shift_rules(glyphs):
    for index in reversed(range(LENGTH)):
        distance = LANE_WIDTH if index < DIVIDED_DIGITS else 1
        for carry in (1, 0):
            change = {}
            for digit in range(10):
                tens, ones = divmod(digit + int(SHIFT[index]) + carry, 10)
                change[f"stamp.{index}.{digit}"] = f"shifted.{ones}.{tens}"
            carried = [f"shifted.{digit}.1" for digit in range(10)]
            after = look_back(glyphs, {distance: carried})[::-1] if carry else []
            yield rule([list(change)], change, after=after)


def copy_rules(glyphs, rules, name, source, distance):
    return [
        rule(
            [[lane]],
            {0: rules.swap({lane: f"{lane}.digit.{digit}"})},
            look_back(glyphs, {place: marks}),
        )
        for place, lane in enumerate([f"{name}.count", f"{name}.rest"], start=distance)
        for digit, marks in enumerate(source)
    ]


def divide(rules, name, divisor):
    rules.sweep(f"{name}: remainders", only(name), remainder_rules(rules, name, divisor))
    rules.sweep(f"{name}: quotients", only(name), quotient_rules(rules, name, divisor))


def remainder_rules(rules, name, divisor):
    lane = f"{name}.rest"

    def remainder_rule(left, before):
        change = {
            mark: f"{lane}.{(left * 10 + digit) % divisor}"
            for digit, mark in enumerate(copied(lane))
        }
        return rule([list(change)], {0: rules.swap(change)}, before)

    between = count_marks(name)
    after_digit = [remainder_rule(left, [[f"{lane}.{left}"], between]) for left in range(divisor)]
    return [*after_digit, remainder_rule(0, [])]


def quotient_rules(rules, name, divisor):
    lane = f"{name}.count"
    same_answers = {}
    for left in range(divisor):
        answers = tuple((left * 10 + digit) // divisor for digit in range(10))
        same_answers.setdefault(answers, []).append(f"{name}.rest.{left}")

    def quotient_rule(answers, before):
        change = {
            mark: f"{lane}.{answer}" for mark, answer in zip(copied(lane), answers, strict=True)
        }
        return rule([list(change)], {0: rules.swap(change)}, before)

    after_digit = [quotient_rule(answers, [marks]) for answers, marks in same_answers.items()]
    first_digit = tuple(digit // divisor for digit in range(10))
    return [*after_digit, quotient_rule(first_digit, [])]


def answer_rules(glyphs, rules):
    def fill(slot, digit, wanted):
        distances = {slot + distance: marks for distance, marks in wanted.items()}
        change = rules.swap({SLOTS[slot]: f"date.{digit}"})
        return rule([[SLOTS[slot]]], {0: change}, look_back(glyphs, distances))

    parts = [*year_parts(), *day_parts(), *hour_parts(), *minute_parts()]
    return [fill(slot, digit, wanted) for slot, digit, wanted in parts]


def year_parts():
    for tens, ones, offset in product(range(4), range(10), range(4)):
        year = FIRST_DAY.year + 4 * (tens * 10 + ones) + offset
        if not 2001 <= year <= 2099:
            continue
        days = [
            f"cycle.rest.{day}"
            for day in range(DAYS_IN_CYCLE)
            if (FIRST_DAY + timedelta(day)).year - FIRST_DAY.year == offset
        ]
        wanted = {
            CYCLE_TENS: [f"cycle.count.{tens}"],
            CYCLES: [f"cycle.count.{ones}"],
            CYCLE_DAY: days,
        }
        yield 0, year // 10 % 10, wanted
        yield 1, year % 10, wanted


def day_parts():
    texts = {
        f"cycle.rest.{day}": (FIRST_DAY + timedelta(day)).strftime("%m%d")
        for day in range(DAYS_IN_CYCLE)
    }
    return digit_parts(texts, first_slot=2, distance=CYCLE_DAY)


def hour_parts():
    texts = {f"day.rest.{hour}": f"{hour:02}" for hour in range(DIVISIONS["day"])}
    return digit_parts(texts, first_slot=6, distance=HOUR)


def digit_parts(texts, first_slot, distance):
    found = {}
    for mark, text in texts.items():
        for offset, digit in enumerate(text):
            found.setdefault((first_slot + offset, digit), []).append(mark)
    return [(slot, digit, {distance: marks}) for (slot, digit), marks in found.items()]


def minute_parts():
    found = {}
    for hundreds, tens, ones in product(range(36), range(10), range(10)):
        minute = (hundreds * 100 + tens * 10 + ones) // 60
        for offset, digit in enumerate(f"{minute:02}"):
            found.setdefault((8 + offset, digit, hundreds, tens), []).append(ones)
    for (slot, digit, hundreds, tens), ones in found.items():
        wanted = {
            SECONDS_IN_HOUR: [f"hour.rest.{hundreds}"],
            TENS: shifted([tens]),
            ONES: shifted(ones),
        }
        yield slot, digit, wanted


def shifted(digits):
    return [f"shifted.{digit}.{carry}" for digit in digits for carry in (0, 1)]


def show_rules(glyphs, rules):
    change = {f"date.{digit}": name for digit, name in numbers.shown_digits(glyphs).items()}
    return [rule([list(change)], {0: rules.swap(change)})]
