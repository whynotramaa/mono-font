from itertools import product

from octate.features import numbers
from octate.glyphs import DIGITS, WORD
from octate.rules import TEXT_ONLY, only, rule, skip, text_with

VIEW = only("math")
LENGTH = 4
OPERATORS = {"add": "+", "subtract": "-−", "multiply": "*×", "divide": "/÷"}
LARGEST_SUM = LENGTH * 81 + 36
LARGEST_CARRY = LARGEST_SUM // 10


def add(glyphs, rules):
    plans = [Add(), Subtract(), Multiply(), Divide()]
    add_marks(glyphs, plans)
    rules.sweep("find equals signs", TEXT_ONLY, equals_rules(glyphs, rules))
    rules.sweep("find sums", text_with("equals"), expression_rules(glyphs, rules))
    rules.sweep("make room", VIEW, [item for plan in plans for item in room(glyphs, rules, plan)])
    columns = [plan for plan in plans if plan.steps]
    rules.sweep("read first number", VIEW, each(read_first, columns, glyphs, rules))
    rules.sweep("read second number", VIEW, each(read_second, columns, glyphs, rules))
    rules.sweep("add up columns", VIEW, sum_rules(rules))
    rules.sweep("read division", VIEW, division_input(glyphs, rules))
    rules.sweep("divide", VIEW, division_rules(rules))
    rules.sweep(
        "fill answer", VIEW, [item for plan in plans for item in plan.answer(glyphs, rules)]
    )
    rules.sweep("drop leading zeros", VIEW, zero_rules(rules))
    rules.sweep("show answer", VIEW, show_rules(glyphs, rules))


def look_back(glyphs, wanted):
    return numbers.look_back(glyphs, "math", wanted)


def each(make_rules, plans, glyphs, rules):
    return [item for plan in plans for item in make_rules(glyphs, rules, plan)]


class ColumnPlan:
    def __init__(self, columns, combine):
        self.steps = {}
        self.cells = []
        self.closes = []
        self.add_columns(columns, combine)

    def add_columns(self, columns, combine):
        for pairs in columns:
            for first, second in pairs:
                position = len(self.cells)
                self.steps[position] = (first, second, combine)
                self.cells.append(f"step.{self.name}.{position}")
            self.close()
        self.cells.append("part.0")
        self.close()

    def close(self):
        self.closes.append(len(self.cells))
        self.cells.append("close")

    def slots(self):
        return [f"slot.{self.name}.{index}" for index in reversed(range(self.length))]

    def distance_to_close(self, index, slot_position):
        return len(self.cells) - self.closes[index] + slot_position

    def answer(self, glyphs, rules):
        return [
            rule(
                [[f"slot.{self.name}.{index}"]],
                {0: rules.swap({f"slot.{self.name}.{index}": f"show.{digit}"})},
                look_back(
                    glyphs,
                    {self.distance_to_close(index, self.length - 1 - index): column_with(digit)},
                ),
            )
            for index in range(self.length)
            for digit in range(10)
        ]


class Add(ColumnPlan):
    name = "add"
    length = LENGTH + 1

    def __init__(self):
        columns = [[(column, column)] for column in range(LENGTH)]
        super().__init__(columns, lambda first, second: first + second)


class Multiply(ColumnPlan):
    name = "multiply"
    length = LENGTH * 2

    def __init__(self):
        places = list(product(range(LENGTH), repeat=2))
        columns = [
            [pair for pair in places if sum(pair) == column] for column in range(self.length - 1)
        ]
        super().__init__(columns, lambda first, second: first * second)


class Subtract(ColumnPlan):
    name = "subtract"
    length = LENGTH

    def __init__(self):
        columns = [[(column, column)] for column in range(LENGTH)]
        super().__init__(columns[:1], lambda first, second: first + 10 - second)
        del self.cells[-2:], self.closes[-1]
        self.add_columns(columns[1:], lambda first, second: first + 9 - second)
        self.cells.append("reset")
        self.second_run = len(self.closes)
        self.add_columns(columns, lambda first, second: first + 9 - second)

    def slots(self):
        return ["slot.subtract.sign", *super().slots()]

    def answer(self, glyphs, rules):
        return [*self.sign(glyphs, rules), *self.digits(glyphs, rules)]

    def sign(self, glyphs, rules):
        before = look_back(glyphs, {self.distance_to_close(LENGTH, 0): column_with(0)})
        change = rules.swap({"slot.subtract.sign": "show.minus"})
        return [rule([["slot.subtract.sign"]], {0: change}, before)]

    def digits(self, glyphs, rules):
        return [
            self.digit_rule(glyphs, rules, index, digit, is_positive)
            for index in range(LENGTH)
            for digit in range(10)
            for is_positive in (True, False)
        ]

    def digit_rule(self, glyphs, rules, index, digit, is_positive):
        slot = f"slot.subtract.{index}"
        position = LENGTH - index
        source = index if is_positive else index + self.second_run
        found = digit if is_positive else 9 - digit
        wanted = {
            self.distance_to_close(LENGTH, position): column_with(int(is_positive)),
            self.distance_to_close(source, position): column_with(found),
        }
        return rule([[slot]], {0: rules.swap({slot: f"show.{digit}"})}, look_back(glyphs, wanted))


