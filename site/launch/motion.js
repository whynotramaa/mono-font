export const clamp = (value, low = 0, high = 1) => Math.min(high, Math.max(low, value));
export const mix = (from, to, amount) => from + (to - from) * amount;
export const ramp = (time, from, to) => clamp((time - from) / (to - from));

export const easeOut = (amount) => 1 - (1 - amount) ** 4;
export const easeIn = (amount) => amount ** 3;
export const easeInOut = (amount) =>
  amount < 0.5 ? 8 * amount ** 4 : 1 - (-2 * amount + 2) ** 4 / 2;
export const overshoot = (amount) => 1 + 2.4 * (amount - 1) ** 3 + 1.4 * (amount - 1) ** 2;

export function spring(time, start, strength = 1) {
  const age = time - start;
  return age < 0 ? 0 : strength * Math.exp(-5 * age) * Math.sin(16 * age);
}

export function along(points, amount) {
  const place = clamp(amount) * (points.length - 1);
  const index = Math.min(Math.floor(place), points.length - 2);
  const at = (offset) => points[clamp(index + offset, 0, points.length - 1)];
  const part = place - index;
  return [0, 1].map((axis) => {
    const [before, from, to, after] = [-1, 0, 1, 2].map((offset) => at(offset)[axis]);
    const bend = 2 * before - 5 * from + 4 * to - after;
    const twist = 3 * (from - to) + after - before;
    return from + 0.5 * part * (to - before + part * (bend + part * twist));
  });
}

export function randomFrom(seed) {
  let state = seed;
  return () => {
    state = (state + 0x6d2b79f5) | 0;
    let mixed = Math.imul(state ^ (state >>> 15), 1 | state);
    mixed = (mixed + Math.imul(mixed ^ (mixed >>> 7), 61 | mixed)) ^ mixed;
    return ((mixed ^ (mixed >>> 14)) >>> 0) / 4294967296;
  };
}
