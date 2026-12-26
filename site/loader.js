import { createPlayer } from "./player.js";

const COLORS = ["#1f2bff", "#ffd400", "#ff4a2e", "#bfe3ff", "#ff9ec7", "#5a2bd8", "#d6ff4b", "#0f5b3e"];
const BEAMS = 40;
const LONGEST_WAIT = 6000;

const pause = (time) => new Promise((resolve) => setTimeout(resolve, time));
const between = (low, high) => low + Math.random() * (high - low);

function createBeam(index) {
  const beam = document.createElement("i");
  beam.style.setProperty("--color", COLORS[index % COLORS.length]);
  beam.style.setProperty("--across", `${between(-22, 22)}vw`);
  beam.style.setProperty("--wide", `${between(0.2, 1.6)}vw`);
  beam.style.setProperty("--delay", `${between(0.25, 0.95)}s`);
  return beam;
}

async function playStory(loader, players) {
  await Promise.race([document.fonts.ready, pause(LONGEST_WAIT)]);
  await pause(1200);
  loader.dataset.scene = "title";
  players.forEach((player) => player.start());
  await pause(2300);
  loader.dataset.scene = "dive";
  await pause(1700);
}

function skipped() {
  return new Promise((resolve) => {
    for (const event of ["click", "keydown"]) addEventListener(event, resolve, { once: true });
  });
}

export async function playLoader() {
  const loader = document.querySelector(".loader");
  const players = [...loader.querySelectorAll("[data-show]")].map(createPlayer);
  loader.querySelector(".beams").append(...Array.from({ length: BEAMS }, (_, index) => createBeam(index)));
  document.documentElement.classList.add("loading");
  await Promise.race([playStory(loader, players), skipped()]);
  players.forEach((player) => player.handOver());
  document.documentElement.classList.remove("loading");
  loader.animate({ opacity: [1, 0] }, 350).finished.then(() => loader.remove());
}
