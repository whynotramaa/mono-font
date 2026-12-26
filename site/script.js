const playground = document.querySelector(".play");
const copyButton = document.querySelector("#copy");

async function copySetting() {
  const features = getComputedStyle(playground).fontFeatureSettings;
  await navigator.clipboard.writeText(`font-feature-settings: ${features};`);
  copyButton.textContent = "Copied";
  setTimeout(() => (copyButton.textContent = "Copy CSS"), 1500);
}

copyButton.hidden = false;
copyButton.addEventListener("click", copySetting);

if (matchMedia("(pointer: fine)").matches) playground.focus({ preventScroll: true });
