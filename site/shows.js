const GLYPHS = "abcdefhknrstuvxz0123456789+=*/<>?!%&";
const CURSOR = "|";
const DAY = 86400;

const pick = (letters) => letters[Math.floor(Math.random() * letters.length)];
const isBlank = (letter) => letter === " " || letter === "\n";
const type = (text, wait) => ({ text, wait });
const clear = (look = "") => ({ look, note: "", spots: [], wait: 0 });

function say(note, spots = [], columns = 0) {
  return { note, spots, columns, wait: 1600 + note.length * 45 };
}

function withCursor(text) {
  const start = text.lastIndexOf("\n") + 1;
  return `${text.slice(0, start)} ${text.slice(start)}${CURSOR}`;
}

function* typed(text, { speed = 110, from = 0 } = {}) {
  for (let count = from; count < text.length; count += 1) {
    yield type(withCursor(text.slice(0, count)), speed);
  }
  yield type(text, speed);
}

function* erased(text, to = 0, speed = 60) {
  for (let count = text.length - 1; count >= to; count -= 1) {
    yield type(withCursor(text.slice(0, count)), speed);
  }
}

function* replaced(before, after, keep = 0) {
  yield { note: "", spots: [], wait: 400 };
  yield* erased(before, keep);
  yield* typed(after, { from: keep });
}

function* decoded(text, { steps = 12, wait = 45 } = {}) {
  for (let step = 0; step < steps; step += 1) {
    const settled = (text.length * step) / steps;
    const letters = [...text].map((letter, index) =>
      index < settled || isBlank(letter) ? letter : pick(GLYPHS),
    );
    yield type(letters.join(""), wait);
  }
  yield type(text, wait);
}

function* title(text) {
  yield* decoded(text, { steps: 24, wait: 55 });
}

function* whisper(text) {
  yield type("", Math.random() * 900);
  yield* typed(text, { speed: 60 });
  while (true) {
    yield type(text, 300 + Math.random() * 700);
    yield* decoded(text, { steps: 8 });
  }
}

function* playground(text) {
  yield* typed(text, { speed: 24 });
}

function* secrets(text) {
  const all = text.length;
  yield clear("plain");
  yield* typed(text);
  yield say("This is a password for code. Right now, anyone watching can read it.", [[0, all]], all);
  yield say("The font notices the sk- at the start. Many keys begin that way.", [[0, 3]], all);
  yield { ...say("So it covers everything that follows.", [[3, all]], all), kind: "cover" };
  yield { look: "", spots: [], wait: 1200 };
  yield say("This is live. Delete one letter and it is too short to be a key.");
  yield* erased(text, all - 3, 700);
  yield { wait: 1200 };
  yield* typed(text, { speed: 500, from: all - 3 });
  yield say("Long enough again, so it is covered again.", [[3, all]], all);
  yield say("Only the drawing changes. Copy the line and you still get the real key.");
}

function* math(text) {
  yield clear();
  yield* typed(text.slice(0, -1), { speed: 260 });
  yield say("So far this is plain text, and both lines look the same.", [[0, 4]], 4);
  yield type(text, 500);
  yield say("Type the equals sign and the font draws the answer.", [[5, 7]], 7);
  yield say("Nobody typed 84. The line above holds the very same text.", [[5, 7]], 7);
  yield* replaced(text, "12*9=", 3);
  yield say("Change a number and the answer changes with it.", [[5, 8]], 8);
  yield* replaced("12*9=", "365*24=");
  yield say("The hours in a year, worked out by a font file.", [[7, 11]], 11);
  yield* replaced("365*24=", "96/8=");
  yield say("It can add, subtract and divide too.", [[5, 7]], 7);
}

