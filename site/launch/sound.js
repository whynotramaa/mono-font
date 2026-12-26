import { randomFrom } from "./motion.js";
import { BAR, BEAT, LENGTH, cues, typing } from "./timing.js";

const RATE = 44100;
const VOLUME = 0.8;
const CHORDS = [
  [174.61, 261.63, 329.63, 440],
  [164.81, 246.94, 329.63, 392],
  [146.83, 220, 349.23, 440],
  [116.54, 233.08, 293.66, 440],
];
const MELODY = [0, 2, 3, 2, 1, 3, 2, 3];

function createNoise(context, seconds, fade, seed) {
  const buffer = context.createBuffer(2, seconds * RATE, RATE);
  const random = randomFrom(seed);
  for (let side = 0; side < 2; side += 1) {
    const samples = buffer.getChannelData(side);
    for (let index = 0; index < samples.length; index += 1) {
      samples[index] = (random() * 2 - 1) * (1 - index / samples.length) ** fade;
    }
  }
  return buffer;
}

function createStudio(context) {
  const output = context.createGain();
  const room = context.createConvolver();
  const echo = context.createGain();
  output.gain.value = VOLUME;
  room.buffer = createNoise(context, 2.4, 3, 7);
  echo.gain.value = 0.22;
  room.connect(echo).connect(output);
  output.connect(context.destination);
  const noise = createNoise(context, 2, 0, 11);

  function shape(start, { attack, length, level }) {
    const volume = context.createGain();
    volume.gain.setValueAtTime(0, start);
    volume.gain.linearRampToValueAtTime(level, start + attack);
    volume.gain.exponentialRampToValueAtTime(0.0001, start + length);
    volume.connect(output);
    volume.connect(room);
    return volume;
  }

  function note(start, pitch, options) {
    const { type = "sine", slide = 1, length } = options;
    const voice = context.createOscillator();
    voice.type = type;
    voice.frequency.setValueAtTime(pitch, start);
    voice.frequency.exponentialRampToValueAtTime(pitch * slide, start + length);
    voice.connect(shape(start, options));
    voice.start(start);
    voice.stop(start + length);
  }

  function air(start, { from, to, sharpness = 1, ...options }) {
    const source = context.createBufferSource();
    const filter = context.createBiquadFilter();
    source.buffer = noise;
    source.loop = true;
    filter.type = "bandpass";
    filter.Q.value = sharpness;
    filter.frequency.setValueAtTime(from, start);
    filter.frequency.exponentialRampToValueAtTime(to, start + options.length);
    source.connect(filter).connect(shape(start, options));
    source.start(start);
    source.stop(start + options.length);
  }

  return { note, air };
}

function playMusic({ note, air }) {
  for (let bar = 0; bar < LENGTH / BAR; bar += 1) {
    const chord = CHORDS[bar % CHORDS.length];
    const start = bar * BAR;
    const last = start + BAR >= LENGTH - 0.01;
    for (const pitch of chord) {
      note(start, pitch, { attack: 0.5, length: BAR * 1.35, level: 0.055 });
      note(start, pitch * 1.003, {
        type: "triangle",
        attack: 0.8,
        length: BAR * 1.2,
        level: 0.018,
      });
    }
    if (bar < 3 || last) continue;
    note(start, chord[0] / 2, { type: "triangle", attack: 0.02, length: BAR * 0.8, level: 0.16 });
    MELODY.forEach((step, index) => {
      note(start + index * (BEAT / 2), chord[step] * 2, {
        attack: 0.005,
        length: 0.7,
        level: 0.045,
      });
    });
    if (bar >= 14) continue;
    for (let beat = 0; beat < 4; beat += 1) {
      note(start + beat * BEAT, 95, { slide: 0.5, attack: 0.003, length: 0.22, level: 0.2 });
      air(start + (beat + 0.5) * BEAT, {
        from: 8000,
        to: 6000,
        attack: 0.002,
        length: 0.06,
        level: 0.035,
      });
    }
  }
}

function playEffects({ note, air }) {
  const random = randomFrom(3);
  const tap = (time) =>
    air(time, {
      from: 1500 + random() * 1300,
      to: 900,
      sharpness: 2,
      attack: 0.001,
      length: 0.05,
      level: 0.32,
    });
  const chime = (time, pitch = 880) =>
    [1, 1.5, 2].forEach((step, index) =>
      note(time + index * 0.05, pitch * step, { attack: 0.004, length: 1.1, level: 0.08 }),
    );
  const whoosh = (time, length = 0.9) =>
    air(time, { from: 300, to: 2200, attack: length * 0.6, length, level: 0.2 });
  const thud = (time) => note(time, 120, { slide: 0.4, attack: 0.003, length: 0.3, level: 0.5 });

  for (const { start, text, speed } of typing) {
    [...text].forEach((letter, index) => letter !== " " && tap(start + index / speed));
  }
  chime(cues.answer);
  chime(cues.date, 698.46);
  chime(cues.found, 587.33);
  cues.recount.forEach((time, index) => chime(time, [784, 880, 1046.5][index]));
  cues.days.forEach((time) => tap(time));
  cues.pairs.forEach((time, index) =>
    note(time, [440, 523.25, 659.25, 880][index], { attack: 0.004, length: 0.9, level: 0.12 }),
  );
  cues.colors.forEach((time) => tap(time));
  [...cues.montage, ...cues.claims, cues.landing, cues.homecoming].forEach(thud);
  whoosh(2.9, 1.1);
  whoosh(cues.dive, 1.3);
  whoosh(cues.swoop, 1);
  whoosh(cues.spread, 0.9);
  whoosh(cues.plunge, 0.8);
  whoosh(27.4, 0.9);
  whoosh(cues.spill, 0.7);
  whoosh(cues.beams, 0.9);
  whoosh(cues.homecoming - 1.1, 1.1);
}

export async function renderSound() {
  const context = new OfflineAudioContext(2, Math.ceil(LENGTH * RATE), RATE);
  const studio = createStudio(context);
  playMusic(studio);
  playEffects(studio);
  return context.startRendering();
}
