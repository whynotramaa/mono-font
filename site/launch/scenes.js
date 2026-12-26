import { drawFalcon } from "./falcon.js";
import {
  along,
  clamp,
  easeIn,
  easeInOut,
  easeOut,
  mix,
  overshoot,
  ramp,
  randomFrom,
  spring,
} from "./motion.js";
import { createPen } from "./pen.js";
import { BEAT, FIRST_LINE, KEY, LENGTH, NAME, cues, typing } from "./timing.js";

const LETTER = 0.612;
const WIDTH = 1920;
const HEIGHT = 1080;
const PLAIN = '"calt" 0';

const feature = (name) => `"calt" 0, "${name}" 1`;
const centered = (letters, size) => (WIDTH - letters * LETTER * size) / 2;
const wingbeat = (time, speed = 15) => 0.25 + 0.75 * Math.sin(time * speed);

function typedSoFar(text, time) {
  const { start, speed } = typing.find((entry) => entry.text === text);
  return text.slice(0, clamp(Math.floor((time - start) * speed) + 1, 0, text.length));
}

function setStyle(element, styles) {
  for (const [name, value] of Object.entries(styles)) element.style.setProperty(name, value);
}

function createScene(stage, { ground, ink }) {
  const scene = document.createElement("section");
  const camera = document.createElement("div");
  scene.className = "scene";
  camera.className = "camera";
  setStyle(scene, { "--ground": ground, "--ink": ink });
  scene.append(camera);
  stage.append(scene);

  function add(kind) {
    const element = document.createElement("div");
    element.className = kind;
    camera.append(element);
    return element;
  }

  function code(size, look = "") {
    const element = add("code");
    setStyle(element, { "font-size": `${size}px`, "font-palette": look || "normal" });
    return (text, x, y, { features = PLAIN, scale = 1, turn = 0, show = 1, palette } = {}) => {
      if (element.textContent !== text) element.textContent = text;
      setStyle(element, {
        opacity: show,
        "font-feature-settings": features,
        transform: `translate(${x}px, ${y}px) translateY(-50%) rotate(${turn}rad) scale(${scale})`,
      });
      if (palette) element.style.setProperty("font-palette", palette);
    };
  }

  function voice(size, y) {
    const element = add("voice");
    const words = document.createElement("span");
    element.append(words);
    setStyle(element, {
      "font-size": `${size}px`,
      transform: `translateY(${y}px)`,
      overflow: "hidden",
    });
    return (text, time, start, end = LENGTH * 2) => {
      const rise = 1 - easeOut(ramp(time, start, start + 0.8));
      const leave = easeIn(ramp(time, end, end + 0.35));
      if (words.textContent !== text) words.textContent = text;
      words.style.transform = `translateY(${(rise - leave) * 115}%)`;
    };
  }

  function shape(color) {
    const element = add("shape");
    return ({ x, y, width, height, show = 1, tint = color }) =>
      setStyle(element, {
        opacity: show,
        width: `${width}px`,
        height: `${height}px`,
        background: tint,
        transform: `translate(${x}px, ${y}px)`,
      });
  }

  function look(x, y, zoom) {
    camera.style.transform = `translate(${WIDTH / 2}px, ${HEIGHT / 2}px) scale(${zoom}) translate(${-x}px, ${-y}px)`;
  }

  return { scene, code, voice, shape, look };
}

function openCircle(scene, x, y, amount) {
  scene.style.clipPath = `circle(${amount * 2300}px at ${x}px ${y}px)`;
}

function drawArt(art, camera, action) {
  art.save();
  if (camera) {
    art.translate(WIDTH / 2, HEIGHT / 2);
    art.scale(camera.zoom, camera.zoom);
    art.translate(-camera.x, -camera.y);
  }
  art.lineCap = "round";
  art.lineJoin = "round";
  action();
  art.restore();
}

