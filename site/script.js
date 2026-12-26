import { playLoader } from "./loader.js";
import { linkMirrors, playScenes } from "./player.js";
import { redrawWhileTyping } from "./redraw.js";

const playground = document.querySelector(".play");
const copyButton = document.querySelector("#copy");
const wantsStillness = matchMedia("(prefers-reduced-motion: reduce)").matches;

async function copySetting() {
  const features = getComputedStyle(playground).fontFeatureSettings;
  await navigator.clipboard.writeText(`font-feature-settings: ${features};`);
  copyButton.textContent = "Copied";
  setTimeout(() => (copyButton.textContent = "Copy CSS"), 1500);
}

function focusPlayground() {
  if (matchMedia("(pointer: fine)").matches) playground.focus({ preventScroll: true });
}

async function open() {
  if (!wantsStillness) await playLoader();
  focusPlayground();
  if (!wantsStillness) playScenes();
}

copyButton.hidden = false;
copyButton.addEventListener("click", copySetting);
linkMirrors();
redrawWhileTyping();
open();