function* dates(text) {
  const columns = 30;
  yield clear();
  yield* typed(text.slice(0, -1), { speed: 200 });
  yield say("Computers write time as seconds counted from January 1, 1970.");
  yield type(text, 500);
  yield say("At the tenth digit, the font knows this is a moment in time.", [[0, 10]], columns);
  yield say("It works out the day and writes it next to the number.", [[13, 23]], columns);
  yield say("Then the hour and minute. The Z means UTC, the shared world clock.", [[24, 30]], columns);
  yield { ...say("Add 86,400 seconds and you land on the next day.", [[13, 23]], columns), wait: 1500 };
  for (let day = 1; day <= 6; day += 1) yield type(String(Number(text) + day * DAY), 800);
  yield { ...say("And this is right now.", [[13, 30]], columns), wait: 0 };
  for (let second = 0; second < 8; second += 1) {
    yield type(String(Math.floor(Date.now() / 1000)), 1000);
  }
}

function* brackets(text) {
  const columns = text.length;
  const pairs = [[[1, 2], [12, 13]], [[3, 4], [11, 12]], [[5, 6], [10, 11]], [[7, 8], [9, 10]]];
  yield clear("quiet");
  yield* typed(text, { speed: 140 });
  yield say("Which bracket closes which? You would have to count.");
  yield { look: "one", ...say("The first one closes all the way at the end.", pairs[0], columns) };
  yield { look: "two", ...say("The next pair sits inside it, in a new color.", pairs[1], columns) };
  yield { look: "", ...say("And so on, all the way to the middle.", [...pairs[2], ...pairs[3]], columns) };
  yield type(`${text})`, 300);
  yield say("One too many? It turns gray, because it has no partner.", [[13, 14]], columns + 1);
}

function* hidden(text) {
  const clean = text.replace("\u200b", "");
  yield clear("plain");
  yield* typed(clean);
  yield { text, wait: 0 };
  yield say("Two names. Look as long as you like, you will not see a difference.");
  yield say("A computer does. Search for one and it will never find the other.");
  yield { look: "", ...say("The font shows why. Something is hiding right here.", [[2.5, 3.5]], 10) };
  yield say("It is called a zero width space. It is a real character with no width at all.", [[2.5, 3.5]], 10);
  yield { text: clean, ...say("Delete it, and now the two names really are the same.", [[0, 10]], 10) };
}

function* smells(text) {
  const fixme = "// FIXME: it crashes";
  const hack = "// HACK: do not touch";
  const leftover = 'console.log("test")';
  yield clear("quiet");
  yield* typed(text);
  yield say("A programmer leaves a note to finish this later, then forgets it.");
  yield { look: "", ...say("TODO means: I still have to do this. Now it is hard to scroll past.", [[3, 7]], text.length) };
  yield* replaced(text, fixme, 3);
  yield say("FIXME means: this part is broken, and someone knows it.", [[3, 8]], fixme.length);
  yield* replaced(fixme, hack, 3);
  yield say("HACK means: it works, but it was done in a hurry.", [[3, 7]], hack.length);
  yield* replaced(hack, leftover);
  yield say("It also catches test lines that customers should never get.", [[0, 11]], leftover.length);
}

function* once(text) {
  yield* typed(text, { speed: 130 });
  yield { wait: 6000 };
}

function* swatches(text) {
  const colors = [text, "#00c2a8", "#ffd400", "#ff9ec7"];
  yield* typed(text, { speed: 130 });
  for (const [index, color] of colors.entries()) {
    yield { wait: 1800 };
    yield* replaced(color, colors[(index + 1) % colors.length], 1);
  }
}

function looped(show) {
  return function* repeat(text) {
    while (true) {
      yield* show(text);
      yield { wait: 2500 };
    }
  };
}

export const shows = {
  title,
  whisper,
  playground,
  links: decoded,
  secrets: looped(secrets),
  math: looped(math),
  dates: looped(dates),
  brackets: looped(brackets),
  hidden: looped(hidden),
  smells: looped(smells),
  ink: looped(once),
  digits: looped(once),
  swatches: looped(swatches),
};
