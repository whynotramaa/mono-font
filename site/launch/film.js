import { redrawWhileTyping } from "../redraw.js";
import { clamp } from "./motion.js";
import { createScenes } from "./scenes.js";
import { LENGTH } from "./timing.js";

const screen = document.querySelector(".screen");
const stage = document.querySelector(".stage");
const field = document.querySelector(".try");
const playButton = document.querySelector("#play");
const soundButton = document.querySelector("#sound");
const place = document.querySelector("#place");
const canvas = document.createElement("canvas");
const art = canvas.getContext("2d");
const scenes = createScenes(stage);
const view = { lean: 0 };
const POSTER = 5.6;

let time = 0;
let playing = false;
let started = false;
let speaker = null;
let track = null;
let startedAt = 0;
let hideControls = 0;

canvas.width = 1920;
canvas.height = 1080;
stage.append(canvas);

function draw(moment) {
  time = clamp(moment, 0, LENGTH);
  art.clearRect(0, 0, canvas.width, canvas.height);
  for (const { scene, from, to, update } of scenes) {
    const visible = time >= from && time < to;
    scene.style.visibility = visible ? "visible" : "hidden";
    if (visible) update(time, art, view);
  }
  place.value = (time / LENGTH) * 1000;
}

function fit() {
  stage.style.transform = `scale(${screen.clientWidth / canvas.width})`;
}

const soundFile = fetch("sound.mp3").then((response) => response.arrayBuffer());

async function openSpeaker() {
  const context = new AudioContext();
  const volume = context.createGain();
  volume.connect(context.destination);
  const music = await context.decodeAudioData(await soundFile);
  return { context, volume, music };
}

function stopTrack() {
  track?.stop();
  track = null;
}

function startTrack() {
  stopTrack();
  track = speaker.context.createBufferSource();
  track.buffer = speaker.music;
  track.connect(speaker.volume);
  track.start(0, time);
  startedAt = speaker.context.currentTime - time;
}

function showState() {
  const finished = time >= LENGTH;
  document.body.classList.toggle("paused", !playing);
  document.body.classList.toggle("finished", finished);
  playButton.textContent = playing ? "Pause" : finished ? "Play again" : "Play";
}

function pause() {
  playing = false;
  stopTrack();
  showState();
}

async function play() {
  if (!started || time >= LENGTH) draw(0);
  started = true;
  playing = true;
  showState();
  speaker ??= await openSpeaker();
  await speaker.context.resume();
  if (playing) startTrack();
}

function toggle() {
  if (playing) pause();
  else play();
}

function step(now) {
  if (playing && track) {
    draw(speaker.context.currentTime - startedAt);
    if (time >= LENGTH) pause();
  } else if (time >= LENGTH) {
    view.clock = now / 1000;
    draw(LENGTH);
  }
  requestAnimationFrame(step);
}

function wakeControls(event) {
  view.lean = clamp((event.clientY / innerHeight - 0.4) * 0.9, -0.25, 0.5);
  document.body.classList.add("moving");
  clearTimeout(hideControls);
  hideControls = setTimeout(() => document.body.classList.remove("moving"), 1800);
}

function moveTo(value) {
  started = true;
  view.clock = undefined;
  draw((value / 1000) * LENGTH);
  if (playing && track) startTrack();
  showState();
}

function switchSound() {
  const loud = soundButton.getAttribute("aria-pressed") !== "true";
  soundButton.setAttribute("aria-pressed", loud);
  soundButton.textContent = loud ? "Sound on" : "Sound off";
  if (speaker) speaker.volume.gain.value = loud ? 1 : 0;
}

async function open() {
  await Promise.all([
    document.fonts.load('10px "Octate Mono Calc"'),
    document.fonts.load('10px "Poppins"'),
  ]);
  fit();
  draw(POSTER);
  showState();
  if (new URLSearchParams(location.search).has("record")) {
    document.body.classList.add("recording");
    const { renderSound } = await import("./sound.js");
    window.film = { draw, renderSound };
    return;
  }
  redrawWhileTyping();
  addEventListener("resize", fit);
  addEventListener("pointermove", wakeControls);
  addEventListener("keydown", (event) => {
    if (event.code !== "Space" || event.target.matches("textarea, button")) return;
    event.preventDefault();
    toggle();
  });
  playButton.addEventListener("click", toggle);
  soundButton.addEventListener("click", switchSound);
  place.addEventListener("input", () => moveTo(Number(place.value)));
  stage.addEventListener("click", toggle);
  field.addEventListener("click", (event) => event.stopPropagation());
  requestAnimationFrame(step);
}

open();