class Divide:
    name = "divide"
    steps = {}
    cells = ["divisor", *(f"digit.{index}" for index in reversed(range(LENGTH)))]

    def slots(self):
        quotient = [f"slot.divide.{index}" for index in reversed(range(LENGTH))]
        return [*quotient, "slot.divide.space", "slot.divide.r", "slot.divide.rest"]

    def answer(self, glyphs, rules):
        return [*self.quotient(glyphs, rules), *self.remainder(glyphs, rules)]

    def quotient(self, glyphs, rules):
        found = []
        for index, digit in product(range(LENGTH), range(10)):
            slot = f"slot.divide.{index}"
            cells = [f"left.{by}.{rest}.{digit}" for by, rest in divisions()]
            change = rules.swap({slot: f"show.{digit}"})
            found.append(rule([[slot]], {0: change}, look_back(glyphs, {LENGTH: cells})))
        return found

    def remainder(self, glyphs, rules):
        found = []
        for rest in range(1, 9):
            cells = [
                f"left.{by}.{rest}.{digit}" for by in range(rest + 1, 10) for digit in range(10)
            ]
            pieces = {"space": "space", "r": "r", "rest": rest}
            for offset, (slot, piece) in enumerate(pieces.items(), start=LENGTH + 1):
                change = rules.swap({f"slot.divide.{slot}": f"show.{piece}"})
                before = look_back(glyphs, {offset: cells})
                found.append(rule([[f"slot.divide.{slot}"]], {0: change}, before))
        return found


def divisions():
    return [(by, rest) for by in range(1, 10) for rest in range(by)]


def column_with(digit):
    return [f"column.{digit}.{carry}" for carry in range(LARGEST_CARRY + 1)]


def add_marks(glyphs, plans):
    glyphs.add_mark("equals", "equals", "math")
    names = [
        *(f"number.{digit}" for digit in range(10)),
        *(f"operator.{name}" for name in OPERATORS),
        *(f"part.{value}" for value in range(82)),
        *(f"sum.{value}" for value in range(LARGEST_SUM + 1)),
        *(f"column.{digit}.{carry}" for digit in range(10) for carry in range(LARGEST_CARRY + 1)),
        *(f"left.{by}.{rest}.{digit}" for by, rest in divisions() for digit in range(10)),
        *(f"dividend.{digit}" for digit in range(10)),
        *(f"show.{piece}" for piece in [*range(10), "minus", "space", "r"]),
        "close",
        "reset",
    ]
    for plan in plans:
        names += [cell for cell in plan.cells if cell not in names]
        names += plan.slots()
        names += [held(plan, step, digit) for step in plan.steps for digit in range(10)]
    for name in names:
        glyphs.add_mark(name, "math")


def held(plan, position, digit):
    return f"held.{plan.name}.{position}.{digit}"


def equals_rules(glyphs, rules):
    equals = [glyphs.family("=")]
    digits, space = glyphs.family(DIGITS), glyphs.family(" ")
    printed = [name for name in glyphs.all_variants() if name not in space]
    mark = {0: rules.expand({name: [name, "equals"] for name in equals[0]})}
    return [
        skip(equals, after=[printed]),
        skip(equals, after=[space, digits]),
        rule(equals, mark, [digits]),
        rule(equals, mark, [digits, space]),
    ]


def expression_rules(glyphs, rules):
    digits, space = glyphs.family(DIGITS), glyphs.family(" ")
    operators = glyphs.family("".join(OPERATORS.values()))
    operand = glyphs.family(WORD + ")]")
    blocked = [
        skip([digits], [glyphs.family(WORD + ".,^%")]),
        skip([digits], [operators]),
        skip([digits], [operand, operators, space]),
        skip([digits], [operand, space, operators, space]),
    ]
    lengths = range(1, LENGTH + 1)
    shapes = product(lengths, lengths, (0, 1), (0, 1), (0, 1))
    return [*blocked, *(expression_rule(glyphs, rules, shape) for shape in shapes)]


def expression_rule(glyphs, rules, shape):
    first, second, before_operator, after_operator, before_equals = shape
    digits, space = [glyphs.family(DIGITS)], [glyphs.family(" ")]
    operators = [glyphs.family("".join(OPERATORS.values()))]
    second_start = first + before_operator + 1 + after_operator
    target = [
        *(digits * first + space * before_operator + operators),
        *(space * after_operator + digits * second + space * before_equals),
    ]
    actions = {
        **digit_actions(glyphs, rules, 0, first),
        first + before_operator: mark_operator(glyphs, rules),
        **digit_actions(glyphs, rules, second_start, second),
    }
    return rule(target, actions, after=[glyphs.family("="), ["equals"]])


