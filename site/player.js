import { shows } from "./shows.js";

const START_AT = 0.6;

export function createPlayer(element) {
  const property = element.matches("textarea") ? "value" : "textContent";
  const finalText = element[property];
  let timer = 0;
  let playing = false;
  let taken = false;

  function draw({ text, look }) {
    if (text !== null) element[property] = text;
    element.dataset.look = look;
  }

  function stop(text) {
    clearTimeout(timer);
    playing = false;
    element[property] = text;
    delete element.dataset.look;
  }

  function advance(frames) {
    const { value, done } = frames.next();
    if (done) return;
    draw(value);
    timer = setTimeout(advance, value.wait, frames);
  }

  function start() {
    if (playing || taken) return;
    playing = true;
    advance(shows[element.dataset.show](finalText));
  }

  function rewind() {
    if (!taken) stop(element.matches("textarea") ? "" : finalText);
  }

  function handOver() {
    if (taken) return;
    taken = true;
    stop(finalText);
  }

  return { element, start, rewind, handOver };
}

function visibleShare(scene, next) {
  const { top, bottom, height } = scene.getBoundingClientRect();
  const cover = next ? next.getBoundingClientRect().top : bottom;
  return (Math.min(bottom, cover, innerHeight) - Math.max(top, 0)) / height;
}

export function playScenes() {
  const scenes = [...document.querySelectorAll(".scene")];
  const casts = scenes.map((scene) => [...scene.querySelectorAll("[data-show]")].map(createPlayer));

  function update() {
    const shares = scenes.map((scene, index) => visibleShare(scene, scenes[index + 1]));
    casts.forEach((cast, index) => {
      if (shares[index] >= START_AT) cast.forEach((player) => player.start());
      if (shares[index] <= 0) cast.forEach((player) => player.rewind());
    });
  }

  for (const player of casts.flat()) {
    if (!player.element.matches("textarea")) continue;
    for (const event of ["click", "focus", "keydown"]) {
      player.element.addEventListener(event, player.handOver);
    }
  }

  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  update();
}