function scribble(art, points, amount, { color, width, time }) {
  if (amount <= 0) return;
  const count = Math.max(2, Math.ceil(24 * amount));
  const path = Array.from({ length: count }, (_, index) =>
    along(points, (index / (count - 1)) * amount),
  );
  createPen(art, Math.floor(time * 8) % 4).line(path, { color, width, wobble: 3 });
}

function opening(stage) {
  const { scene, code, voice, shape, look } = createScene(stage, {
    ground: "#f3efe6",
    ink: "#161618",
  });
  const line = code(124);
  const cursor = shape("#161618");
  const question = voice(74, 760);
  const left = centered(FIRST_LINE.length, 124);
  const perch = { x: 1240, y: 520 };
  const size = 0.36;
  const eye = { x: perch.x + (318 - 245) * size, y: perch.y + (180 - 1064) * size };

  function falcon(time) {
    if (time < cues.landing) {
      const amount =
        easeInOut(ramp(time, 2.8, cues.landing)) * 0.4 + ramp(time, 2.8, cues.landing) * 0.6;
      const [x, y] = along(
        [
          [-420, 260],
          [300, 520],
          [900, 250],
          [perch.x, perch.y - 190],
        ],
        amount,
      );
      return {
        x,
        y,
        size: mix(0.3, size, amount),
        flap: wingbeat(time),
        angle: mix(0.15, -0.35, amount),
      };
    }
    const glance = easeInOut(ramp(time, 4.5, 4.9)) * (1 - easeInOut(ramp(time, 6, 6.4)));
    const blink = Math.max(1 - Math.abs(time - 5.7) * 12, 1 - Math.abs(time - 6.35) * 12, 0);
    return {
      ...perch,
      y: perch.y + spring(time, cues.landing, 16),
      size,
      tilt: glance * 0.4,
      open: 1 - blink,
      gleam: 1 - ramp(time, cues.dive, cues.dive + 0.7),
    };
  }

  return {
    scene,
    from: 0,
    to: 8.1,
    update(time, art) {
      const plunge = easeIn(ramp(time, cues.dive, 8));
      const zoom = Math.exp(Math.log(190) * plunge) * mix(1, 1.05, ramp(time, 0, cues.dive));
      const settle = easeInOut(ramp(time, cues.dive, cues.dive + 0.8));
      const camera = { x: mix(960, eye.x, settle), y: mix(540, eye.y, settle), zoom };
      const text = typedSoFar(FIRST_LINE, time);
      const dip = spring(time, cues.landing, 16);
      look(camera.x, camera.y, Math.min(zoom, 12));
      line(text, left, 590 + dip, { turn: dip * 0.0006, show: zoom < 10 ? 1 : 0 });
      cursor({
        x: left + text.length * LETTER * 124 + 8,
        y: 528,
        width: 6,
        height: 120,
        show: time < 2.9 && (time * 2) % 1 < 0.6 ? 1 : 0,
      });
      question("Or is it?", time, 5, cues.dive - 0.1);
      if (time > 2.8) drawArt(art, camera, () => drawFalcon(art, falcon(time), time));
    },
  };
}

function sumBefore(stage) {
  const { scene, code, shape } = createScene(stage, { ground: "#161618", ink: "#ffffff" });
  const line = code(210);
  const cursor = shape("#ffffff");
  const left = centered(11, 210);
  return {
    scene,
    from: 7.95,
    to: 10.4,
    update(time) {
      const text = typedSoFar("365*24=", time).slice(0, 6);
      line(text, left, 500);
      cursor({ x: left + text.length * LETTER * 210 + 10, y: 400, width: 9, height: 200 });
    },
  };
}

