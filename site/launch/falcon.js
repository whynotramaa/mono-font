import { createPen } from "./pen.js";

const INK = "#161618";
const PAPER = "#ffffff";
const YELLOW = "#ffc800";
const REDRAWS_PER_SECOND = 8;
const NECK = [244, 420];

const HEAD = [
  [96, 450],
  [84, 390],
  [92, 300],
  [122, 205],
  [180, 130],
  [262, 92],
  [335, 100],
  [388, 138],
  [384, 236],
  [376, 262],
  [350, 280],
  [346, 320],
  [366, 380],
  [396, 450],
];
const CROWN = HEAD.slice(0, 8);
const THROAT = HEAD.slice(8);
const HOOD = [
  [94, 440],
  [92, 300],
  [122, 205],
  [180, 130],
  [262, 92],
  [335, 100],
  [386, 138],
  [380, 190],
  [350, 226],
  [338, 262],
  [322, 330],
  [300, 350],
  [286, 320],
  [280, 268],
  [262, 240],
  [226, 236],
  [196, 262],
  [176, 310],
  [160, 380],
  [140, 450],
];
const CERE = [
  [384, 138],
  [420, 146],
  [424, 184],
  [404, 200],
  [380, 196],
];
const BEAK = [
  [384, 136],
  [430, 146],
  [468, 180],
  [482, 226],
  [470, 282],
  [456, 246],
  [424, 232],
  [384, 234],
  [346, 238],
];
const BEAK_TIP = [
  [440, 160],
  [468, 182],
  [482, 226],
  [470, 278],
  [456, 242],
  [436, 228],
];
const BROW = [
  [286, 150],
  [320, 138],
  [362, 152],
];

const BODY = [
  [94, 430],
  [36, 590],
  [-20, 780],
  [-20, 900],
  [120, 1010],
  [300, 990],
  [390, 900],
  [446, 760],
  [448, 610],
  [388, 430],
];
const FOLDED_WING = [
  [70, 500],
  [180, 520],
  [246, 640],
  [220, 800],
  [120, 960],
  [-10, 1090],
  [-110, 1170],
  [-70, 960],
  [-20, 760],
];
const TAIL = [
  [-20, 900],
  [-100, 1060],
  [-190, 1230],
  [-110, 1260],
  [10, 1130],
  [110, 1000],
];

const FLYING_BODY = [
  [110, 270],
  [-60, 330],
  [-280, 420],
  [-460, 480],
  [-300, 590],
  [-60, 650],
  [180, 640],
  [350, 560],
  [398, 440],
];
const FLYING_TAIL = [
  [-380, 470],
  [-620, 470],
  [-860, 440],
  [-880, 540],
  [-640, 590],
  [-340, 580],
];
const WING = [
  [190, 0],
  [210, -200],
  [130, -430],
  [-60, -660],
  [-260, -820],
  [-250, -640],
  [-260, -430],
  [-270, -220],
  [-240, 0],
];

function drawEye(context, { open = 1, gleam = 1 }) {
  const disc = (x, y, radius, color, squash = 1) => {
    context.fillStyle = color;
    context.beginPath();
    context.ellipse(x, y, radius, radius * squash, 0, 0, Math.PI * 2);
    context.fill();
  };
  disc(318, 180, 36, INK);
  disc(318, 180, 30, YELLOW, open);
  disc(320, 180, 21, INK, open);
  if (open > 0.5) disc(328, 171, 6 * gleam, PAPER);
}

function drawHead(context, pen, bird) {
  context.save();
  context.translate(...NECK);
  context.rotate(bird.tilt ?? 0);
  context.translate(-NECK[0], -NECK[1]);
  pen.fill(HEAD, PAPER);
  pen.fill(BEAK, PAPER);
  pen.hatch(CERE, { color: YELLOW, width: 12, gap: 11, angle: 0.5, wobble: 2 });
  pen.hatch(HOOD, { color: INK, width: 11, gap: 13, angle: -0.75 });
  pen.hatch(HOOD, { color: INK, width: 8, gap: 19, angle: 0.35 });
  pen.hatch(BEAK_TIP, { color: INK, width: 7, gap: 10, angle: 0.9, wobble: 2 });
  pen.line(CROWN, { color: INK, width: 13 });
  pen.line(THROAT, { color: INK, width: 10 });
  pen.line(BEAK, { color: INK, width: 13, wobble: 3 });
  pen.line(BROW, { color: INK, width: 12, wobble: 3 });
  drawEye(context, bird);
  context.restore();
}