def digit_actions(glyphs, rules, start, length):
    padding = LENGTH - length
    lead = {start: mark_digit(glyphs, rules, padding)}
    return lead | {start + index: mark_digit(glyphs, rules, 0) for index in range(1, length)}


def mark_digit(glyphs, rules, padding):
    return rules.expand(
        {
            name: [name, *["number.0"] * padding, f"number.{digit}"]
            for digit in DIGITS
            for name in glyphs.family(digit)
        }
    )


def mark_operator(glyphs, rules):
    return rules.expand(
        {
            name: [name, f"operator.{operator}"]
            for operator, characters in OPERATORS.items()
            for name in glyphs.family(characters)
        }
    )


def room(glyphs, rules, plan):
    number = [[f"number.{digit}" for digit in range(10)]]
    before = [[f"operator.{plan.name}"], *number * LENGTH]
    if plan.name == "divide":
        zeros = [[f"operator.{plan.name}"], *[["number.0"]] * (LENGTH - 1)]
        by_zero = {0: rules.swap({"equals": f"{glyphs.name('?')}.as.error"})}
        yield rule([["equals"]], by_zero, [*zeros, ["number.0"]])
        before = [*zeros, number[0][1:]]
    yield rule([["equals"]], {0: rules.expand({"equals": [*plan.cells, *plan.slots()]})}, before)


def read_first(glyphs, rules, plan):
    for position, (first, _, _) in plan.steps.items():
        for digit in range(10):
            before = look_back(glyphs, {position + LENGTH + first + 2: [f"number.{digit}"]})
            change = {plan.cells[position]: held(plan, position, digit)}
            yield rule([[plan.cells[position]]], {0: rules.swap(change)}, before)


def read_second(glyphs, rules, plan):
    for position, (_, second, combine) in plan.steps.items():
        target = [[held(plan, position, first) for first in range(10)]]
        for digit in range(10):
            before = look_back(glyphs, {position + second + 1: [f"number.{digit}"]})
            parts = {
                held(plan, position, first): f"part.{combine(first, digit)}" for first in range(10)
            }
            yield rule(target, {0: rules.swap(parts)}, before)


def sum_rules(rules):
    parts = [f"part.{value}" for value in range(82)]

    def plus(start):
        values = {part: start + value for value, part in enumerate(parts)}
        return {part: f"sum.{total}" for part, total in values.items() if total <= LARGEST_SUM}

    def carry_on(total):
        closed = {"close": f"column.{total % 10}.{total // 10}"}
        change = plus(total) | closed
        return rule([[*plus(total), "close"]], {0: rules.swap(change)}, [[f"sum.{total}"]])

    def next_column(carry):
        before = [[f"column.{digit}.{carry}" for digit in range(10)]]
        return rule([parts], {0: rules.swap(plus(carry))}, before)

    return [
        *(carry_on(total) for total in range(LARGEST_SUM + 1)),
        *(next_column(carry) for carry in range(LARGEST_CARRY + 1)),
        rule([parts], {0: rules.swap(plus(0))}),
    ]


def division_input(glyphs, rules):
    for by in range(1, 10):
        change = rules.swap({"divisor": f"left.{by}.0.0"})
        yield rule([["divisor"]], {0: change}, [[f"number.{by}"]])
    for index, digit in product(range(LENGTH), range(10)):
        distance = (LENGTH - 1 - index) + 1 + LENGTH + 1 + index + 1
        before = look_back(glyphs, {distance: [f"number.{digit}"]})
        change = rules.swap({f"digit.{index}": f"dividend.{digit}"})
        yield rule([[f"digit.{index}"]], {0: change}, before)


def division_rules(rules):
    target = [[f"dividend.{digit}" for digit in range(10)]]
    for by, rest in divisions():
        change = {}
        for digit in range(10):
            quotient, left = divmod(rest * 10 + digit, by)
            change[f"dividend.{digit}"] = f"left.{by}.{left}.{quotient}"
        before = [[f"left.{by}.{rest}.{digit}" for digit in range(10)]]
        yield rule(target, {0: rules.swap(change)}, before)


def zero_rules(rules):
    digits = [f"show.{digit}" for digit in range(10)]
    drop = {0: rules.swap({"show.0": "reset"})}
    return [skip([["show.0"]], [digits]), rule([["show.0"]], drop, after=[digits])]


def show_rules(glyphs, rules):
    pieces = {**{digit: digit for digit in DIGITS}, "minus": "-", "space": " ", "r": "r"}
    change = {
        f"show.{piece}": numbers.shown(glyphs, character) for piece, character in pieces.items()
    }
    return [rule([list(change)], {0: rules.swap(change)})]