function sumAfter(stage) {
  const { scene, code, voice, look } = createScene(stage, { ground: "#ff9ec7", ink: "#3a0020" });
  const line = code(210, "--math");
  const caption = voice(78, 740);
  const left = centered(11, 210);
  const sums = ["365*24=", "365*12=", "365*20=", "365*24="];
  return {
    scene,
    from: cues.answer - 0.02,
    to: 14,
    update(time, art) {
      const index = cues.recount.filter((start) => time >= start).length;
      const bump = 1 + 0.05 * (1 - easeOut(ramp(time, cues.answer, cues.answer + 0.7)));
      openCircle(
        scene,
        left + 6.5 * LETTER * 210,
        500,
        easeInOut(ramp(time, cues.answer - 0.02, cues.answer + 0.95)),
      );
      look(960, 540, bump * mix(1, 1.04, ramp(time, 9.3, 13.4)));
      line(sums[index], left, 500, { features: feature("ss18") });
      caption("Nobody typed the answer.", time, 10, 12.7);
      const start = left + 7 * LETTER * 210;
      const amount = easeInOut(ramp(time, 9.9, 10.5)) * (1 - ramp(time, 12.6, 12.9));
      const points = [
        [start, 640],
        [start + 180, 628],
        [start + 360, 642],
        [start + 530, 626],
      ];
      drawArt(art, null, () =>
        scribble(art, points, amount, { color: "#1f2bff", width: 10, time }),
      );
    },
  };
}

function key(stage) {
  const { scene, code, voice, shape } = createScene(stage, { ground: "#f3efe6", ink: "#141310" });
  const size = 140;
  const line = code(size, "--key");
  const bar = shape("#141310");
  const caption = voice(78, 730);
  const left = centered(KEY.length, size);
  const start = left + 3 * LETTER * size;
  const end = left + KEY.length * LETTER * size;
  const top = 500 - 0.4 * size;
  return {
    scene,
    from: 13,
    to: 18.9,
    update(time, art) {
      const rise = 1 - easeInOut(ramp(time, 13, 13.7));
      const flight = ramp(time, cues.swoop - 0.35, cues.swoop + 1.05);
      const birdX = mix(-500, 2600, flight);
      const covered = time > cues.swoop + 0.9;
      const spread = easeInOut(ramp(time, cues.spread, 18.7));
      const right = clamp(birdX - 60, start, end);
      scene.style.transform = `translateY(${rise * HEIGHT}px)`;
      line(typedSoFar(KEY, time), left, 500, { features: covered ? feature("ss17") : PLAIN });
      bar({
        x: mix(start, 0, spread),
        y: mix(top, 0, spread),
        width: mix(right - start, WIDTH, spread),
        height: mix(1.03 * size, HEIGHT, spread),
        tint: `color-mix(in oklab, #5a2bd8 ${ramp(spread, 0.25, 0.9) * 100}%, #141310)`,
      });
      caption("Keys cover themselves.", time, 16.6, 17.75);
      if (flight <= 0 || flight >= 1) return;
      const y = 470 + Math.cos(flight * Math.PI * 2) * -110;
      const angle = Math.sin(flight * Math.PI * 2) * 0.16;
      drawArt(art, null, () =>
        drawFalcon(art, { x: birdX, y, size: 0.52, flap: wingbeat(time, 13), angle }, time),
      );
    },
  };
}

function date(stage) {
  const { scene, code, voice, look } = createScene(stage, { ground: "#5a2bd8", ink: "#ffffff" });
  const size = 98;
  const moment = "1766680000";
  const line = code(size, "--date");
  const caption = voice(78, 700);
  const wide = centered(30, size);
  const narrow = centered(10, size);

  function rolling(time) {
    const random = randomFrom(Math.floor(time * 24));
    const settled = ramp(time, 18.9, 19.75) * moment.length;
    return [...moment]
      .map((digit, index) => (index < settled ? digit : Math.floor(random() * 10)))
      .join("");
  }

  return {
    scene,
    from: 18.68,
    to: 23.2,
    update(time) {
      const days = cues.days.filter((start) => time >= start).length;
      const open = time >= cues.date;
      const text = open ? String(Number(moment) + days * 86400) : rolling(time);
      const slide = easeInOut(ramp(time, 19.6, cues.date));
      look(960, 540, mix(1.12, 1, easeOut(ramp(time, 18.68, 20))) + 0.02 * ramp(time, 20, 23));
      line(text, mix(narrow, wide, slide), 500, { features: open ? feature("ss19") : PLAIN });
      caption("Timestamps learn to speak human.", time, 20.25);
    },
  };
}