function drawFeatherMarks(pen, rows) {
  for (const [x, y, count] of rows) {
    for (let index = 0; index < count; index += 1) {
      const left = x + index * 52;
      pen.line(
        [
          [left, y],
          [left + 14, y + 18],
          [left + 30, y + 3],
        ],
        { color: INK, width: 8, wobble: 3 },
      );
    }
  }
}

function drawLeg(pen, x, y) {
  const style = { color: YELLOW, width: 20, wobble: 3 };
  pen.line(
    [
      [x, y],
      [x + 4, y + 60],
      [x, y + 100],
    ],
    style,
  );
  pen.line(
    [
      [x - 34, y + 110],
      [x, y + 96],
      [x + 44, y + 110],
    ],
    style,
  );
  pen.line(
    [
      [x, y + 96],
      [x + 14, y + 116],
    ],
    style,
  );
}

function drawPerched(context, pen, bird) {
  pen.fill(TAIL, PAPER);
  pen.hatch(TAIL, { color: INK, width: 11, gap: 17, angle: 1.1 });
  pen.line(TAIL, { color: INK, width: 11 });
  drawLeg(pen, 190, 960);
  drawLeg(pen, 300, 960);
  pen.fill(BODY, PAPER);
  drawFeatherMarks(pen, [
    [270, 560, 3],
    [276, 640, 3],
    [270, 720, 3],
    [250, 800, 3],
    [220, 880, 3],
  ]);
  pen.line(BODY, { color: INK, width: 13 });
  pen.fill(FOLDED_WING, PAPER);
  pen.hatch(FOLDED_WING, { color: INK, width: 12, gap: 15, angle: 1.9 });
  pen.hatch(FOLDED_WING, { color: INK, width: 8, gap: 26, angle: 0.4 });
  pen.line([...FOLDED_WING, FOLDED_WING[0]], { color: INK, width: 12 });
  drawHead(context, pen, bird);
}

function drawWing(pen, [rootX, rootY], flap, gap) {
  const wing = WING.map(([x, y]) => [
    rootX + x - 160 * (1 - Math.abs(flap)) * (y / -820),
    rootY + y * flap,
  ]);
  pen.fill(wing, PAPER);
  pen.hatch(wing, { color: INK, width: 12, gap, angle: 1.25 });
  pen.hatch(wing, { color: INK, width: 8, gap: gap * 2, angle: 0.3 });
  pen.line([...wing, wing[0]], { color: INK, width: 13 });
}

function drawFlying(context, pen, bird) {
  drawWing(pen, [90, 400], bird.flap * 0.9, 26);
  pen.fill(FLYING_TAIL, PAPER);
  pen.hatch(FLYING_TAIL, { color: INK, width: 11, gap: 18, angle: 0.1 });
  pen.line([...FLYING_TAIL, FLYING_TAIL[0]], { color: INK, width: 11 });
  pen.fill(FLYING_BODY, PAPER);
  drawFeatherMarks(pen, [
    [-100, 560, 7],
    [-40, 610, 5],
  ]);
  pen.line(FLYING_BODY, { color: INK, width: 13 });
  drawHead(context, pen, { ...bird, tilt: 0.12 });
  drawWing(pen, [40, 440], bird.flap, 16);
}

export function drawFalcon(context, bird, time) {
  const frame = Math.floor(time * REDRAWS_PER_SECOND) % 4;
  const flying = bird.flap !== undefined;
  const [anchorX, anchorY] = flying ? [0, 440] : [245, 1064];
  context.save();
  context.translate(bird.x, bird.y);
  context.scale(bird.size * (bird.facing ?? 1), bird.size);
  context.rotate(bird.angle ?? 0);
  context.translate(-anchorX, -anchorY);
  context.lineCap = "round";
  context.lineJoin = "round";
  const draw = flying ? drawFlying : drawPerched;
  draw(context, createPen(context, 20 + frame), bird);
  context.restore();
}
