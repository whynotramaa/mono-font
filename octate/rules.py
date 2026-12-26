from dataclasses import dataclass

HIDE_BASES = 0x02
HIDE_LIGATURES = 0x04
HIDE_MARKS = 0x08
KEEP_ONE_MARK_GROUP = 0x10


@dataclass(frozen=True)
class View:
    flag: int
    mark_group: str | None = None


TEXT_ONLY = View(HIDE_MARKS)


def text_with(mark_group):
    return View(KEEP_ONE_MARK_GROUP, mark_group)


def only(mark_group):
    return View(HIDE_BASES | HIDE_LIGATURES | KEEP_ONE_MARK_GROUP, mark_group)


@dataclass(frozen=True)
class Rule:
    target: list
    actions: dict
    before: list
    after: list


@dataclass(frozen=True)
class Change:
    kind: str
    mapping: dict


@dataclass(frozen=True)
class Sweep:
    group: str
    name: str
    view: View
    rules: list
    backward: bool = False


def rule(target, actions=None, before=(), after=()):
    return Rule(list(target), actions or {}, list(before), list(after))


def skip(target, before=(), after=()):
    return rule(target, None, before, after)


class RuleBook:
    def __init__(self):
        self.changes = []
        self.sweeps = []
        self.group = None
        self._known = {}

    def swap(self, mapping):
        return self._remember("swap", mapping)

    def expand(self, mapping):
        return self._remember("expand", {name: tuple(parts) for name, parts in mapping.items()})

    def sweep(self, name, view, rules):
        self.sweeps.append(Sweep(self.group, name, view, list(rules)))

    def sweep_backward(self, name, view, rules):
        self.sweeps.append(Sweep(self.group, name, view, list(rules), backward=True))

    def _remember(self, kind, mapping):
        key = (kind, tuple(sorted(mapping.items())))
        if key not in self._known:
            self._known[key] = len(self.changes)
            self.changes.append(Change(kind, mapping))
        return self._known[key]