function pairs(stage) {
  const { scene, code, voice, look } = createScene(stage, { ground: "#ffd400", ink: "#16130a" });
  const size = 200;
  const line = code(size, "--pairs-0");
  const caption = voice(78, 860);
  const left = centered(13, size);
  const middle = (index) => left + (index + 0.5) * LETTER * size;
  const links = [
    [1, 12, "#1f2bff"],
    [3, 11, "#c2123d"],
    [5, 10, "#00614a"],
    [7, 9, "#8a2be2"],
  ];
  return {
    scene,
    from: 22.3,
    to: 27.2,
    update(time, art) {
      const lit = cues.pairs.filter((start) => time >= start).length;
      const plunge = easeIn(ramp(time, cues.plunge, 26.9));
      const settle = easeInOut(ramp(time, cues.plunge, cues.plunge + 0.5));
      const camera = {
        x: mix(960, middle(8), settle),
        y: mix(540, 600, settle),
        zoom: mix(1, 9, plunge),
      };
      openCircle(scene, 960, 500, easeInOut(ramp(time, 22.3, 23.1)));
      look(camera.x, camera.y, camera.zoom);
      line("a(b[c(d[0])])", left, 600, { features: feature("ss12"), palette: `--pairs-${lit}` });
      caption("Every bracket finds its partner.", time, 24.3, cues.plunge - 0.15);
      drawArt(art, camera, () =>
        links.forEach(([from, to, color], index) => {
          const amount = easeInOut(ramp(time, cues.pairs[index], cues.pairs[index] + 0.55));
          const away = 1 - ramp(time, cues.plunge - 0.3, cues.plunge);
          const height = 470 - (to - from) * 24;
          const points = [
            [middle(from), 480],
            [mix(middle(from), middle(to), 0.25), height],
            [mix(middle(from), middle(to), 0.75), height],
            [middle(to), 480],
          ];
          scribble(art, points, amount * away, { color, width: 9, time });
        }),
      );
    },
  };
}

function hidden(stage) {
  const { scene, code, voice, shape } = createScene(stage, { ground: "#d6ff4b", ink: "#1b2400" });
  const size = 150;
  const left = centered(10, size);
  const upper = code(size, "--hidden");
  const lower = code(size, "--hidden");
  const spill = shape("#d8001c");
  const before = voice(74, 880);
  const after = voice(74, 880);
  const bar = left + 3 * LETTER * size;
  const perch = { x: left + 8.1 * LETTER * size, y: 402 };

  function falcon(time) {
    if (time < 28.3) {
      const amount = ramp(time, 27.3, 28.3);
      const [x, y] = along(
        [
          [2300, 200],
          [1900, 380],
          [1600, 120],
          [perch.x, perch.y - 170],
        ],
        amount,
      );
      return { x, y, size: 0.32, facing: -1, flap: wingbeat(time), angle: mix(0.1, -0.35, amount) };
    }
    if (time > 30.5) {
      const amount = easeIn(ramp(time, 30.5, 31.3));
      const [x, y] = along(
        [
          [perch.x, perch.y - 170],
          [900, 60],
          [100, -420],
        ],
        amount,
      );
      return { x, y, size: 0.32, facing: -1, flap: wingbeat(time, 20), angle: -0.3 };
    }
    const stare = easeInOut(ramp(time, 28.6, 29)) * 0.55;
    return {
      ...perch,
      y: perch.y + spring(time, 28.3, 12),
      size: 0.32,
      facing: -1,
      tilt: stare,
      open: 1 - Math.max(0, 1 - Math.abs(time - 29.95) * 11),
    };
  }

  return {
    scene,
    from: 26.3,
    to: 32.05,
    update(time, art) {
      const seen = time >= cues.found;
      const rattle = spring(time, cues.found, 22);
      const flood = easeIn(ramp(time, cues.spill, 32));
      openCircle(scene, 960, 540, easeInOut(ramp(time, 26.3, 27.1)));
      upper("amazon.com", left, 460 + spring(time, 28.3, 12), { features: feature("ss20") });
      lower("ama\u200bzon.com", left + rattle, 690, { features: seen ? feature("ss20") : PLAIN });
      before("Same letters. Same name?", time, 27.2, cues.found - 0.4);
      after("One hides something you cannot see.", time, cues.found + 0.1, 31.1);
      spill({
        x: mix(bar - 5, 0, flood),
        y: mix(630, 0, flood),
        width: mix(10, WIDTH, flood),
        height: mix(138, HEIGHT, flood),
        show: time > cues.spill ? 1 : 0,
        tint: `color-mix(in oklab, #ff4a2e ${flood * 100}%, #d8001c)`,
      });
      const amount =
        easeInOut(ramp(time, cues.found + 0.15, cues.found + 0.75)) * (1 - ramp(time, 31, 31.3));
      const loop = Array.from({ length: 13 }, (_, index) => {
        const angle = -2.2 + (index / 12) * Math.PI * 2.15;
        return [bar + Math.cos(angle) * 105, 695 + Math.sin(angle) * 118];
      });
      drawArt(art, null, () => {
        scribble(art, loop, amount, { color: "#d8001c", width: 9, time });
        if (time > 27.3 && time < 31.3) drawFalcon(art, falcon(time), time);
      });
    },
  };
}

