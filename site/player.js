import { shows } from "./shows.js";

const START_AT = 0.6;
const YOUR_TURN = "Your turn. Change anything on the Octate Mono line.";

const isEditable = (element) => element.matches("textarea");
const withoutHidden = (text) => text.replaceAll("\u200b", "");

function createSpot([from, to], kind) {
  const spot = document.createElement("i");
  spot.className = kind;
  spot.style.setProperty("--from", from);
  spot.style.setProperty("--span", to - from);
  return spot;
}

function createNote(text) {
  const note = document.createElement("span");
  note.textContent = text;
  return note;
}

function findParts(element) {
  const demo = element.closest(".demo");
  const find = (selector) => demo?.querySelector(selector);
  return { mirror: find(".mirror"), note: find(".note"), marks: find(".marks") };
}

export function createPlayer(element) {
  const property = isEditable(element) ? "value" : "textContent";
  const finalText = element[property];
  const { mirror, note, marks } = findParts(element);
  let timer = 0;
  let playing = false;
  let taken = false;

  function drawText(text) {
    element[property] = text;
    if (mirror) mirror.textContent = withoutHidden(text);
  }

  function drawSpots(spots, columns, kind = "under") {
    marks.style.setProperty("--columns", columns);
    marks.replaceChildren(...spots.map((spot) => createSpot(spot, kind)));
  }

  function draw(step) {
    if (step.text !== undefined) drawText(step.text);
    if (step.look !== undefined) element.dataset.look = step.look;
    if (step.note !== undefined) note?.replaceChildren(createNote(step.note));
    if (step.spots && marks) drawSpots(step.spots, step.columns, step.kind);
  }

  function stop(text, message) {
    clearTimeout(timer);
    playing = false;
    drawText(text);
    delete element.dataset.look;
    delete element.dataset.playing;
    note?.replaceChildren(createNote(message));
    marks?.replaceChildren();
  }

  function advance(steps) {
    const { value, done } = steps.next();
    if (done) {
      delete element.dataset.playing;
      return;
    }
    draw(value);
    timer = setTimeout(advance, value.wait, steps);
  }

  function start() {
    if (playing || taken) return;
    playing = true;
    element.dataset.playing = "";
    advance(shows[element.dataset.show](finalText));
  }

  function rewind() {
    if (!taken) stop(isEditable(element) ? "" : finalText, "");
  }

  function handOver() {
    if (taken) return;
    taken = true;
    stop(finalText, YOUR_TURN);
  }

  return { element, start, rewind, handOver };
}

export function linkMirrors() {
  for (const element of document.querySelectorAll(".demo textarea")) {
    const { mirror } = findParts(element);
    if (!mirror) continue;
    element.addEventListener("input", () => (mirror.textContent = withoutHidden(element.value)));
  }
}

function visibleShare(scene, next) {
  const { top, bottom, height } = scene.getBoundingClientRect();
  const cover = next ? next.getBoundingClientRect().top : bottom;
  const visible = Math.min(bottom, cover, innerHeight) - Math.max(top, 0);
  return visible / Math.min(height, innerHeight);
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
    if (!isEditable(player.element)) continue;
    for (const event of ["click", "focus", "keydown"]) {
      player.element.addEventListener(event, player.handOver);
    }
  }

  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  update();
}
