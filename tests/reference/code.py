import re

from octate.settings import load

STRINGS = "\"'`"
WORD = r"[A-Za-z0-9_]"
LETTER = r"[A-Za-z]"
TOKENS = re.compile(
    r"(?P<escape>\\[(\[{)\]}\\/*#\-\"'`])"
    rf"|(?P<apostrophe>(?:(?<={LETTER}{LETTER})|(?<=I))'(?={LETTER}))"
    rf"|(?P<plain>(?<=:)//|(?<={WORD})--|(?<={WORD})#)"
    r"|(?P<line>//|--(?= )|#(?=[ !#]))"
    r"|(?P<start>/\*)|(?P<end>\*/)"
    r"|(?P<open>[(\[{])|(?P<close>[)\]}])|(?P<quote>[\"'`])"
)


def tokens(text):
    return [(match.lastgroup, match.group(), match.start()) for match in TOKENS.finditer(text)]


def scan(text):
    mode, depth, opened = "code", 0, 0
    ink, brackets = [], {}
    for kind, value, start in tokens(text):
        if mode == "code" and kind in ("open", "close"):
            depth, brackets[start] = bracket(kind, depth)
        previous, mode = mode, next_mode(mode, kind, value)
        if previous == "code" and mode != "code":
            opened = start
        elif previous != "code" and mode == "code":
            ink.append((opened, start + len(value), previous))
    if mode != "code":
        ink.append((opened, len(text), mode))
    return ink, brackets


def bracket(kind, depth):
    if kind == "open":
        depth = min(depth + 1, 15)
        return depth, color(depth)
    return (depth - 1, color(depth)) if depth else (0, "stray")


def color(depth):
    return f"depth{(depth - 1) % 6 + 1}"


def next_mode(mode, kind, value):
    if mode == "code":
        openings = {"line": "line", "start": "block", "quote": value}
        return openings.get(kind, "code")
    ends = kind == "end" if mode == "block" else kind == "quote" and value == mode
    return "code" if ends else mode


def brackets(text):
    _, found = scan(text)
    return [(character, found.get(index, "plain")) for index, character in enumerate(text)]


def ink(text):
    roles = ["plain"] * len(text)
    for start, end, mode in scan(text)[0]:
        role = "string" if mode in STRINGS else "comment"
        roles[start:end] = [role] * (end - start)
    return list(zip(text, roles, strict=True))


def smells(text):
    settings = load("smells")
    keywords = sorted(settings["notes"] + settings["leftovers"], key=len, reverse=True)
    pattern = re.compile("|".join(f"(?:{bounded(keyword)})" for keyword in keywords))
    roles = ["plain"] * len(text)
    for match in pattern.finditer(text):
        end = match.start() + len(match.group().rstrip("("))
        roles[match.start() : end] = ["smell"] * (end - match.start())
        if match.group() in settings["notes"]:
            roles[match.end() :] = ["dim"] * (len(text) - match.end())
            break
    return list(zip(text, roles, strict=True))


def bounded(keyword):
    return f"{edge(keyword[0], '<!')}{re.escape(keyword)}{edge(keyword[-1], '!')}"


def edge(character, look):
    if re.match(WORD, character):
        return f"(?{look}{WORD})"
    return f"(?{look}{re.escape(character)})" if character in "<=>|" else ""


def swatches(text):
    found = {}
    pattern = re.compile(
        r"(?<![A-Za-z0-9_&])#(?P<hex>[0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![A-Za-z0-9_-])"
    )
    for match in pattern.finditer(text):
        digits = match["hex"].lower()
        if digits.isdigit() and not re.search(r"[:(,='\"] ?$", text[: match.start()]):
            continue
        found[match.start()] = f"swatch.{rounded(digits)}"
    return [(character, found.get(index, "plain")) for index, character in enumerate(text)]


def rounded(digits):
    if len(digits) == 3:
        return digits
    return "".join(f"{round(int(digits[start : start + 2], 16) / 17):x}" for start in (0, 2, 4))


def secrets(text):
    settings = load("secrets")
    prefixes = "|".join(map(re.escape, settings["prefixes"]))
    shortest = settings["shortest_secret"]
    pattern = re.compile(rf"(?<!{WORD})(?:{prefixes})([A-Za-z0-9_-]{{{shortest},}})")
    found = [(character, "plain") for character in text]
    for match in pattern.finditer(text):
        start, end = match.span(1)
        found[start:end] = [("redacted", "secret")] * (end - start)
    return found


def digits(text):
    found = [(character, "plain") for character in text]
    for match in re.finditer(r"(?<![A-Za-z0-9_.#])[0-9]{5,}", text):
        for index in range(*match.span()):
            position = (match.end() - 1 - index) % 6
            found[index] = (text[index], f"group{position}")
    return found


def hidden(text):
    return [
        ("hidden", "warning") if ord(item) in (0x200B, 0x202E) else (item, "plain") for item in text
    ]