function flash(stage, index, { ground, ink, size, letters, palette, features, words, write }) {
  const { scene, code, voice, look } = createScene(stage, { ground, ink });
  const line = code(size, palette);
  const caption = voice(74, 720);
  const start = cues.montage[index];
  return {
    scene,
    from: start,
    to: cues.montage[index + 1] ?? cues.claims[0],
    update(time) {
      look(960, 540, mix(1.1, 1, easeOut(ramp(time, start, start + 0.6))));
      line(write(time, scene), centered(letters, size), 500, { features: feature(features) });
      caption(words, time, start + 0.12);
    },
  };
}

function montage(stage) {
  const colors = ["#ff5733", "#00a88f", "#5a2bd8", "#0077cc", "#d6246e"];
  const moments = [
    {
      ground: "#ff4a2e",
      ink: "#2a0500",
      size: 150,
      letters: 18,
      palette: "--note",
      features: "ss14",
      words: "Forgotten notes get loud.",
      write: () => "// TODO: fix login",
    },
    {
      ground: colors[0],
      ink: "#ffffff",
      size: 260,
      letters: 7,
      features: "ss15",
      words: "Colors show themselves.",
      write(time, scene) {
        const color = colors[clamp(cues.colors.filter((start) => time >= start).length - 1, 0, 4)];
        scene.style.setProperty("--ground", color);
        return color;
      },
    },
    {
      ground: "#bfe3ff",
      ink: "#0a2a43",
      size: 230,
      letters: 10,
      palette: "--digits",
      features: "ss16",
      words: "Big numbers split into threes.",
      write: (time) => typedSoFar("1048576000", time),
    },
    {
      ground: "#0f5b3e",
      ink: "#f1fff8",
      size: 160,
      letters: 17,
      palette: "--ink",
      features: "ss13",
      words: "Words glow. Comments rest.",
      write: (time) => typedSoFar('"hello" // a note', time),
    },
  ];
  return moments.map((moment, index) => flash(stage, index, moment));
}

