import { randomFrom } from "./motion.js";

const turn = ([x, y], angle) => [
  x * Math.cos(angle) - y * Math.sin(angle),
  x * Math.sin(angle) + y * Math.cos(angle),
];

function crossings(shape, height) {
  const found = [];
  shape.forEach(([x, y], index) => {
    const [nextX, nextY] = shape[(index + 1) % shape.length];
    if (y > height !== nextY > height) {
      found.push(x + ((height - y) * (nextX - x)) / (nextY - y));
    }
  });
  return found.sort((first, second) => first - second);
}

export function createPen(context, seed) {
  const random = randomFrom(seed);
  const shake = (size) => (random() - 0.5) * 2 * size;
  const shaken = (points, size) => points.map(([x, y]) => [x + shake(size), y + shake(size)]);

  function trace(points, closed = false) {
    const last = points.length - 1;
    const at = (index) =>
      closed
        ? points[(index + points.length) % points.length]
        : points[Math.min(last, Math.max(0, index))];
    context.beginPath();
    context.moveTo(...points[0]);
    for (let index = 0; index < (closed ? points.length : last); index += 1) {
      const [before, from, to, after] = [-1, 0, 1, 2].map((offset) => at(index + offset));
      context.bezierCurveTo(
        from[0] + (to[0] - before[0]) / 6,
        from[1] + (to[1] - before[1]) / 6,
        to[0] - (after[0] - from[0]) / 6,
        to[1] - (after[1] - from[1]) / 6,
        ...to,
      );
    }
  }

  function line(points, { color, width, passes = 2, wobble = 5 }) {
    context.strokeStyle = color;
    for (let pass = 0; pass < passes; pass += 1) {
      context.lineWidth = width * (pass ? 0.6 : 1);
      trace(shaken(points, pass ? wobble : wobble / 3));
      context.stroke();
    }
  }

  function fill(points, color) {
    context.fillStyle = color;
    trace(points, true);
    context.fill();
  }

  function hatch(points, { color, width, gap, angle, wobble = 4 }) {
    const shape = points.map((point) => turn(point, -angle));
    const heights = shape.map(([, y]) => y);
    const paths = [[]];
    let backward = false;
    for (let y = Math.min(...heights) + gap / 2; y < Math.max(...heights); y += gap) {
      const cuts = crossings(shape, y);
      if (cuts.length < 2) continue;
      const ends = [cuts[0], (cuts[0] + cuts[1]) / 2, cuts[1]].map((x) => turn([x, y], angle));
      if (backward) ends.reverse();
      const last = paths.at(-1).at(-1) ?? ends[0];
      if (Math.hypot(last[0] - ends[0][0], last[1] - ends[0][1]) > gap * 6) paths.push([]);
      paths.at(-1).push(...ends);
      backward = !backward;
    }
    context.strokeStyle = color;
    context.lineWidth = width;
    for (const path of paths.filter((points) => points.length)) {
      trace(shaken(path, wobble));
      context.stroke();
    }
  }

  return { line, fill, hatch };
}
