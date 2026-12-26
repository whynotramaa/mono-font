const GLYPHS = "abcdefhknrstuvxz0123456789+=*/<>?!%&";
const HEX = "0123456789abcdef";
const DIGITS = "0123456789";
const CURSOR = "|";

const pick = (letters) => letters[Math.floor(Math.random() * letters.length)];
const isBlank = (letter) => letter === " " || letter === "\n";
const frame = (text, wait, look = "") => ({ text, wait, look });

function scrambled(text, letters, from = 0) {
  return [...text]
    .map((letter, index) => (index < from || isBlank(letter) ? letter : pick(letters)))
    .join("");
}

function* typed(text, { speed = 90, look = "", cursor = CURSOR } = {}) {
  const letters = [...text];
  for (let count = 0; count < letters.length; count += 1) {
    const line = letters.slice(0, count).join("");
    const start = line.lastIndexOf("\n") + 1;
    const pad = cursor && " ";
    yield frame(line.slice(0, start) + pad + line.slice(start) + cursor, speed, look);
  }
  yield frame(text, speed, look);
}

function* decoded(text, { letters = GLYPHS, steps = 12, wait = 45, look = "" } = {}) {
  for (let step = 0; step < steps; step += 1) {
    yield frame(scrambled(text, letters, (text.length * step) / steps), wait, look);
  }
  yield frame(text, wait, look);
}

function* glitched(from, to) {
  for (let step = 0; step < 6; step += 1) {
    yield frame(scrambled(step % 2 ? from : to, GLYPHS, step), 55, "glitch");
  }
  yield frame(to, 200, "glitch");
}

function* playground(text) {
  const others = [
    'go({at: [7]})\n"#00c2a8"\n// FIXME later\n365*24=',
    'if (ok) {a[0]}\n"#ffd400"\n// HACK it works\n99*99=',
  ];
  yield* typed(text, { speed: 75 });
  while (true) {
    for (const next of [...others, text]) {
      yield frame(null, 3200);
      yield* decoded(next, { steps: 18 });
    }
  }
}

function* brackets(text) {
  yield* typed(text, { speed: 160 });
  yield frame(text, 700);
  for (const step of ["([{a}])", "[{a}]", "{a}", "a", "{a}", "[{a}]", "([{a}])", text]) {
    yield frame(step, 170);
  }
}

function* ink(text) {
  yield* typed(text, { speed: 130 });
  yield frame(text, 900);
  yield* decoded('// "hi" yo');
  yield frame(null, 1100);
  yield* decoded(text);
}

function* smells(text) {
  yield* typed(text, { speed: 130 });
  yield frame(text, 800);
  yield* glitched(text, "HACK: nap");
  yield frame("HACK: nap", 900);
  yield* glitched("HACK: nap", text);
  yield frame(text, 0);
}

function* swatches(text) {
  for (let count = 0; count <= text.length; count += 9) {
    const hidden = [...text.slice(count)].map((letter) => (isBlank(letter) ? letter : " "));
    yield frame(text.slice(0, count) + hidden.join(""), 30);
  }
  const rows = text.split("\n").map((row) => row.split(" "));
  for (let turn = 1; turn <= rows[0].length; turn += 1) {
    const turned = rows.map((row) => [...row.slice(turn), ...row.slice(0, turn)].join(" "));
    yield frame(turned.join("\n"), 110);
  }
}

function* digits(text) {
  yield* typed(text, { speed: 170 });
  yield frame(text, 700);
  yield* decoded(text, { letters: DIGITS, steps: 20 });
}

function* secrets(text) {
  const start = text.indexOf("-") + 1;
  yield* typed(text, { speed: 70, look: "plain" });
  yield frame(text, 700, "plain");
  let current = text;
  for (const pattern of ["/", "×", "•"]) {
    for (let end = start; end < text.length; end += 2) {
      const size = Math.min(end + 2, text.length) - start;
      current = text.slice(0, start) + pattern.repeat(size) + current.slice(start + size);
      yield frame(current, 32, "plain");
    }
  }
  yield frame(text, 0);
}

function* math(text) {
  yield* typed(text, { speed: 200 });
  yield frame(text, 1000);
  for (const sum of ["12*34=", "56*78=", text]) {
    for (let step = 0; step < 9; step += 1) {
      yield frame(sum.replace(/\d/g, () => pick("123456789")), 80);
    }
    yield frame(sum, 1000);
  }
}

function* dates() {
  const hour = 3600;
  const now = () => Math.floor(Date.now() / 1000);
  yield* typed(String(now()), { speed: 130 });
  yield frame(null, 900);
  for (let step = 28; step >= 0; step -= 1) {
    yield frame(String(now() - step * step * 29 * hour), 60);
  }
  while (true) yield frame(String(now()), 1000);
}

function* hidden(text) {
  const clean = text.replace("\u200b", "");
  const mark = (place) => `${clean.slice(0, place)}\u200b${clean.slice(place)}`;
  yield* typed(clean, { speed: 170, cursor: "" });
  yield frame(clean, 900);
  yield frame(text, 350, "glitch");
  for (const place of [3, 4, 3, 2, 1, 2]) yield frame(mark(place), 140);
}

function* title(text) {
  yield* decoded(text, { steps: 24, wait: 55 });
}

function* whisper(text) {
  yield frame("", Math.random() * 900);
  yield* typed(text, { speed: 60, cursor: "" });
  while (true) {
    yield frame(text, 300 + Math.random() * 700);
    yield* decoded(text, { steps: 8 });
  }
}

export const shows = {
  title,
  whisper,
  playground,
  brackets,
  ink,
  smells,
  swatches,
  digits,
  secrets,
  math,
  dates,
  hidden,
  links: decoded,
};
