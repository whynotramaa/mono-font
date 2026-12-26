export function redrawWhileTyping() {
  document.addEventListener("input", ({ target }) => {
    if (!target.matches("textarea")) return;
    target.style.fontKerning = target.style.fontKerning === "none" ? "normal" : "none";
  });
}