function claims(stage) {
  const { scene, code, voice, shape } = createScene(stage, { ground: "#0b0b0c", ink: "#ffffff" });
  const words = ["No JavaScript.", "No plugin.", "Just a font."];
  const lines = words.map(() => code(150));
  const weight = voice(56, 890);
  const colors = [
    "#ffd400",
    "#ff4a2e",
    "#bfe3ff",
    "#ff9ec7",
    "#5a2bd8",
    "#d6ff4b",
    "#0f5b3e",
    "#1f2bff",
  ];
  const random = randomFrom(9);
  const beams = Array.from({ length: 26 }, (_, index) => ({
    draw: shape(colors[index % colors.length]),
    x: mix(-1, 1, random()),
    width: mix(8, 46, random()),
    delay: random() * 0.35,
  }));
  const flood = shape("#ffffff");
  return {
    scene,
    from: cues.claims[0],
    to: 42.95,
    update(time) {
      const leaving = 1 - ramp(time, cues.beams, cues.beams + 0.15);
      words.forEach((text, index) => {
        const amount = ramp(time, cues.claims[index], cues.claims[index] + 0.35);
        const dim = time > (cues.claims[index + 1] ?? LENGTH) ? 0.45 : 1;
        const size = mix(1.35, 1, easeOut(amount));
        const x = 960 - (text.length * LETTER * 150 * size) / 2;
        lines[index](text, x, 300 + index * 200, {
          scale: size,
          show: Math.min(amount * 4, dim) * leaving,
        });
      });
      weight("One file. Under 150 KB.", time, 40.7, cues.beams - 0.2);
      for (const { draw, x, width, delay } of beams) {
        const amount = ramp(time, cues.beams + delay, cues.beams + delay + 0.55);
        const reach = easeIn(amount);
        draw({
          x: 960 + x * (120 + reach * 2600),
          y: 0,
          width: width * (0.3 + reach * 5),
          height: HEIGHT,
          show: Math.min(amount * 5, 1),
        });
      }
      const wide = easeInOut(ramp(time, cues.beams + 0.25, 42.9)) * WIDTH;
      flood({ x: 960 - wide / 2, y: 0, width: wide, height: HEIGHT });
    },
  };
}

function ending(stage) {
  const { scene, code, voice, shape } = createScene(stage, { ground: "#ffffff", ink: "#161618" });
  const size = 220;
  const line = code(size);
  const cursor = shape("#161618");
  const promise = voice(80, 745);
  const offer = voice(42, 860);
  const left = centered(NAME.length, size);
  const perch = { x: left + 9.5 * LETTER * size, y: 520 };
  const height = 0.36;

  function falcon(time, view) {
    if (time < cues.homecoming) {
      const amount =
        overshoot(ramp(time, 43.7, cues.homecoming)) * 0.2 +
        ramp(time, 43.7, cues.homecoming) * 0.8;
      const [x, y] = along(
        [
          [-450, 160],
          [350, 380],
          [1000, 90],
          [perch.x, perch.y - 190],
        ],
        amount,
      );
      return { x, y, size: height, flap: wingbeat(time), angle: mix(0.15, -0.35, clamp(amount)) };
    }
    const blink = Math.max(
      ...[46.3, 48.1, 48.4].map((moment) => 1 - Math.abs(time - moment) * 11),
      0,
    );
    const nod = Math.sin(ramp(time, 46.8, 47.8) * Math.PI) * 0.22;
    return {
      ...perch,
      y: perch.y + spring(time, cues.homecoming, 18),
      size: height,
      tilt: nod + view.lean,
      open: 1 - blink,
    };
  }

  return {
    scene,
    from: 42.9,
    to: LENGTH + 1,
    update(time, art, view) {
      const text = typedSoFar(NAME, time);
      line(text, left, 620 + spring(time, cues.homecoming, 18));
      cursor({
        x: left + text.length * LETTER * size + 10,
        y: 520,
        width: 9,
        height: 200,
        show: time < 44 ? 1 : 0,
      });
      promise("Sharp eyes for your code.", time, 45.4);
      offer("Free and open source", time, 46.2);
      if (time > 43.7)
        drawArt(art, null, () => drawFalcon(art, falcon(time, view), view.clock ?? time));
    },
  };
}

export function createScenes(stage) {
  return [
    opening(stage),
    sumBefore(stage),
    sumAfter(stage),
    key(stage),
    date(stage),
    pairs(stage),
    hidden(stage),
    ...montage(stage),
    claims(stage),
    ending(stage),
  ];
}
